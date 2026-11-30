"""Azure CLI orchestration. Run preflight, bootstrap, then finalize after deployment.

Run as the integration subscription owner. Does not create paid subscriptions or delete
unrelated resources. Azure CLI credentials remain in Azure CLI's credential store.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AZ = os.getenv("AZ_COMMAND") or shutil.which("az")


def az(*args, json_output=True):
    if not AZ:
        raise SystemExit("Install Azure CLI and run az login first, or set AZ_COMMAND to its full path.")
    cmd = [AZ, *map(str, args)]
    print("Azure step:", " ".join(map(str, args[:3])), flush=True)
    if json_output:
        cmd += ["-o", "json"]
    result = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL)
    return json.loads(result.stdout) if json_output and result.stdout.strip() else result.stdout.strip()


def rest(method, url, body):
    # Files prevent quoting problems on both Windows and Linux. No secret body is printed.
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "body.json"
        path.write_text(json.dumps(body), encoding="utf-8")
        return az("rest", "--method", method, "--url", url, "--body", "@" + str(path))


def names(c):
    suffix = c["suffix"]
    if not re.fullmatch(r"[a-z0-9]{6,10}", suffix):
        raise SystemExit("suffix must be 6-10 lowercase letters or digits")
    return {"rg": "rg-projet-" + c["team"], "st": "stiris" + suffix, "cos": "cosmos-iris-" + suffix,
            "env": "cae-iris-" + suffix, "api": "api-iris-" + suffix, "func": "func-iris-" + suffix,
            "law": "log-iris-" + suffix, "ai": "appi-iris-" + suffix, "identity": "id-github-" + suffix}


def preflight(c):
    az("account", "set", "--subscription", c["subscription"], json_output=False)
    account = az("account", "show")
    policies = az("policy", "assignment", "list", "--disable-scope-strict-match")
    flex = az("functionapp", "list-flexconsumption-locations")
    output = {"subscription_name": account["name"], "subscription_id": account["id"],
              "selected_region": c["location"], "policy_assignments": policies, "flex_locations": flex}
    path = ROOT / "docs/evidence/private/preflight.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(output, indent=2))
    print("Preflight saved locally. Confirm chosen region is allowed and supports Flex before bootstrap.")


def budget(c, rgid):
    today = datetime.now(timezone.utc)
    start = today.replace(day=1).strftime("%Y-%m-%dT00:00:00Z")
    end = today.replace(year=today.year + 1, day=1).strftime("%Y-%m-%dT00:00:00Z")
    notifications = {f"actual{n}": {"enabled": True, "operator": "GreaterThanOrEqualTo", "threshold": n,
                                    "thresholdType": "Actual", "contactEmails": [c["email"]]} for n in (20, 50, 80)}
    rest("put", f"https://management.azure.com{rgid}/providers/Microsoft.Consumption/budgets/project-budget?api-version=2023-11-01",
         {"properties": {"category": "Cost", "amount": float(os.getenv("PROJECT_BUDGET_AMOUNT", str(c.get("budget_amount", 22)))), "timeGrain": "Monthly",
                         "timePeriod": {"startDate": start, "endDate": end}, "notifications": notifications}})


def bootstrap(c):
    n = names(c)
    az("account", "set", "--subscription", c["subscription"], json_output=False)
    subscription = az("rest", "--method", "get", "--url",
                      f"https://management.azure.com/subscriptions/{c['subscription']}?api-version=2022-12-01")
    quota = subscription.get("subscriptionPolicies", {}).get("quotaId", "")
    if "student" not in quota.lower():
        raise SystemExit("Provisioning stopped: selected subscription is not identified as a student offer. Verify the account; do not upgrade it.")
    backend = c.get("metadata_backend", "cosmos")
    if os.getenv("RESUME_AFTER_API"):
        group = az("group", "show", "-n", n["rg"])
        workspace = az("monitor", "log-analytics", "workspace", "show", "-g", n["rg"], "-n", n["law"])
        insights = az("monitor", "app-insights", "component", "show", "-g", n["rg"], "--app", n["ai"])
        app = az("containerapp", "show", "-n", n["api"], "-g", n["rg"])
    else:
        az("extension", "add", "--name", "application-insights", "--upgrade")
        az("extension", "add", "--name", "log-analytics")
        for provider in ("Microsoft.Web", "Microsoft.App", "Microsoft.EventGrid", "Microsoft.DocumentDB",
                         "Microsoft.OperationalInsights", "Microsoft.Insights", "Microsoft.ManagedIdentity", "Microsoft.Storage"):
            az("provider", "register", "--namespace", provider)
        group = az("group", "create", "-n", n["rg"], "-l", c["location"], "--tags", "projet=dscc", "equipe=" + c["team"])
        budget(c, group["id"])  # Fail closed: create the budget before billable services.
        backend = c.get("metadata_backend", "cosmos")
        if backend == "cosmos":
            print("Creating Cosmos Free Tier first to validate capacity; failure stops provisioning.")
            az("cosmosdb", "create", "-n", n["cos"], "-g", n["rg"], "--enable-free-tier", "true",
               "--locations", f"regionName={c['location']}", "failoverPriority=0", "isZoneRedundant=False")
            az("cosmosdb", "sql", "database", "create", "-a", n["cos"], "-g", n["rg"], "-n", "pipeline", "--throughput", "400")
            az("cosmosdb", "sql", "container", "create", "-a", n["cos"], "-g", n["rg"], "-d", "pipeline", "-n", "inferences", "--partition-key-path", "/fileName")
        az("storage", "account", "create", "-n", n["st"], "-g", n["rg"], "-l", c["location"], "--sku", "Standard_LRS",
           "--kind", "StorageV2", "--min-tls-version", "TLS1_2", "--allow-blob-public-access", "false")
        az("storage", "account", "blob-service-properties", "update", "--account-name", n["st"], "-g", n["rg"], "--enable-versioning", "true")
        # CLI key discovery uses the owner's existing rights; keys are never committed or printed.
        for container in ("input", "output", "rejected", "models"):
            az("storage", "container", "create", "--account-name", n["st"], "-n", container)
        for queue in ("inference-requests", "inference-requests-poison"):
            az("storage", "queue", "create", "--account-name", n["st"], "-n", queue)
        if backend == "table":
            az("storage", "table", "create", "--account-name", n["st"], "--name", "inferences")
        az("storage", "blob", "service-properties", "update", "--account-name", n["st"], "--static-website", "--index-document", "index.html")
        workspace = az("monitor", "log-analytics", "workspace", "create", "-g", n["rg"], "-n", n["law"], "-l", c["location"], "--quota", "0.2")
        insights = az("monitor", "app-insights", "component", "create", "-g", n["rg"], "--app", n["ai"], "-l", c["location"], "--workspace", workspace["id"])
        keys = az("monitor", "log-analytics", "workspace", "get-shared-keys", "-g", n["rg"], "-n", n["law"])
        az("containerapp", "env", "create", "-n", n["env"], "-g", n["rg"], "-l", c["location"],
           "--logs-workspace-id", workspace["customerId"], "--logs-workspace-key", keys["primarySharedKey"])
        app = az("containerapp", "create", "-n", n["api"], "-g", n["rg"], "--environment", n["env"],
                 "--image", f"ghcr.io/{c['repository'].lower()}/api:{c.get('image_tag', '1.0.0')}", "--target-port", "8000",
                 "--ingress", "external", "--cpu", "0.25", "--memory", "0.5Gi", "--min-replicas", "0", "--max-replicas", "2",
                 "--env-vars", "APPLICATIONINSIGHTS_CONNECTION_STRING=" + insights["connectionString"], "OTEL_SERVICE_NAME=iris-api")
    template = {"containers": app["properties"]["template"]["containers"]}
    template["containers"][0]["probes"] = [
        {"type": kind, "httpGet": {"path": "/health", "port": 8000, "scheme": "HTTP"},
         "initialDelaySeconds": 10, "periodSeconds": 10, "timeoutSeconds": 5, "failureThreshold": 6}
        for kind in ("Liveness", "Readiness")]
    rest("patch", f"https://management.azure.com{app['id']}?api-version=2024-03-01", {"properties": {"template": template}})
    az("functionapp", "create", "-n", n["func"], "-g", n["rg"], "--storage-account", n["st"], "--app-insights", n["ai"],
       "--flexconsumption-location", c["location"], "--runtime", "python", "--runtime-version", "3.12", "--instance-memory", "512")
    principal = az("functionapp", "identity", "assign", "-n", n["func"], "-g", n["rg"])["principalId"]
    storage = az("storage", "account", "show", "-n", n["st"], "-g", n["rg"])
    for role in ("Storage Blob Data Owner", "Storage Queue Data Contributor", "Storage Account Contributor"):
        az("role", "assignment", "create", "--assignee-object-id", principal, "--assignee-principal-type", "ServicePrincipal", "--role", role, "--scope", storage["id"])
    if backend == "table":
        az("role", "assignment", "create", "--assignee-object-id", principal, "--assignee-principal-type", "ServicePrincipal", "--role", "Storage Table Data Contributor", "--scope", storage["id"])
    else:
        az("cosmosdb", "sql", "role", "assignment", "create", "-a", n["cos"], "-g", n["rg"], "--scope", "/", "--principal-id", principal,
           "--role-definition-id", "00000000-0000-0000-0000-000000000002")
    endpoint = storage["primaryEndpoints"]
    settings = {"AzureWebJobsStorage__accountName": n["st"], "AzureWebJobsStorage__credential": "managedidentity",
                "PipelineStorage__queueServiceUri": endpoint["queue"], "PipelineStorage__credential": "managedidentity",
                "BLOB_ENDPOINT": endpoint["blob"], "QUEUE_ENDPOINT": endpoint["queue"], "TABLE_ENDPOINT": endpoint["table"],
                "METADATA_BACKEND": backend, "COSMOS_ENDPOINT": f"https://{n['cos']}.documents.azure.com:443/",
                "API_URL": "https://" + app["properties"]["configuration"]["ingress"]["fqdn"],
                "APPLICATIONINSIGHTS_CONNECTION_STRING": insights["connectionString"], "OTEL_SERVICE_NAME": "iris-functions"}
    az("functionapp", "config", "appsettings", "set", "-n", n["func"], "-g", n["rg"], "--settings", *[f"{k}={v}" for k, v in settings.items()])
    az("functionapp", "config", "appsettings", "delete", "-n", n["func"], "-g", n["rg"], "--setting-names", "AzureWebJobsStorage")
    origin = endpoint["web"].rstrip("/")
    az("functionapp", "cors", "remove", "-n", n["func"], "-g", n["rg"], "--allowed-origins", "*")
    az("functionapp", "cors", "add", "-n", n["func"], "-g", n["rg"], "--allowed-origins", origin)
    managed = az("identity", "create", "-n", n["identity"], "-g", n["rg"], "-l", c["location"])
    az("identity", "federated-credential", "create", "-n", "github-production", "--identity-name", n["identity"], "-g", n["rg"],
       "--issuer", "https://token.actions.githubusercontent.com", "--subject", c.get("oidc_subject", f"repo:{c['repository']}:environment:production"), "--audiences", "api://AzureADTokenExchange")
    az("role", "assignment", "create", "--assignee-object-id", managed["principalId"], "--assignee-principal-type", "ServicePrincipal", "--role", "Contributor", "--scope", group["id"])
    account = az("account", "show")
    variables = {"AZURE_CLIENT_ID": managed["clientId"], "AZURE_TENANT_ID": account["tenantId"], "AZURE_SUBSCRIPTION_ID": account["id"],
                 "AZURE_RESOURCE_GROUP": n["rg"], "AZURE_CONTAINER_APP": n["api"], "AZURE_FUNCTION_APP": n["func"], "AZURE_STORAGE_ACCOUNT": n["st"]}
    (ROOT / "infra/github-vars.json").write_text(json.dumps(variables, indent=2))
    if not os.getenv("SKIP_GITHUB_CONFIG"):
        for key, value in variables.items():
            kind = "secret" if key in {"AZURE_CLIENT_ID", "AZURE_TENANT_ID", "AZURE_SUBSCRIPTION_ID"} else "variable"
            subprocess.run(["gh", kind, "set", key, "--body", value, "--repo", c["repository"]], check=True)
    action = az("monitor", "action-group", "create", "-n", "pipeline-email", "-g", n["rg"], "--short-name", "iris-alert", "--action", "email", "team", c["email"])
    query = 'AppTraces | where Message == "pipeline_failed" | summarize ErrorRatePerMinute=count()/15.0'
    rest("put", f"https://management.azure.com{group['id']}/providers/Microsoft.Insights/scheduledQueryRules/pipeline-errors?api-version=2023-12-01",
         {"location": c["location"], "properties": {"displayName": "Pipeline failure", "severity": 2, "enabled": True,
          "evaluationFrequency": "PT15M", "windowSize": "PT15M", "scopes": [workspace["id"]],
          "criteria": {"allOf": [{"query": query, "timeAggregation": "Maximum", "metricMeasureColumn": "ErrorRatePerMinute", "operator": "GreaterThan", "threshold": 0,
                                   "failingPeriods": {"numberOfEvaluationPeriods": 1, "minFailingPeriodsToAlert": 1}}]},
          "actions": {"actionGroups": [action["id"]]}, "autoMitigate": True, "skipQueryValidation": True}})
    taggable = {"microsoft.storage/storageaccounts", "microsoft.documentdb/databaseaccounts",
                "microsoft.operationalinsights/workspaces", "microsoft.insights/components",
                "microsoft.app/managedenvironments", "microsoft.app/containerapps", "microsoft.web/sites",
                "microsoft.web/serverfarms", "microsoft.managedidentity/userassignedidentities",
                "microsoft.insights/actiongroups", "microsoft.insights/scheduledqueryrules"}
    for resource in az("resource", "list", "-g", n["rg"]):
        if resource["type"].lower() in taggable:
            az("tag", "update", "--resource-id", resource["id"], "--operation", "Merge",
               "--tags", "projet=dscc", "equipe=" + c["team"])
    print("Foundation ready. Run Deploy in GitHub, approve production, then run finalize.")


def finalize(c):
    n = names(c)
    storage = az("storage", "account", "show", "-n", n["st"], "-g", n["rg"])
    function = az("functionapp", "show", "-n", n["func"], "-g", n["rg"])
    az("eventgrid", "event-subscription", "create", "-n", "blob-to-dispatcher", "--source-resource-id", storage["id"],
       "--endpoint-type", "azurefunction", "--endpoint", function["id"] + "/functions/dispatcher",
       "--included-event-types", "Microsoft.Storage.BlobCreated", "--subject-begins-with", "/blobServices/default/containers/input/")
    # Event Grid and Insights can add resources after bootstrap's tagging pass.
    for resource in az("resource", "list", "-g", n["rg"]):
        if (resource.get("tags") or {}).get("projet") != "dscc":
            az("tag", "update", "--resource-id", resource["id"], "--operation", "Merge",
               "--tags", "projet=dscc", "equipe=" + c["team"])
    az("storage", "blob", "upload", "--account-name", n["st"], "-c", "models", "-n", "model-1.0.0.joblib", "-f", ROOT / "model/model-1.0.0.joblib", "--overwrite")
    print("Pipeline connected. Dashboard:", storage["primaryEndpoints"]["web"])


def demo(c):
    n = names(c)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for name in ("setosa", "versicolor", "virginica", "invalid"):
        az("storage", "blob", "upload", "--account-name", n["st"], "-c", "input", "-n", f"{stamp}-{name}.json", "-f", ROOT / f"samples/{name}.json")
    print("Uploaded 3 valid files and 1 invalid file. Check output/, rejected/, and the dashboard.")


def poison(c):
    # A missing input produces five genuine retries, a poison message, and the error alert.
    import base64
    n = names(c)
    body = json.dumps({"blobName": "deliberately-missing-demo.json", "etag": "demo-poison", "size": 1,
                       "timestamp": datetime.now(timezone.utc).isoformat()})
    az("storage", "message", "put", "--account-name", n["st"], "--queue-name", "inference-requests", "--content", base64.b64encode(body.encode()).decode())
    print("Poison scenario sent. Wait for 5 attempts, then capture queue and fired alert evidence.")


def cleanup(c):
    n = names(c)
    if input(f"After the defence only. Type {n['rg']} to permanently delete this project group: ") != n["rg"]:
        raise SystemExit("Cancelled")
    az("group", "delete", "-n", n["rg"], "--yes", json_output=False)
    print("Group exists:", az("group", "exists", "-n", n["rg"]))
    print(az("group", "list", "-o", "table", json_output=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["preflight", "bootstrap", "finalize", "demo", "poison", "cleanup"])
    parser.add_argument("--config", default=str(ROOT / "infra/config.json"))
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text())
    try:
        globals()[args.action](config)
    except subprocess.CalledProcessError as exc:
        # Azure error text may include operational identifiers, but never dump the command containing keys.
        print("Azure command failed:", exc.stderr or "See CLI logs", file=__import__("sys").stderr)
        raise SystemExit(1) from None
