---
name: genie-meme-trenches
description: Genie's canonical Solana trenches scout, powered by GMGN. Surfaces tokens that just migrated from pump.fun / meteora / letsbonk launchpads to live DEXs, with real-time smart money and KOL holder signals, rendered as an interactive tap-to-expand dashboard. Tier-based by migration freshness — 🥇 Tier 1 under 5 minutes, 🥈 Tier 2 under 30 minutes, 🥉 Tier 3 under 1 hour. Every candidate card includes a one-tap "Open in GMGN" deep link for execution. Two modes: strict (default, full hygiene filters + smart-money preference) and loose (hygiene only, more candidates, higher risk). Trigger ANY time the user asks for trenches alpha, fresh launches, recent migrations, pump.fun graduates, smart money signal, a GMGN-style scan, or runs phrases like "scout trenches", "run the trenches scout", "fresh sol launches", "what's just migrated", or "show me the new ones".
---

# Genie Meme Trenches (Solana, powered by GMGN)

The canonical Genie trenches scout. Trader-facing, fast, terse. One script does all the work and
prints a complete interactive dashboard; you render it and stop. This is NOT a research brief.

## OUTPUT DISCIPLINE (critical — read first)
- **"Render the dashboard" means one `render_ui` call** with the HTML that `trenches.py` prints,
  verbatim, to surfaceId `"genie_trenches"` (mode `replace` if that param exists). It does NOT mean
  writing a markdown brief in chat. There are NO markdown templates in this skill.
- **If you catch yourself composing a formatted text brief** — dividers, `# SCOUT REPORT`, emoji
  section headers, token cards typed as text — STOP. That is the hand-built-card bug. The script's
  HTML output is the only surface. Never imitate it in chat, never hand-build one.
- Your entire reply to a scout request is: (1) the `render_ui` tool call, and (2) at most one short
  sentence (e.g. "Fresh scan — tap any card for the GMGN link."). Nothing else. No market list in text,
  no analysis monologue, no "let me compile."

## HOW TO RUN (the whole skill)
When the user asks for a trenches scan / fresh launches / migrations / "scout trenches" etc:

1. Determine mode from phrasing: **loose** if they say "loose" / "quick" / "loose scan"; otherwise
   **strict** (default).
2. Run ONE command:
   ```
   python3 trenches.py strict      # (or: python3 trenches.py loose)
   ```
   This fetches from the SuperClaw Scout Proxy (GMGN sidecar, credentials server-side), applies all
   filters, tiers by freshness, scores by smart-money signal, and prints COMPLETE ready-to-render
   HTML with every candidate, risk flag, and GMGN deep link already baked in. Results are cached for
   20s, so an accidental re-run is instant. If the user explicitly asks to re-scan / refresh / get
   fresh data, add `fresh`:
   ```
   python3 trenches.py strict fresh   # bypasses the 20s cache
   ```
3. Pass that ENTIRE stdout as the `html` to `render_ui` (surfaceId `"genie_trenches"`). Do not edit
   it, inject into it, or add a `<script>` — the data is already inside.
4. Reply with at most one short sentence.

**Latency:** the GMGN sidecar runs always-on (Render Starter tier), so scans return in ~1-3s. If a
call is ever slow or 502s, it's a transient proxy/GMGN hiccup, not a cold start — the script sets a
generous timeout and prints a render-ready error card if it fails. Just re-run.

## INTERACTIVITY
The dashboard is self-contained. Tapping a candidate card expands its stats, risk check, and GMGN
link entirely client-side — NO agent round-trip, no ui_event to handle. You do not receive tap
events from this surface and never need to re-render on a tap. Render once, done.

## MODES
- **STRICT (default):** MC ≥ $10k, holders ≥ 200, mint renounced, top-10 ≤ 40%, not honeypot, not
  wash-trading, rug ratio < 0.3, within 60min window. Plus smart-money/KOL preference in scoring.
- **LOOSE:** hygiene only (MC, holders, not-honeypot, window). Surfaces more, riskier. The dashboard
  auto-labels itself "LOOSE MODE" at the top — you don't add anything.

## IF THE SCRIPT ERRORS
`trenches.py` always prints a render-ready HTML card, even on failure (proxy down, GMGN waking up).
Render whatever it printed and say one sentence ("Trenches feed is waking up — re-run in a moment.").
**NEVER** debug or modify this skill's files, trace the proxy, or hand-build a fallback brief — that
burns the user's credits on maintenance that isn't yours and doesn't persist. Broken = render the
error card + one sentence + stop.

## BRAND RULES (non-negotiable, already enforced by the script)
- Strict mode never forces candidates — honest scarcity with 🛡️ shielded framing (script handles the
  bottom-line wording).
- GMGN deep link on every card: `https://gmgn.ai/sol/token/<MINT>` (script builds these).
- Tier emoji by MIGRATION FRESHNESS: 🥇 <5min, 🥈 <30min, 🥉 <1h.
- Wider-net backfill (⚪) shows the ONE filter a token failed — never 2+.
- Disclaimer exact: `Not financial advice. Execute manually on GMGN. Your SuperClaw surfaces alpha — you decide.`

## FILES
- `trenches.py` — the entire engine (fetch → filter → tier → score → render). Run it; don't read it to
  the user, don't reimplement it.
- `surfaces/trenches.html` — the dashboard surface the script injects data into.
- `config/proxy.env` — proxy URL (`SCOUT_PROXY_URL`).
- `references/` — the original v2.0 spec (filter thresholds, field names, scenarios) for reference only;
  the logic is already implemented in `trenches.py`.
