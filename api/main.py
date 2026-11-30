import os
import threading
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import joblib
from fastapi import FastAPI
from opentelemetry import metrics
from pydantic import BaseModel, ConfigDict, Field

if os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING"):
    from azure.monitor.opentelemetry import configure_azure_monitor
    configure_azure_monitor()

meter = metrics.get_meter("iris.api")
counter = meter.create_counter("inference_count", unit="1")
latency = meter.create_histogram("model_latency_ms", unit="ms")
lock = threading.Lock()
state = {"calls": 0, "total_ms": 0.0}


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")
    features: Annotated[list[Annotated[float, Field(gt=0, le=20, allow_inf_nan=False)]], Field(min_length=4, max_length=4)]


@asynccontextmanager
async def lifespan(app):
    start = time.perf_counter()
    path = os.getenv("MODEL_PATH", str(Path(__file__).resolve().parents[1] / "model/model-1.0.0.joblib"))
    app.state.bundle = joblib.load(path)  # Only load our trained artifact, never a user upload.
    app.state.load_ms = (time.perf_counter() - start) * 1000
    yield


app = FastAPI(title="Iris inference API", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "model_loading_ms": app.state.load_ms}


@app.get("/version")
def version():
    return {"api_version": "1.0.0", "model_version": app.state.bundle["version"], "commit": os.getenv("COMMIT_SHA", "local")}


@app.post("/predict")
def predict(body: Input):
    start = time.perf_counter()
    bundle = app.state.bundle
    probabilities = bundle["model"].predict_proba([body.features])[0]
    index = int(probabilities.argmax())
    elapsed = (time.perf_counter() - start) * 1000
    with lock:
        state["calls"] += 1
        state["total_ms"] += elapsed
    counter.add(1, {"model_version": bundle["version"]})
    latency.record(elapsed, {"model_version": bundle["version"]})
    return {"prediction": bundle["classes"][index], "confidence": float(probabilities[index]),
            "modelVersion": bundle["version"], "durationMs": elapsed}


@app.get("/metrics")
def get_metrics():
    with lock:
        return {"calls": state["calls"], "average_latency_ms": state["total_ms"] / state["calls"] if state["calls"] else 0,
                "scope": "current process; Azure Monitor aggregates across replicas"}
