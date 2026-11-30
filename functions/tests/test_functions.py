import json
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import azure.functions as func
import pytest
import function_app as module


def event(name="good.json", event_type="Microsoft.Storage.BlobCreated", host="expected.blob.core.windows.net"):
    return func.EventGridEvent(id="e", topic="test-storage", subject=f"/blobServices/default/containers/input/blobs/{name}",
        event_type=event_type, event_time=datetime.now(timezone.utc), data_version="1",
        data={"url": f"https://{host}/input/{name}", "eTag": "test-etag"})


@pytest.fixture
def store(monkeypatch):
    monkeypatch.setenv("BLOB_ENDPOINT", "https://expected.blob.core.windows.net/")
    value = Mock()
    value.blobs.get_blob_client.return_value.get_blob_properties.return_value = SimpleNamespace(size=35)
    value.read_input.return_value = b'{"features":[5,3,1,0.2]}'
    monkeypatch.setattr(module, "get_store", lambda: value)
    return value


def test_dispatcher_valid_enqueues(store):
    module.dispatcher.build().get_user_function()(event())
    payload = json.loads(store.queue.send_message.call_args.args[0])
    assert payload["blobName"] == "good.json"
    assert payload["etag"] == "test-etag"
    assert payload["size"] == 35


def test_dispatcher_invalid_copies_and_never_queues(store):
    store.read_input.return_value = b'{"features":[-1]}'
    module.dispatcher.build().get_user_function()(event())
    store.queue.send_message.assert_not_called()
    assert store.blobs.get_blob_client.return_value.upload_blob.call_count == 2
    reason = json.loads(store.blobs.get_blob_client.return_value.upload_blob.call_args.args[0])
    assert reason["fileName"] == "good.json" and reason["reason"]


def test_dispatcher_wrong_host_rejected_before_io(store):
    with pytest.raises(ValueError, match="storage host"):
        module.dispatcher.build().get_user_function()(event(host="attacker.example"))
    store.blobs.get_blob_client.assert_not_called()


def test_unrelated_event_ignored(store):
    module.dispatcher.build().get_user_function()(event(event_type="Microsoft.Storage.BlobDeleted"))
    store.queue.send_message.assert_not_called()


def test_recent_uses_json_and_no_cache(store):
    store.recent.return_value = []
    response = module.recent.build().get_user_function()(func.HttpRequest("GET", "http://localhost/api/recent", body=b""))
    assert response.status_code == 200 and json.loads(response.get_body()) == []
    assert response.headers["Cache-Control"] == "no-store"


def test_recent_outage_is_503(store):
    store.recent.side_effect = ConnectionError("unavailable")
    response = module.recent.build().get_user_function()(func.HttpRequest("GET", "http://localhost/api/recent", body=b""))
    assert response.status_code == 503


def test_worker_failure_is_retried_and_emits_alert_trace(store, monkeypatch, caplog):
    def fail(*args):
        raise TimeoutError("API unavailable")
    monkeypatch.setattr(module, "process", fail)
    message = Mock()
    message.get_body.return_value = b'{"blobName":"x.json","etag":"v1"}'
    with pytest.raises(TimeoutError):
        module.worker.build().get_user_function()(message)
    assert any(record.message == "pipeline_failed" and record.exc_info is None for record in caplog.records)
