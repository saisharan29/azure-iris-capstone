"""Run the real API and pipeline logic against local files; not an Azure emulator."""
import json
import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "functions"))
from api.main import app as api  # noqa: E402
from pipeline import identity, process, validate  # noqa: E402


class LocalStore:
    def __init__(self):
        self.root = ROOT / ".local"
        for folder in ("input", "output", "rejected"):
            (self.root / folder).mkdir(parents=True, exist_ok=True)
        self.rows = {}

    def read_input(self, name, etag):
        return (self.root / "input" / name).read_bytes()

    def read_result(self, key):
        file = self.root / "output" / f"{key}.json"
        return json.loads(file.read_text()) if file.exists() else None

    def write_result_once(self, key, result):
        file = self.root / "output" / f"{key}.json"
        if not file.exists():
            file.write_text(json.dumps(result, indent=2))
        return json.loads(file.read_text())

    def upsert(self, result):
        self.rows[result["id"]] = result


store = LocalStore()
with TestClient(api) as client:
    for name in ("setosa", "versicolor", "virginica"):
        raw = (ROOT / "samples" / f"{name}.json").read_bytes()
        filename = f"{name}.json"
        (store.root / "input" / filename).write_bytes(raw)
        msg = {"blobName": filename, "etag": identity(filename, raw.hex())}
        def predict(body):
            result = client.post("/predict", json=body)
            result.raise_for_status()
            return result.json()
        process(msg, store, predict)
        process(msg, store, lambda _: (_ for _ in ()).throw(AssertionError("Duplicate inference")))
    try:
        validate("invalid.json", (ROOT / "samples/invalid.json").read_bytes())
    except ValueError as exc:
        (store.root / "rejected/reason.json").write_text(json.dumps({"reason": str(exc)}))

app = FastAPI()


@app.get("/api/recent")
def recent():
    return sorted(store.rows.values(), key=lambda row: row["timestamp"], reverse=True)[:20]


@app.get("/config.js")
def config():
    return Response("window.IRIS_CONFIG = {apiBase:'', local:true};", media_type="application/javascript")


@app.get("/")
def home():
    return FileResponse(ROOT / "web/index.html")


app.mount("/", StaticFiles(directory=ROOT / "web"), name="web")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)
