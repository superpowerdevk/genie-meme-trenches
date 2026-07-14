# API Calls Reference (Trenches Scout v2.0 — GMGN-powered via SuperClaw Proxy)

All data comes from the SuperClaw Scout Proxy, which routes to the GMGN sidecar with credentials injected server-side. **Users do not need to install gmgn-cli or configure any API keys.**

## Proxy base URL

```bash
SCOUT_PROXY_URL="https://superclaw-scout-proxy.superclaw.workers.dev"
```

## Auth check (Step 1)

```bash
curl -s "$SCOUT_PROXY_URL/health"
```

Verify response includes `"gmgn"` in the `sources` array. If missing → STOP with `❌ SuperClaw proxy not GMGN-ready. Retry in a few minutes.`

---

## Trenches fetch (Step 2)

### Primary command — trending (1h window)

```bash
curl -s --max-time 60 "$SCOUT_PROXY_URL/gmgn/trending/sol?interval=1h&limit=50" > /tmp/trenches_raw.json
```

**Note:** The Render sidecar runs always-on (Starter tier), so calls return sub-second. A 502 indicates a transient proxy/GMGN hiccup, not a cold start — retry once.

### Alternative — trenches (fresh launches only)

For only freshly-launched tokens (new_creation + near_completion + completed launchpad statuses):

```bash
curl -s --max-time 60 "$SCOUT_PROXY_URL/gmgn/trenches/sol?limit=50" > /tmp/trenches_raw.json
```

### Parse the response

```bash
# Check it worked
cat /tmp/trenches_raw.json | jq '.code'    # should be 0
cat /tmp/trenches_raw.json | jq '.data.rank | length'   # how many tokens
```

The response shape:
```json
{
  "code": 0,
  "data": {
    "rank": [
      { ...token1... },
      { ...token2... }
    ]
  },
  "message": "success"
}
```

### Fields per token (critical fields for the brief)

For each token in `data.rank[]`, extract:

| Field | Use for |
|-------|---------|
| `address` | Mint address (for GMGN deep link) |
| `symbol` | Ticker on card |
| `name` | Token name on card |
| `price` | Current price (for entry zone) |
| `market_cap` | MC display + $10k filter |
| `liquidity` | Liquidity display + filter |
| `volume` | Volume display |
| `holder_count` | Holders display + 200 filter |
| `top_10_holder_rate` | Concentration filter (40% cap) |
| `creation_timestamp` | Migration time (Unix epoch) — for tier assignment |
| `renounced_mint` | Mint authority filter (must be 1) |
| `renounced_freeze_account` | Freeze authority filter |
| `smart_degen_count` | 🧠 Smart money signal |
| `renowned_count` | 👑 KOL signal |
| `sniper_count` | 🤖 Sniper bot risk |
| `bundler_rate` | 🎯 Bundler bot risk |
| `rat_trader_amount_rate` | 🐀 Insider risk |
| `is_honeypot` | Hard skip if 1 |
| `is_wash_trading` | 🚨 Risk flag |
| `rug_ratio` | Score 0-1, flag if > 0.3 |
| `bluechip_owner_percentage` | 💎 Blue chip index from GMGN |
| `hot_level` | Trending intensity |
| `launchpad_platform` | Pump.fun / meteora_virtual_curve / etc |
| `migrated_pool_exchange` | raydium / meteora_damm / etc |

### Compute migration age

```bash
NOW_EPOCH=$(date -u +%s)
# For each token's creation_timestamp:
AGE_SECONDS=$((NOW_EPOCH - creation_timestamp))
AGE_MINUTES=$((AGE_SECONDS / 60))
```

### Tier assignment

- `AGE_MINUTES < 5` → 🥇 Tier 1
- `AGE_MINUTES 5-30` → 🥈 Tier 2
- `AGE_MINUTES 30-60` → 🥉 Tier 3
- `AGE_MINUTES > 60` → SKIP (outside window)

---

## Single-token lookup (used for systemic note enrichment)

```bash
curl -s "$SCOUT_PROXY_URL/gmgn/token/sol/<MINT_ADDRESS>"
```

Returns the same shape as trending but for a single token.

---

## Error handling

| Error | Action |
|-------|--------|
| `502 Bad Gateway` | Transient proxy/GMGN hiccup (sidecar is always-on). Retry once. |
| `500` with `gmgn-cli failed` | GMGN itself errored. Retry once. |
| `404` from proxy | Check the URL — path may not be in ALLOWED_GMGN_PATHS |
| Empty response or non-JSON | Retry once, then mark unverified |

---

## Cost notes

- Proxy → Render sidecar → gmgn-cli is all on free/cheap tiers
- gmgn-cli weights: ~1-2 per call, leaky-bucket at 10/sec
- A full scout run: ~3-5 calls total to the proxy

