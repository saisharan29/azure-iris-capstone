import json
import logging
import os
from urllib.parse import unquote, urlsplit

import azure.functions as func
import httpx
from azure.core import MatchConditions
from azure.storage.blob import ContentSettings
from opentelemetry import metrics

from azure_store import get_store
from pipeline import MAX_BYTES, identity, process, validate

if os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING"):
    from azure.monitor.opentelemetry import configure_azure_monitor
    configure_azure_monitor()

app = func.FunctionApp()
client = httpx.Client(timeout=httpx.Timeout(50, connect=10))
meter = metrics.get_meter("iris.pipeline")
completed = meter.create_counter("pipeline_completed", unit="1")
errors = meter.create_counter("pipeline_errors", unit="1")


@app.event_grid_trigger(arg_name="event")
def dispatcher(event: func.EventGridEvent):
    if event.event_type != "Microsoft.Storage.BlobCreated":
        return
    prefix = "/blobServices/default/containers/input/blobs/"
    if not event.subject.startswith(prefix):
        return
    data = event.get_json()
    name = unquote(event.subject[len(prefix):])
    etag = data["eTag"]
    expected_host = urlsplit(os.environ["BLOB_ENDPOINT"]).hostname
    if urlsplit(data["url"]).hostname != expected_host:
        raise ValueError("Unexpected storage host")
    store = get_store()
    blob = store.blobs.get_blob_client("input", name)
    props = blob.get_blob_properties(etag=etag, match_condition=MatchConditions.IfNotModified)
    try:
        if props.size > MAX_BYTES:
            raise ValueError(f"File exceeds {MAX_BYTES} bytes")
        validate(name, store.read_input(name, etag))
    except ValueError as exc:
        key = identity(name, etag)
        # Stream the actual rejected file, including oversized files; never fetch untrusted event URLs.
        raw = blob.download_blob(etag=etag, match_condition=MatchConditions.IfNotModified)
        store.blobs.get_blob_client("rejected", key + "/" + name).upload_blob(raw.chunks(), overwrite=True)
        store.blobs.get_blob_client("rejected", key + "/reason.json").upload_blob(
            json.dumps({"fileName": name, "etag": etag, "reason": str(exc)}), overwrite=True,
            content_settings=ContentSettings(content_type="application/json"))
        logging.warning("input_rejected", extra={"fileName": name, "reason": str(exc)})
        return
    store.queue.send_message(json.dumps({"blobName": name, "etag": etag, "size": props.size,
                                         "timestamp": event.event_time.isoformat()}))


def call_api(body):
    response = client.post(os.environ["API_URL"].rstrip("/") + "/predict", json=body)
    response.raise_for_status()
    result = response.json()
    if not {"prediction", "confidence", "modelVersion", "durationMs"} <= result.keys():
        raise ValueError("API response missing required fields")
    return result


@app.queue_trigger(arg_name="msg", queue_name="inference-requests", connection="PipelineStorage")
def worker(msg: func.QueueMessage):
    try:
        result = process(json.loads(msg.get_body().decode()), get_store(), call_api)
        completed.add(1)
        logging.info("inference_completed", extra={"fileName": result["fileName"], "inferenceId": result["id"],
                                                   "durationMs": result["durationMs"]})
    except Exception:
        errors.add(1)
        # A plain error log stays in AppTraces; exception records may go to AppExceptions.
        logging.error("pipeline_failed")
        logging.exception("pipeline_failure_detail")
        raise  # The Functions host retries, then moves the message to -poison after five attempts.


@app.route(route="recent", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def recent(req: func.HttpRequest):
    try:
        return func.HttpResponse(json.dumps(get_store().recent()), mimetype="application/json",
                                 headers={"Cache-Control": "no-store"})
    except Exception:
        logging.exception("recent_failed")
        return func.HttpResponse(json.dumps({"error": "Results unavailable; retry shortly"}), status_code=503,
                                 mimetype="application/json")
