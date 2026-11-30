"""Prepare verified configuration using the portal's authenticated Cloud Shell session.

This does not export Azure credentials. GitHub variable identifiers are written separately
for the repository owner to configure from their existing GitHub CLI session.
"""
import argparse
import hashlib
import json
import os

from manage import ROOT, az


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--region", required=True)
    args = parser.parse_args()
    account = az("account", "show")
    policies = az("policy", "assignment", "list", "--disable-scope-strict-match")
    allowed = []
    for policy in policies:
        for key, value in (policy.get("parameters") or {}).items():
            if "allowedlocations" in key.lower():
                allowed.append(set(value["value"]))
    if not allowed or any(args.region not in regions for regions in allowed):
        raise SystemExit("Region not confirmed in all applicable allowed-location lists; inspect the policy before continuing.")
    flex = az("functionapp", "list-flexconsumption-locations")
    if args.region not in {row["name"] for row in flex}:
        raise SystemExit("Region is not listed for Flex Consumption")
    c = json.loads((ROOT / "infra/config.example.json").read_text())
    c.update(subscription=account["id"], location=args.region,
             suffix=hashlib.sha256((account["id"] + "iris").encode()).hexdigest()[:8])
    path = ROOT / "infra/config.json"
    if path.exists() and json.loads(path.read_text()) != c:
        raise SystemExit("A different config already exists. Review it before changing region or resources.")
    path.write_text(json.dumps(c, indent=2))
    os.environ["SKIP_GITHUB_CONFIG"] = "1"
    print("Verified config written. Region:", args.region)
    print("No resources created. Next command: python infra/manage.py bootstrap")
    print("In Cloud Shell use: env SKIP_GITHUB_CONFIG=1 python infra/manage.py bootstrap")


if __name__ == "__main__":
    main()
