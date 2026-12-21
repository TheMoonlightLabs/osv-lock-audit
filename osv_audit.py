#!/usr/bin/env python3
"""Reproducible OSV.dev lockfile auditor with SARIF 2.1.0 output."""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

OSV_BATCH_URL = "https://api.osv.dev/v1/querybatch"


def parse_requirements(text: str) -> list[dict]:
    pkgs = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        m = re.match(r"^([A-Za-z0-9_.\-]+)==([^\s;]+)", line)
        if m:
            pkgs.append({"ecosystem": "PyPI", "name": m.group(1), "version": m.group(2)})
    return pkgs


def query_osv_batch(packages: list[dict], url: str = OSV_BATCH_URL) -> dict:
    queries = [
        {"version": p["version"], "package": {"ecosystem": p["ecosystem"], "name": p["name"]}}
        for p in packages
    ]
    req = urllib.request.Request(
        url,
        data=json.dumps({"queries": queries}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def to_sarif(packages: list[dict], osv_resp: dict, target: str) -> dict:
    results = []
    for pkg, res in zip(packages, osv_resp.get("results", [])):
        for v in res.get("vulns", []):
            results.append({
                "ruleId": v["id"],
                "level": "error",
                "message": {"text": f"{pkg['ecosystem']}:{pkg['name']}@{pkg['version']} affected by {v['id']}"},
                "locations": [{"physicalLocation": {"artifactLocation": {"uri": target}}}],
            })
    return {
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": [{"tool": {"driver": {"name": "osv-lock-audit", "version": "0.1.0"}}, "results": results}],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit pinned lockfiles against OSV.dev")
    ap.add_argument("--requirements", required=True, help="Path to requirements.txt")
    ap.add_argument("--sarif", help="Optional output path for SARIF 2.1.0 JSON")
    args = ap.parse_args(argv)

    pkgs = parse_requirements(Path(args.requirements).read_text(encoding="utf-8"))
    if not pkgs:
        print("No pinned packages found.", file=sys.stderr)
        return 0

    osv_resp = query_osv_batch(pkgs)
    sarif = to_sarif(pkgs, osv_resp, args.requirements)
    if args.sarif:
        Path(args.sarif).write_text(json.dumps(sarif, indent=2), encoding="utf-8")

    vuln_count = len(sarif["runs"][0]["results"])
    print(f"Audited {len(pkgs)} packages: {vuln_count} vulnerabilities found.")
    return 1 if vuln_count > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
