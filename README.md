# social-ops

A four-week social content cycle for a product or tool site, where money is the last
thing you spend.

Most "social media plan" advice is generic: post consistently, mix formats, add value.
This skill assumes the harder constraint — the category's own pitch is already saturated,
so a post that could be published by a competitor unchanged is not worth publishing.
It researches what people actually said in the last 30 days, turns that evidence into
pillars and hooks, and holds the paid keyword budget behind an explicit gate.

## What it does

```
research (free)  →  pillars  →  12 posts  →  asset list  →  measurement
     ↑                                            ↓
  last30days                              one failure post per cycle
```

Text first. A cycle ships as threads, text posts, answers, polls and the occasional
still image; **video is opt-in** (`--video`) and never blocks a cycle.

| Mode | Ask | Output |
|---|---|---|
| Plan | "做四周社媒" / "what do I post this month" | Pillars, 12 posts, assets, metrics |
| Refresh | "what's new" | New evidence clusters only |
| Audit | "it didn't work" | Which metric failed, one change |
| Bank | "save the keywords" | Demand data written once, read free |

## Install

The skill is a directory with a `SKILL.md` and two scripts.

```powershell
# DeepSeek Harness (global)
git clone https://github.com/<you>/social-ops "$env:USERPROFILE\.dsh\skills\social-ops"
```

It expects a sibling research engine:

- [`last30days`](https://github.com/<you>/last30days) at `~/.dsh/skills/last30days`
  (called by `scripts/run_research.ps1`)
- optionally, OpenSEO MCP tools for the demand check

Nothing else is required. No API keys of its own.

## Run it

```powershell
$py = "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$sk = "$env:USERPROFILE\.dsh\skills\social-ops\scripts"

# 1. research — free, writes the raw brief
.\scripts\run_research.ps1 -Topic "background remover"

# 2. plan — pillars, hooks, calendar (text first; add --video only when you mean it)
& $py "$sk\build_plan.py" --raw "$env:USERPROFILE\Documents\Last30Days\bgproof-w1-raw-2026-12-08.md" `
      --product acme --platforms x,reddit --csv calendar.csv

# 3. cost gate — before any paid call
& $py "$sk\cost_gate.py" cycle.json
```

`cycle.json`:

```json
{"cycle": "acme 2026-12", "calls": [
  {"action": "get_keyword_metrics", "units": 15},
  {"action": "get_serp_results", "units": 2}
]}
```

## The cost model

| Action | Credits | Rule |
|---|---:|---|
| last30days research | 0 | always |
| saved-keyword reads | 0 | prefer every cycle |
| `get_keyword_metrics` ≤20 words | ~5–15 | inside the cycle budget |
| `get_serp_results` per keyword | ~4 | inside the cycle budget |
| `research_keywords` per seed | ~54 | needs approval |
| backlink calls | 30–85 | needs approval |

Gates: **cycle 40**, **per call 30**, **hard ceiling 100**. A normal cycle costs about
18 credits; most cycles should cost 0 by reading saved keywords.

## Rules that override everything

1. Text first: a post ships as text, or text plus one still image. Video is an opt-in
   upgrade for a later cycle, never a prerequisite.
2. Ten posts, at most two carry a link.
3. If a competitor could post the hook unchanged, rewrite it.
4. One post per cycle shows a case the product misses, with the cause.
5. No claim the build cannot show.
6. One asset per post; a still image counts, a screencast does not count until it exists.
7. State the falsifier before publishing.

## Coverage limits

`last30days` reads Reddit, X, YouTube, Hacker News, GitHub, arXiv, Polymarket, Digg,
Techmeme and the web. It does **not** read TikTok, Instagram, Xiaohongshu or LinkedIn.
Use `web_search` to study format there; engagement numbers will be unavailable, and the
plan should say so rather than inventing them.

## License

MIT. See `LICENSE`.
