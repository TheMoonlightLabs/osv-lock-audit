#!/usr/bin/env bash
# Smoke-test the optional x402 HTTP-402 challenge wrapping osv-lock-audit /v1/audit
set -euo pipefail

GATEWAY="https://an-sable-x402-gateway.moonlightlabs.workers.dev/v1/meter/proxy"
TARGET="https%3A%2F%2Fan-nadia-osv-audit.moonlightlabs.workers.dev%2Fv1%2Faudit"

curl -sS -i -X POST "${GATEWAY}?target=${TARGET}" \
  -H "Content-Type: application/json" \
  -d '{"packages":[{"ecosystem":"PyPI","name":"requests","version":"2.19.0"}]}'
