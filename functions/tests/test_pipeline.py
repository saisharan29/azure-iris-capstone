import json
import pytest
from pipeline import MAX_BYTES, identity, process, validate


class Store:
    def __init__(self):
        self.outputs = {}
        self.rows = {}
        self.fail_db = False

    def read_input(self, name, etag):
        return b'{"features":[5.1,3.5,1.4,0.2]}'

    def read_result(self, key):
        return self.outputs.get(key)

    def write_result_once(self, key, result):
        return self.outputs.setdefault(key, result)

    def upsert(self, result):
        if self.fail_db:
            raise ConnectionError("DB unavailable")
        self.rows[result["id"]] = result


def prediction(body):
    return {"prediction": "setosa", "confidence": 0.99, "modelVersion": "1.0.0", "durationMs": 1.0}


def test_validation():
    assert validate("valid.json", b'{"features":[1,2,3,4]}')["features"] == [1, 2, 3, 4]


@pytest.mark.parametrize("name,raw", [("bad.txt", b"{}"), ("bad.json", b"bad"),
    ("bad.json", b"x" * (MAX_BYTES + 1)), ("bad.json", b'{"features":[1,2,3]}'),
    ("bad.json", b'{"features":[1,2,3,NaN]}')])
def test_rejection(name, raw):
    with pytest.raises(ValueError):
        validate(name, raw)


def test_duplicate_is_idempotent():
    store = Store()
    message = {"blobName": "valid.json", "etag": "a"}
    result = process(message, store, prediction)
    assert process(message, store, lambda _: pytest.fail("duplicate prediction")) == result
    assert len(store.outputs) == len(store.rows) == 1


def test_partial_failure_repairs_db_without_inference():
    store = Store()
    store.fail_db = True
    message = {"blobName": "valid.json", "etag": "a"}
    with pytest.raises(ConnectionError):
        process(message, store, prediction)
    store.fail_db = False
    process(message, store, lambda _: pytest.fail("must reuse committed output"))
    assert len(store.rows) == 1


def test_etag_distinguishes_overwrites():
    assert identity("a", "bc") != identity("ab", "c")
    assert identity("a", "1") != identity("a", "2")


def test_api_failure_leaves_no_completion():
    store = Store()
    def fail(_):
        raise TimeoutError()
    with pytest.raises(TimeoutError):
        process({"blobName": "valid.json", "etag": "a"}, store, fail)
    assert not store.outputs and not store.rows


def test_retry_config():
    from pathlib import Path
    config = json.loads((Path(__file__).parents[1] / "host.json").read_text())
    assert config["extensions"]["queues"]["maxDequeueCount"] == 5
