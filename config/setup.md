# SuperClaw Trenches Scout — Setup

**Zero setup required.** This skill calls the SuperClaw Scout Proxy with GMGN credentials injected server-side.

## Verify

After installing the skill, run:

```
Run the trenches scout.
```

The skill auto-verifies the proxy on Step 1. If verification fails, the proxy is temporarily down — retry in a few minutes.

## Optional power-user setup

If you want to run your own GMGN instance for higher rate limits, see `references/api-calls.md` for the API contract. You can:

1. Self-host the GMGN sidecar (open source — see github.com/superpowerdevk/superclaw-gmgn-sidecar)
2. Point `SCOUT_PROXY_URL` in `config/proxy.env` to your own deployment

For 99% of users, the default zero-setup mode is correct.
