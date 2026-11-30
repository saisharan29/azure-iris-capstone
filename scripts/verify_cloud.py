"""Record real deployed API/upload checks. Run only after bootstrap, Deploy and finalize."""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "infra"))
from manage import az, names  # noqa: E402


def main():
    config = json.loads((ROOT / "infra/config.json").read_text())
    n = names(config)
    az("account", "set", "--subscription", config["subscription"], json_output=False)
    host = az("containerapp", "show", "-g", n["rg"], "-n", n["api"])["properties"]["configuration"]["ingress"]["fqdn"]
    function_host = az("resource", "show", "-g", n["rg"], "-n", n["func"], "--resource-type", "Microsoft.Web/sites", "--api-version", "2024-04-01")["properties"]["defaultHostName"]
    report = {"timestamp": datetime.now(timezone.utc).isoformat(), "scope": "real Azure deployment"}
    with httpx.Client(timeout=60) as client:
        for endpoint in ("health", "version", "metrics"):
            response = client.get(f"https://{host}/{endpoint}")
            response.raise_for_status()
            report[endpoint] = response.json()
        response = client.post(f"https://{host}/predict", json={"features": [5.1, 3.5, 1.4, 0.2]})
        response.raise_for_status()
        assert response.json()["prediction"] == "setosa"
        report["direct_prediction"] = response.json()
        for body in ({"features": [1]}, None):
            invalid = client.post(f"https://{host}/predict", json=body) if body else client.post(f"https://{host}/predict")
            assert invalid.status_code == 422
        file_name = f"verify-{int(time.time())}.json"
        start = time.monotonic()
        az("storage", "blob", "upload", "--account-name", n["st"], "-c", "input", "-n", file_name, "-f", ROOT / "samples/setosa.json")
        while time.monotonic() - start < 90:
            result = client.get(f"https://{function_host}/api/recent")
            if result.is_success:
                matches = [r for r in result.json() if r["fileName"] == file_name]
                if matches:
                    report["pipeline_result"] = matches[0]
                    report["upload_to_result_seconds"] = round(time.monotonic() - start, 2)
                    report["under_one_minute"] = report["upload_to_result_seconds"] < 60
                    break
            time.sleep(3)
        else:
            raise RuntimeError("No result after 90 seconds; inspect Functions logs and queue")
    output = ROOT / "docs/evidence/cloud-verification.json"
    output.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    if not report["under_one_minute"]:
        raise SystemExit("Pipeline worked but missed the brief's one-minute demo target; investigate cold-start latency.")


if __name__ == "__main__":
    main()
