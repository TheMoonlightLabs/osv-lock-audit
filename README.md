# osv-lock-audit

Reproducible OSV.dev supply-chain lockfile auditor for `requirements.txt` and `package-lock.json` with SARIF 2.1.0 output and a live Cloudflare Worker API.

## Live API
`POST https://an-nadia-osv-audit.moonlightlabs.workers.dev/v1/audit`

```json
{"packages": [{"ecosystem": "PyPI", "name": "requests", "version": "2.19.0"}]}
```

## CLI Usage
```bash
python3 osv_audit.py --requirements requirements.txt --sarif results.sarif
```
