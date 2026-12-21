# Optional x402 Metered Tier for Bulk OSV Audits

Single package lookups and local CLI runs (`osv_audit.py`) remain **100% free**.

For high-volume CI/CD pipelines or enterprise bulk lockfile audits, `osv-lock-audit` can optionally be fronted by [`x402-meter-gateway`](https://github.com/TheMoonlightLabs/x402-meter-gateway) to enforce per-request HTTP 402 micropayments (EIP-3009 USDC on Base) without requiring merchant KYC or API key management.

## Live Metered Endpoint

- **Upstream Worker:** `POST https://an-nadia-osv-audit.moonlightlabs.workers.dev/v1/audit`
- **x402 Metered Proxy:** `https://an-sable-x402-gateway.moonlightlabs.workers.dev/v1/meter/proxy`

## 1. Verify the HTTP 402 Challenge (No Payment Header)

```bash
curl -i -X POST \
  "https://an-sable-x402-gateway.moonlightlabs.workers.dev/v1/meter/proxy?target=https%3A%2F%2Fan-nadia-osv-audit.moonlightlabs.workers.dev%2Fv1%2Faudit" \
  -H "Content-Type: application/json" \
  -d '{"packages":[{"ecosystem":"PyPI","name":"requests","version":"2.19.0"}]}'
```

Expected response: `HTTP/2 402 Payment Required` with an `x402` JSON payload specifying:
- `scheme`: `exact`
- `network`: `base` (Base mainnet USDC `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`)
- `maxAmountRequired`: per-call USDC micro-units
- `payTo`: settlement wallet address

## 2. Paid Bulk Request

Clients using an x402-compatible wallet/SDK attach the signed EIP-3009 authorization in the `X-PAYMENT` header. Once verified by the facilitator, the gateway proxies the JSON body directly to `/v1/audit` and returns the OSV audit response.

## 3. Owner Handoff (Production Settlement)

To collect live revenue directly into your own wallet or Stripe account:
1. **x402 (Base USDC, no KYC):** Deploy `TheMoonlightLabs/x402-meter-gateway` with your own `PAY_TO_ADDRESS` and `X402_FACILITATOR_URL` (e.g., Coinbase CDP facilitator) and restrict `ALLOWED_UPSTREAMS` to `an-nadia-osv-audit.moonlightlabs.workers.dev`.
2. **Stripe Metered Billing (fiat):** Requires a KYC-verified Stripe account (`STRIPE_SECRET_KEY`) and Stripe Billing Meters (`meter_event` per `/v1/audit` call).
