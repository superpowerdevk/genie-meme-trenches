#!/usr/bin/env python3
"""
Genie Meme Trenches — Solana migration scout, powered by GMGN.

ONE COMMAND does everything: fetch trending migrations from the SuperClaw Scout Proxy,
apply mode-specific hygiene filters, tier by migration freshness, score by smart-money
signal, and print a COMPLETE render-ready HTML surface with all data baked in. The agent
runs `trenches.py [strict|loose]` and passes the entire stdout straight to render_ui.

Design notes (learned the hard way on genie-predict):
- Memory-light: one bulk fetch, processed into slim rows, raw response discarded. No threads.
- The heavy lifting is server-side in the GMGN sidecar; we just fetch + shape + render.
- Filter/tier/score math is deterministic here, NOT agent guesswork.
- Never prints a bare error — always prints a renderable card so the agent never hand-builds one.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request

DEFAULT_PROXY = "https://superclaw-scout-proxy.superclaw.workers.dev"

_CACHE_TTL = 20  # seconds — scout data should be fresh, but a re-scan/double-tap within 20s is instant


def _cache_path(mode: str) -> str:
    import tempfile
    return os.path.join(tempfile.gettempdir(), f"genie-trenches-{mode}.json")


def _cache_get(mode: str):
    """Return the cached PROCESSED blob if fresh, else None. Caches the slim ~15KB result,
    never raw GMGN responses (the predict OOM lesson: never cache multi-MB payloads)."""
    try:
        with open(_cache_path(mode)) as f:
            store = json.load(f)
        if (time.time() - store.get("at", 0)) < _CACHE_TTL and isinstance(store.get("blob"), dict):
            return store["blob"]
    except Exception:
        pass
    return None


def _cache_put(mode: str, blob: dict) -> None:
    try:
        with open(_cache_path(mode), "w") as f:
            json.dump({"at": time.time(), "blob": blob}, f)
    except Exception:
        pass

# ── config ──────────────────────────────────────────────────────────────────

def _proxy_url() -> str:
    """Resolve SCOUT_PROXY_URL from config/proxy.env, else the default."""
    here = os.path.dirname(os.path.abspath(__file__))
    env = os.path.join(here, "config", "proxy.env")
    try:
        with open(env) as f:
            for line in f:
                line = line.strip()
                if line.startswith("SCOUT_PROXY_URL"):
                    val = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if val:
                        return val.rstrip("/")
    except Exception:
        pass
    return DEFAULT_PROXY


def _surface_path(name: str) -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "surfaces", name)


# ── http ────────────────────────────────────────────────────────────────────

def _get(url: str, timeout: int = 60):
    req = urllib.request.Request(url, headers={"User-Agent": "genie-meme-trenches/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


# ── render helpers ──────────────────────────────────────────────────────────

def _json_for_inline_script(obj) -> str:
    """Safe JSON for embedding in <script> — escapes </ so it can't close the tag."""
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def _render_surface(fname: str, injections: dict) -> str:
    """Load a surface HTML file and inject window.__X__ = {...} right after <meta charset>."""
    with open(_surface_path(fname), encoding="utf-8") as f:
        html = f.read()
    script = ""
    for var, blob in injections.items():
        script += f"<script>window.{var}={_json_for_inline_script(blob)};</script>"
    return html.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + script, 1)


def _fmt_money(v) -> str:
    try:
        n = float(v)
    except Exception:
        return "$0"
    if n >= 1_000_000_000:
        return f"${n/1_000_000_000:.1f}B"
    if n >= 1_000_000:
        return f"${n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"${n/1_000:.0f}K"
    return f"${n:.0f}"


def _age_str(seconds: int) -> str:
    m = max(0, seconds // 60)
    if m < 1:
        return "just now"
    if m == 1:
        return "1min ago"
    if m < 60:
        return f"{m}min ago"
    return f"{m//60}h {m%60}min ago"


# ── filtering / tiering / scoring ───────────────────────────────────────────

def _num(t: dict, key: str, default=0.0) -> float:
    try:
        v = t.get(key)
        return float(v) if v is not None else default
    except Exception:
        return default


def _signal_score(t: dict) -> float:
    score = (
        _num(t, "smart_degen_count") * 3
        + _num(t, "renowned_count") * 2
        + _num(t, "bluechip_owner_percentage") * 10
        - _num(t, "sniper_count") * 0.5
        - _num(t, "rat_trader_amount_rate") * 20
        - _num(t, "bundler_rate") * 5
    )
    return max(-10.0, min(30.0, score))


# strict filters: (label, predicate returning True if token PASSES)
def _filter_results(t: dict, age_min: float) -> dict:
    """Return dict of filter_name -> bool(passed). Used for both strict pass and wider-net (1-fail)."""
    return {
        "market_cap":     _num(t, "market_cap") >= 10_000,
        "holder_count":   _num(t, "holder_count") >= 200,
        "mint_renounced": int(_num(t, "renounced_mint")) == 1,
        "concentration":  _num(t, "top_10_holder_rate") <= 0.4,
        "not_honeypot":   int(_num(t, "is_honeypot")) == 0,
        "not_wash":       str(t.get("is_wash_trading")).lower() not in ("true", "1"),
        "rug_ratio":      _num(t, "rug_ratio") < 0.3,
        "in_window":      age_min <= 60,
    }


LOOSE_FILTERS = {"market_cap", "holder_count", "not_honeypot", "in_window"}

FAIL_REASON = {
    "market_cap": "MC below $10k",
    "holder_count": "holders below 200",
    "mint_renounced": "mint not renounced",
    "concentration": "top-10 over 40%",
    "not_honeypot": "honeypot flag",
    "not_wash": "wash-trading flag",
    "rug_ratio": "rug ratio elevated",
    "in_window": "outside 60min window",
}


def _signal_labels(t: dict) -> list:
    out = []
    smart = int(_num(t, "smart_degen_count"))
    kol = int(_num(t, "renowned_count"))
    bc = _num(t, "bluechip_owner_percentage")
    hot = int(_num(t, "hot_level"))
    if smart >= 5:
        out.append(f"🧠 SMART MONEY CLUSTER ({smart}x)")
    elif smart >= 1:
        out.append(f"🧠 {smart} smart money wallet{'s' if smart != 1 else ''}")
    if kol >= 3:
        out.append(f"👑 KOL CLUSTER ({kol}x)")
    elif kol >= 1:
        out.append(f"👑 {kol} KOL holder{'s' if kol != 1 else ''}")
    if bc > 0.1:
        out.append(f"💎 {bc*100:.0f}% blue chip holders")
    if hot == 3:
        out.append("🔥 HOT")
    elif hot == 2:
        out.append("↗️ Trending")
    return out


def _risk_flags(t: dict, passed: dict) -> list:
    """Up to 3 short risk verdicts. Prefer showing the reassuring 'clean' checks + real risks."""
    out = []
    if _num(t, "sniper_count") >= 10:
        out.append(["🤖", "High sniper count"])
    if _num(t, "bundler_rate") > 0.3:
        out.append(["🎯", "Bundler bots active"])
    elif _num(t, "bundler_rate") <= 0.15:
        out.append(["🎯", "Bundler rate low — clean"])
    if _num(t, "rat_trader_amount_rate") > 0.05:
        out.append(["🐀", "Insider trading detected"])
    top10 = _num(t, "top_10_holder_rate")
    if top10 > 0.3:
        out.append(["🐋", f"Top 10 hold {top10*100:.0f}%"])
    else:
        out.append(["🐋", f"Top 10 hold {top10*100:.0f}% — healthy"])
    if int(_num(t, "renounced_freeze_account")) == 0 or not passed.get("mint_renounced", True):
        out.append(["🔒", "Authority not fully revoked"])
    else:
        out.append(["✅", "Mint + freeze revoked"])
    if _num(t, "liquidity") < 20_000:
        out.append(["📉", "Low liquidity"])
    # de-dupe by icon+text, cap at 3
    seen = set(); uniq = []
    for r in out:
        k = tuple(r)
        if k not in seen:
            seen.add(k); uniq.append(r)
    return uniq[:3]


def _launchpad_str(t: dict) -> str:
    lp = str(t.get("launchpad_platform") or "").replace("_", " ").replace("virtual curve", "").strip() or "launchpad"
    ex = str(t.get("migrated_pool_exchange") or "").replace("_", " ").strip()
    lp_disp = {"pump fun": "pump.fun", "meteora": "meteora", "letsbonk": "letsbonk"}.get(lp.lower(), lp)
    ex_disp = {"raydium": "Raydium", "meteora damm": "Meteora DAMM"}.get(ex.lower(), ex.title() if ex else "DEX")
    return f"{lp_disp} → {ex_disp}"


def _tier_for(age_min: float) -> int:
    if age_min < 5:
        return 1
    if age_min < 30:
        return 2
    if age_min <= 60:
        return 3
    return 0


TIER_TARGET = {1: 5, 2: 3, 3: 2}


# ── build ───────────────────────────────────────────────────────────────────

def _shape_card(t: dict, now: int, mode: str) -> dict | None:
    """Turn a raw GMGN token into a slim card dict, or None if it's outside the window/honeypot."""
    created = int(_num(t, "creation_timestamp"))
    if created <= 0:
        return None
    age_s = now - created
    age_min = age_s / 60.0
    tier = _tier_for(age_min)
    if tier == 0:
        return None

    passed = _filter_results(t, age_min)
    active = LOOSE_FILTERS if mode == "loose" else set(passed.keys())
    fails = [k for k in active if not passed[k]]

    # honeypot is always a hard skip in both modes
    if not passed["not_honeypot"]:
        return None

    status = "clean" if len(fails) == 0 else ("wider" if len(fails) == 1 else "cut")
    if status == "cut":
        return None

    return {
        "tier": tier,
        "symbol": str(t.get("symbol") or "?"),
        "name": str(t.get("name") or ""),
        "mint": str(t.get("address") or ""),
        "age": _age_str(age_s),
        "ageMin": round(age_min, 1),
        "score": round(_signal_score(t), 1),
        "mc": _fmt_money(t.get("market_cap")),
        "liq": _fmt_money(t.get("liquidity")),
        "vol": _fmt_money(t.get("volume")),
        "holders": int(_num(t, "holder_count")),
        "signals": _signal_labels(t),
        "risks": _risk_flags(t, passed),
        "launchpad": _launchpad_str(t),
        "status": status,
        "widerReason": FAIL_REASON.get(fails[0]) if status == "wider" else None,
        "creator": str(t.get("creator") or ""),
    }


def _bottom_line(cards: list, mode: str, fetched: int) -> tuple:
    t1 = [c for c in cards if c["tier"] == 1 and c["status"] == "clean"]
    t23 = [c for c in cards if c["tier"] in (2, 3) and c["status"] == "clean"]
    strongest = max(cards, key=lambda c: c["score"]) if cards else None

    def smart_of(sym_card):
        # reconstruct approximate smart count from label
        for s in sym_card["signals"]:
            if "SMART MONEY CLUSTER" in s:
                return int(s.split("(")[1].split("x")[0])
            if "smart money wallet" in s:
                return int(s.split()[1])
        return 0

    if t1:
        top = max(t1, key=lambda c: c["score"])
        smart = smart_of(top)
        kol = 0
        for s in top["signals"]:
            if "KOL CLUSTER" in s:
                kol = int(s.split("(")[1].split("x")[0])
            elif "KOL holder" in s:
                kol = int(s.split()[1])
        if smart >= 5:
            return ("🚀", f"{len(t1)} fresh migration(s) with smart money cluster confirmed. Top pick: ${top['symbol']} ({smart} smart wallets, {kol} KOLs, {top['age']}).")
        if kol >= 2:
            return ("👑", f"{len(t1)} fresh migration(s) with KOL positioning. Top: ${top['symbol']} ({kol} KOL holders, {top['age']}).")
        return ("🎯", f"{len(t1)} fresh migration(s) cleared filters. Top: ${top['symbol']} ({top['age']}, MC {top['mc']}).")
    if t23:
        top = max(t23, key=lambda c: c["score"])
        return ("⏰", f"No <5min migrations cleared filters. {len(t23)} older candidate(s) — strongest: ${top['symbol']} ({top['age']}).")
    return ("🛡️", f"{fetched} migrations scanned — none cleared filters. Trenches are quiet right now. Re-run in 5-15min.")


def _next_action(cards: list) -> str:
    if any(c["status"] == "clean" for c in cards):
        return "Open top pick in GMGN below"
    return "Re-scan in 5-15min"


def build(mode: str = "strict", fresh: bool = False) -> dict:
    # Fast path: fresh cached result → instant, zero network (predict's cache win).
    # `fresh=True` (user explicitly re-scans) bypasses the cache.
    if not fresh:
        cached = _cache_get(mode)
        if cached is not None:
            return cached

    proxy = _proxy_url()
    now = int(time.time())

    # Single round-trip on the warm path: go straight to the data fetch. A dead proxy or
    # not-GMGN-ready sidecar surfaces here as a fetch failure / bad code, which we handle —
    # so we don't pay a separate health round-trip on every scan. (Health is only consulted
    # to disambiguate the error message when the fetch fails.)
    try:
        raw = _get(f"{proxy}/gmgn/trending/sol?interval=1h&limit=50", timeout=25)
    except Exception as e:
        # Fetch failed — check health once to give an accurate message.
        try:
            health = _get(f"{proxy}/health", timeout=15)
            if "gmgn" not in (health.get("sources") or []):
                return {"error": "proxy_unready", "mode": mode}
        except Exception:
            pass
        return {"error": f"fetch_failed:{e}", "mode": mode}

    if raw.get("code") not in (0, None):
        return {"error": f"gmgn_code:{raw.get('code')}", "mode": mode}
    tokens = ((raw.get("data") or {}).get("rank")) or []
    fetched = len(tokens)

    cards = []
    for t in tokens:
        c = _shape_card(t, now, mode)
        if c:
            cards.append(c)
    del raw, tokens  # release raw response

    # sort within tier by score desc, clean before wider
    cards.sort(key=lambda c: (c["tier"], 0 if c["status"] == "clean" else 1, -c["score"]))

    # trim each tier to target (clean first, then wider net)
    trimmed = []
    for tier in (1, 2, 3):
        pool = [c for c in cards if c["tier"] == tier]
        trimmed.extend(pool[: TIER_TARGET[tier]])
    cards = trimmed

    # scan summary stats
    def tier_counts(tier):
        pool = [c for c in cards if c["tier"] == tier]
        return sum(1 for c in pool if c["status"] == "clean"), sum(1 for c in pool if c["status"] == "wider")

    emoji, bl = _bottom_line(cards, mode, fetched)

    # systemic note: 3+ share a creator
    from collections import Counter
    creators = Counter(c["creator"] for c in cards if c["creator"])
    systemic = None
    for cr, n in creators.items():
        if n >= 3:
            syms = [c["symbol"] for c in cards if c["creator"] == cr][:4]
            systemic = f"Deployer {cr[:8]}... launched {n} of the surfaced tokens ({', '.join('$'+s for s in syms)}) — likely coordinated batch. Treat as elevated rug risk."
            break

    tiers_summary = []
    for tier in (1, 2, 3):
        cl, wd = tier_counts(tier)
        window = {1: "<5min", 2: "5-30min", 3: "30-60min"}[tier]
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}[tier]
        tiers_summary.append([f"{medal} Tier {tier} ({window})", f"{cl} clean + {wd} wider / target {TIER_TARGET[tier]}"])

    blob = {
        "mode": mode,
        "timestamp": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(now)),
        "fetched": fetched,
        "bottomLine": {"emoji": emoji, "text": bl},
        "nextAction": _next_action(cards),
        "tiersSummary": tiers_summary,
        "cards": cards,
        "systemicNote": systemic,
    }
    _cache_put(mode, blob)
    return blob


# ── error surface ───────────────────────────────────────────────────────────

def _error_html(blob: dict) -> str:
    msg = {
        "proxy_unready": "SuperClaw proxy isn't GMGN-ready right now.",
    }.get(blob.get("error", ""), "The trenches feed hit a temporary error.")
    if str(blob.get("error", "")).startswith("fetch_failed") or str(blob.get("error", "")).startswith("gmgn_code"):
        msg = "GMGN feed is waking up or briefly unavailable."
    return (
        '<!doctype html>\n<meta charset="utf-8">\n'
        '<style>body{background:transparent;color:#e8edf4;font-family:ui-monospace,Menlo,monospace;font-size:13px}'
        '.card{background:#0d1016;border:1px solid #1b212c;border-radius:14px;padding:26px 18px;text-align:center;max-width:600px}</style>'
        '<div class="card"><div style="font-size:24px;margin-bottom:8px">🛡️</div>'
        '<div style="color:#fff;font-weight:700">Trenches feed unavailable</div>'
        f'<div style="color:#78859a;margin-top:6px;font-size:12px">{msg} Re-run in a moment.</div></div>'
    )


# ── main ────────────────────────────────────────────────────────────────────

def main():
    mode = "strict"
    fresh = False
    for a in sys.argv[1:]:
        al = a.lower()
        if al in ("loose", "--loose"):
            mode = "loose"
        elif al in ("strict", "--strict"):
            mode = "strict"
        elif al in ("fresh", "refresh", "--fresh", "--refresh", "--no-cache"):
            fresh = True

    blob = build(mode, fresh=fresh)
    if "error" in blob:
        print(_error_html(blob))
        return
    print(_render_surface("trenches.html", {"__TRENCHES__": blob}))


if __name__ == "__main__":
    main()
