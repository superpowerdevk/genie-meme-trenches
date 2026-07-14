# Output Template (Trenches Scout v2.0)

The exact format for the trenches alpha brief. Brand-critical and trader-facing.

## Critical: Visual handoff

Before outputting the final brief, output `═══════════════════════════════════════` to signal the transition from agent thinking to deliverable. Do NOT include analysis monologue in the user-facing brief.

## Required output order

1. Divider (handoff signal)
2. # H1 TRENCHES SCOUT header with timestamp
3. **LOOSE MODE warning (loose only)**
4. ## 💎 BOTTOM LINE (scenario-matched)
5. ## 📋 SCAN SUMMARY
6. ## 🎯 CANDIDATES (cards, grouped by tier, sorted by signal score)
7. ## ⚠️ SYSTEMIC NOTE (only if pattern detected)
8. ## 📊 EXECUTION STATUS
9. Disclaimer

---

## 1. Header

```
═══════════════════════════════════════

# 🔍 TRENCHES SCOUT

**[YYYY-MM-DD HH:MM UTC] · Solana migrations · powered by GMGN**

═══════════════════════════════════════
```

## 2. LOOSE MODE warning (loose only)

```
⚠️ **LOOSE MODE — weaker filtering applied. Higher candidate count, higher risk per pick.**
```

STRICT MODE: omit entirely.

---

## 3. BOTTOM LINE — scenario-matched

```
## 💎 BOTTOM LINE

**[scenario one-liner]**
```

### Scenarios

**A — 1+ Tier 1 with smart money cluster (smart_degen_count >= 5):**
> `🚀 [N] fresh migration(s) with smart money cluster confirmed. Top pick: $[TICKER] ([X] smart wallets, [Y] KOLs, migrated [Z]min ago).`

**B — 1+ Tier 1 with KOL signal (renowned_count >= 2):**
> `👑 [N] fresh migration(s) with KOL positioning. Top: $[TICKER] ([Y] KOL holders, [Z]min old).`

**C — 1+ Tier 1, weaker signal:**
> `🎯 [N] fresh migration(s) cleared filters. Top: $[TICKER] ([Z]min old, MC $[MC]).`

**D — 0 Tier 1, 1+ Tier 2/3:**
> `⏰ No <5min migrations cleared filters. [N] older candidate(s) available — strongest: $[TICKER] ([age]min old, [signals]).`

**E — 0 / 0 / 0:**
> `🛡️ [TOTAL_FETCHED] migrations scanned — none cleared filters. Trenches are quiet right now. Re-run in 5-15min.`

⏭️ **[next action]**

Examples:
- `⏭️ **Open top pick in GMGN below**`
- `⏭️ **Re-scan in 5-15min**`

---

## 4. SCAN SUMMARY

```
## 📋 SCAN SUMMARY

**[TOTAL_FETCHED] tokens from GMGN, [POST_FILTER_COUNT] passed filters:**
- 🥇 Tier 1 (<5min): [N clean] clean + [W wider net] wider net / target 5
- 🥈 Tier 2 (5-30min): [N clean] clean + [W wider net] wider net / target 3
- 🥉 Tier 3 (30-60min): [N clean] clean + [W wider net] wider net / target 2

**Signal counts:**
- 🚀 [STRONG_SMART_MONEY_COUNT] tokens with 5+ smart money wallets
- 🧠 [SMART_MONEY_COUNT] tokens with 1+ smart money wallets
- 👑 [KOL_HOT_COUNT] tokens with 2+ KOL holders

**Filter casualties (failed 2+ filters):**
- [count] honeypots / wash-trade / high rug ratio
- [count] failed concentration / mint authority
- [count] outside 60min window
```

If a tier has 0 clean + 0 wider net candidates, mark it as `EMPTY — no migrations in this window`.

---

## 5. CANDIDATES

Cards grouped by tier. Within each tier, sorted by signal score descending.

If 0/0/0: skip section entirely, jump to systemic note + execution status.

### Card format (CLEAN candidates)

```
### [🥇/🥈/🥉] $[SYMBOL] · [Name]

**[migration_age_str ago]** · [signal labels stacked, one per line]

📊 **MC** $[market_cap]  ·  **Liq** $[liquidity]  ·  **Vol** $[volume]  ·  **Holders** [holder_count]

**🚩 RISKS**
- [icon] [3-7 word risk verdict]
- [icon] [3-7 word risk verdict]

**🚀 Open in GMGN:** [gmgn.ai/sol/token/[first_8]...](https://gmgn.ai/sol/token/[FULL_ADDRESS])

────────
```

### Card format (WIDER NET candidates)

```
### ⚪ $[SYMBOL] · [Name]  |  Tier [N] · wider net

**[migration_age_str ago]** · [signal labels]
**⚠️ WIDER NET:** failed [exact filter] ([detail])

📊 **MC** $[market_cap]  ·  **Liq** $[liquidity]  ·  **Holders** [holder_count]

**🚩 RISKS**
- [icon] [failure restated]
- [icon] [other risks]

**🚀 Open in GMGN:** [gmgn.ai/sol/token/[first_8]...](https://gmgn.ai/sol/token/[FULL_ADDRESS])

────────
```

### Signal labels (one or more, stacked)

Built from filter-logic.md → signal labels section. Examples:

```
🧠 SMART MONEY CLUSTER (7x)
👑 3 KOL holders
💎 12% blue chip holders
```

OR just:

```
🧠 2 smart money wallets
```

If no signals fire (smart_degen_count = 0, renowned_count = 0, etc), omit the signal line entirely.

### Migration age string

- `< 1 minute ago` → "Just now"
- `1-4 min ago` → "[N]min ago"
- `5-59 min ago` → "[N]min ago"

### Number formatting

- MC, Liq, Vol: `$1.2K` / `$45.7K` / `$1.2M`
- Holders: comma-separated `4,264` not `4264`

### Risk icons

| Icon | Risk |
|------|------|
| 🤖 | High sniper count |
| 🎯 | Bundler bots active |
| 🐀 | Insider trading detected |
| 🐋 | Whale concentration |
| 🔒 | Freeze authority not revoked |
| 🚨 | Wash trading flagged |
| ⚠️ | Elevated rug risk |
| 📉 | Low liquidity |
| 🆕 | Thin organic holders |

---

## 6. SYSTEMIC NOTE (conditional)

ONLY if cross-token patterns detected. Otherwise OMIT.

```
## ⚠️ SYSTEMIC NOTE

[1-3 sentences. Pure analysis.]
```

Examples:
- "3 candidates share creator wallet `8z9X...` with identical bundler rates — possible launch farm."
- "Two wallets appear as top holders across 4 surviving candidates — coordinated entry pattern detected by GMGN."

---

## 7. EXECUTION STATUS

ALWAYS at bottom.

```
## 📊 EXECUTION STATUS

| Check | Result |
|-------|--------|
| gmgn-cli auth | ✅ Authenticated |
| Data fetch | ✅ [N] tokens via gmgn-cli market trenches |
| Migration age (creation_timestamp) | ✅ [N] within 60min window |
| MC / holders / mint | ✅ All checked |
| Concentration / rug / honeypot | ✅ All checked |
| Smart money + KOL signals | ✅ Native from GMGN |
```

---

## 8. Disclaimer

```
═══════════════════════════════════════

*Not financial advice. Execute manually on GMGN. Your SuperClaw surfaces alpha — you decide.*

*Data powered by GMGN. SuperClaw is the analyst layer.*
```

---

## Tone rules

- **Be terse.** Trenches users scan, they don't read. Every word earns its place.
- **No long opportunity sections.** The card itself is the opportunity.
- **No "this could be" hedging.** Just facts from GMGN's data.
- **Risk flags 3-7 words each.** Never sentences.
- **One CTA per card** — the GMGN link.
