# osv-lock-audit

Zero-dependency Python CLI for auditing `requirements.txt` and `package-lock.json` against live [OSV.dev](https://osv.dev) advisories (`CVE`, `GHSA`, `PYSEC`).

## Usage

```bash
python3 osv_audit.py requirements.txt
python3 osv_audit.py package-lock.json --json
```

Exit code is `1` if any vulnerable packages are found, `0` otherwise.
