"""Transport-independent validation and idempotent result persistence."""
import hashlib
import json
from datetime import datetime, timezone
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

MAX_BYTES = 16_384


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")
    features: Annotated[list[Annotated[float, Field(gt=0, le=20, allow_inf_nan=False)]], Field(min_length=4, max_length=4)]


def identity(name, etag):
    # Length delimiters avoid ambiguous concatenation of name and ETag.
    return hashlib.sha256(json.dumps([name, etag], separators=(",", ":")).encode()).hexdigest()


def validate(name, raw):
    if not name.lower().endswith(".json"):
        raise ValueError("Only .json files are accepted")
    if len(raw) > MAX_BYTES:
        raise ValueError(f"File exceeds {MAX_BYTES} bytes")
    return Input.model_validate_json(raw).model_dump()


def process(message, store, predict):
    name, etag = message["blobName"], message["etag"]
    key = identity(name, etag)
    # Output is an immutable completion artifact. On retry it repairs a failed DB write.
    result = store.read_result(key)
    if result is None:
        body = validate(name, store.read_input(name, etag))
        prediction = predict(body)
        result = {"id": key, "fileName": name, "etag": etag,
                  "timestamp": datetime.now(timezone.utc).isoformat(), **prediction}
        result = store.write_result_once(key, result)
    store.upsert(result)
    return result
