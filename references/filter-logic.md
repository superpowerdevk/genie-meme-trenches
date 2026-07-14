# Filter Logic & Tier Rules (Trenches Scout v2.0)

## Filter sets by mode

### STRICT MODE (default) — apply ALL these filters

A token must pass ALL of these to enter a clean tier slot:

1. **Market cap ≥ $10,000** — `market_cap >= 10000`
2. **Holder count ≥ 200** — `holder_count >= 200`
3. **Mint renounced** — `renounced_mint == 1`
4. **Top 10 concentration ≤ 40%** — `top_10_holder_rate <= 0.4`
5. **Not honeypot** — `is_honeypot == 0`
6. **Not wash trading** — `is_wash_trading == false`
7. **Rug ratio low** — `rug_ratio < 0.3`
8. **Migration age ≤ 60 min** — based on `creation_timestamp`

### LOOSE MODE — apply only filters 1, 2, 5, 8

Skip the strict hygiene checks (concentration, mint renounce, wash trading, rug ratio).

---

## Tier assignment (after filters pass)

Tier is determined by **migration freshness** computed from `creation_timestamp`:

| Tier | Migration age | Target count | Display |
|------|---------------|--------------|---------|
| 🥇 TIER 1 | < 5 minutes | 5 candidates | "Fresh out the oven" |
| 🥈 TIER 2 | 5-30 minutes | 3 candidates | "Still hot" |
| 🥉 TIER 3 | 30-60 minutes | 2 candidates | "Last chance for early entry" |

Within each tier, sort by **signal score** (defined below) descending.

---

## Signal score

Aggregate score combining GMGN's native signals. Higher = stronger smart-money positioning.

```
SIGNAL_SCORE =
    (smart_degen_count * 3)      // Each smart money wallet = 3 points
  + (renowned_count * 2)          // Each KOL wallet = 2 points
  + (bluechip_owner_percentage * 10)  // Blue chip overlap, scaled
  - (sniper_count * 0.5)          // Snipers are negative signal
  - (rat_trader_amount_rate * 20) // Insider activity heavily penalized
  - (bundler_rate * 5)            // Bundler bots penalized
```

Cap final score at -10 to +30 for display purposes.

---

## Signal labels (displayed on cards)

Computed from individual GMGN fields:

| Condition | Label |
|-----------|-------|
| `smart_degen_count >= 5` | `🧠 SMART MONEY CLUSTER (Nx)` |
| `smart_degen_count >= 1` | `🧠 N smart money wallets` |
| `renowned_count >= 3` | `👑 KOL CLUSTER (Nx)` |
| `renowned_count >= 1` | `👑 N KOL holders` |
| `bluechip_owner_percentage > 0.1` | `💎 N% blue chip holders` |
| `hot_level == 3` | `🔥 HOT` |
| `hot_level == 2` | `↗️ Trending` |

---

## Risk flags (displayed on cards, 3-7 words each)

| Condition | Risk |
|-----------|------|
| `sniper_count >= 10` | `🤖 High sniper count` |
| `bundler_rate > 0.3` | `🎯 Bundler bots active` |
| `rat_trader_amount_rate > 0.05` | `🐀 Insider trading detected` |
| `top_10_holder_rate > 0.3` | `🐋 Whale concentration` |
| `renounced_freeze_account == 0` | `🔒 Freeze authority not revoked` |
| `is_wash_trading == true` | `🚨 Wash trading flagged` |
| `rug_ratio > 0.15` | `⚠️ Elevated rug risk` |
| `liquidity < 20000` | `📉 Low liquidity` |
| `holder_count < 300` | `🆕 Thin organic holders` |

---

## Wider Net (tier completion fallback)

If a tier has fewer than its target count of clean candidates, backfill with tokens that failed EXACTLY ONE filter:

1. Run strict filters → count clean survivors per tier
2. For tiers below target, find tokens that failed only 1 strict filter
3. Sort wider-net candidates by signal score descending
4. Fill up to target count, mark with ⚪ icon and explicit failure reason

Wider net rules:
- Never include 2+ filter failures
- Clean candidates always sort first within tier
- Failed filter must be explicit (e.g., "failed concentration (47% > 40%)")

---

## Special signals (for systemic note)

### Coordinated launch cluster
If 3+ candidates in this run share the same `creator` (deployer), flag in systemic note.

### Fresh KOL cluster
If a Tier 1 candidate has `renowned_count >= 3`, this is a major early signal — call out in BOTTOM LINE.

### Possible rug template
If `rug_ratio > 0.15` AND `holder_count < 250` AND `top_10_holder_rate > 0.35` — passes filters but smells off, flag with multiple risk icons.

---

## Stats to compute for BOTTOM LINE

Before rendering:
- `TOTAL_FETCHED` — tokens returned by gmgn-cli
- `TIER_1_CLEAN`, `TIER_2_CLEAN`, `TIER_3_CLEAN`
- `WIDER_NET_COUNT` total
- `FAILED_FILTER_COUNT` (failed 2+ filters)
- `STRONG_SMART_MONEY_COUNT` — tokens with smart_degen_count >= 3
- `KOL_HOT_COUNT` — tokens with renowned_count >= 2
