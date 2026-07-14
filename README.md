# Genie Meme Trenches

Genie's Solana trenches scout — fresh pump.fun / meteora / letsbonk migrations with smart-money and
KOL holder signals, rendered as an interactive tap-to-expand dashboard. **Powered by GMGN.**

## What it does
One command scans tokens fresh out of the launchpads, applies hygiene filters, tiers by migration
freshness (🥇 <5min · 🥈 <30min · 🥉 <1h), scores by smart-money signal, and renders a dashboard
where every card taps open to full stats, risk checks, and a one-tap GMGN execution link.

## Architecture — zero setup
Calls the SuperClaw Scout Proxy, which routes to a GMGN sidecar with credentials injected
server-side. No API keys, no CLI to install. All fetch/filter/tier/score logic lives in `trenches.py`.

## Quick start
```
Install the skill from https://github.com/superpowerdevk/genie-meme-trenches
```
Then:
```
Run the trenches scout.        # strict (default)
Run the trenches scout — loose # loose mode, more candidates
```

## Modes
- **Strict (default)** — full hygiene filters + smart-money preference
- **Loose** — hygiene only, more candidates, higher risk (dashboard auto-labels itself)

## Files
- `trenches.py` — the engine (fetch → filter → tier → score → render-ready HTML)
- `surfaces/trenches.html` — the dashboard surface
- `config/proxy.env` — proxy URL
- `references/` — original v2.0 spec, for reference (logic is implemented in the script)
