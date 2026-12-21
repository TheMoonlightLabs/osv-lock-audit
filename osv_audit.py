#!/usr/bin/env python3
"""Zero-dependency CLI to audit requirements.txt or package-lock.json against live OSV.dev."""
import argparse
import json
import re
import sys
import urllib.request

OSV_BATCH_URL = "https://api.osv.dev/v1/querybatch"


def parse_requirements(text: str) -> list[dict]:
    queries = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        m = re.match(r"^([A-Za-z0-9_.\-]+)\s*==\s*([^\s;#]+)", line)
        if m:
            queries.append({"package": {"name": m.group(1), "ecosystem": "PyPI"}, "version": m.group(2)})
    return queries


def parse_package_lock(text: str) -> list[dict]:
    data = json.loads(text)
    queries = []
    seen = set()
    packages = data.get("packages", {})
    if packages:
        for path, info in packages.items():
            if not path:
                continue
            name = info.get("name") or path.split("node_modules/")[-1]
            ver = info.get("version")
            if name and ver and (name, ver) not in seen:
                seen.add((name, ver))
                queries.append({"package": {"name": name, "ecosystem": "npm"}, "version": ver})
    else:
        for name, info in data.get("dependencies", {}).items():
            ver = info.get("version")
            if name and ver and (name, ver) not in seen:
                seen.add((name, ver))
                queries.append({"package": {"name": name, "ecosystem": "npm"}, "version": ver})
    return queries


def query_osv(queries: list[dict]) -> list[dict]:
    if not queries:
        return []
    req = urllib.request.Request(
        OSV_BATCH_URL,
        data=json.dumps({"queries": queries}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8")).get("results", [])


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit lockfiles against live OSV.dev")
    parser.add_argument("lockfile", help="Path to requirements.txt or package-lock.json")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    with open(args.lockfile, "r", encoding="utf-8") as f:
        content = f.read()

    if args.lockfile.endswith(".json"):
        queries = parse_package_lock(content)
    else:
        queries = parse_requirements(content)

    results = query_osv(queries)
    findings = []
    for q, res in zip(queries, results):
        vulns = res.get("vulns", [])
        if vulns:
            findings.append({
                "package": q["package"]["name"],
                "ecosystem": q["package"]["ecosystem"],
                "version": q["version"],
                "vuln_ids": [v.get("id") for v in vulns],
            })

    if args.json:
        print(json.dumps({"scanned": len(queries), "findings": findings}, indent=2))
    else:
        print(f"Scanned {len(queries)} packages: {len(findings)} vulnerable.")
        for item in findings:
            print(f"  {item['ecosystem']}:{item['package']}=={item['version']} -> {', '.join(item['vuln_ids'])}")

    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
