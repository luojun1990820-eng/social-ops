---
name: social-ops
description: Plan a value-first social content cycle for a product or tool site — research what people actually said in the last 30 days, turn it into pillars, hooks and a four-week calendar, list the assets each post needs, and hold the paid keyword budget with an explicit cost gate. Use when the user asks for 社媒运营, a social media plan, a content calendar, post ideas, or wants to know what to post about this month.
---

# Social Ops

A four-week content cycle that is mostly free to run. Research comes from public
posts; paid keyword data is optional and gated.

## Modes

| Mode | The user says | Runs | Output |
|---|---|---|---|
| **Plan** | "做四周社媒" / "这个月发什么" | Steps 1–4 | Pillars, 12 posts, asset list, measurement |
| **Refresh** | "还有什么新话题" | Step 1 only | New evidence clusters, diff against last cycle |
| **Audit** | "发了没用" | Step 5 | Which metric failed, one change |
| **Bank** | "把关键词存起来" | Step 2b | Saved keywords written once, read free forever |

One mode per turn.

## Cost model — read this before any paid call

| Action | Credits (observed) | Rule |
|---|---:|---|
| `last30days` research | **0** | always free |
| `list_saved_keywords` / `get_project_context` | **0** | prefer these every cycle |
| `get_keyword_metrics` (≤20 words) | ~5–15 | allowed inside the cycle budget |
| `get_serp_results` (per keyword, depth 10) | ~4 | allowed inside the cycle budget |
| `research_keywords` (per seed) | ~54 | **requires explicit approval** |
| `get_backlinks_*` | 30–85 | **requires explicit approval** |

Gates, in order:

1. **Cycle budget 40.** Projected spend for the whole cycle must fit. Over → stop and report.
2. **Per-call guard 30.** Any single call over 30 needs approval first.
3. **Hard ceiling 100.** Nothing in one cycle exceeds this, even with approval.
4. **Cache before buy.** Check `get_project_context` research log and
   `list_saved_keywords` before any paid call. If the topic is already covered, spend 0.
5. **`whoami` before and after.** Record the delta; append it to `spend-log.json`.

Run `scripts/cost_gate.py` with the planned calls before buying anything.

## Steps

### 1. Research (free)

```powershell
$env:LAST30DAYS_PYTHON = 'C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
$env:LAST30DAYS_NATIVE_SEARCH = '1'
$SKILL_DIR = 'C:\Users\Administrator\.dsh\skills\last30days'
& $env:LAST30DAYS_PYTHON "$SKILL_DIR\scripts\last30days.py" "<topic>" --emit=compact 2>$null |
  Set-Content -Path "$env:USERPROFILE\Documents\Last30Days\<slug>-raw-<yyyy-MM-dd>.md" -Encoding utf8
```

Never pipe engine stdout into `Select-Object -First N`: it kills the run. Write to a file, then read it.

**Coverage gap:** the engine reads Reddit, X, YouTube, Hacker News, GitHub, arXiv,
Polymarket, Digg, Techmeme and the web. It does **not** read TikTok, Instagram,
Xiaohongshu or LinkedIn. For those, use `web_search` to see how the format is
being used, and state in the plan that engagement numbers are unavailable.

### 2a. Demand check (optional, paid, inside budget)

Only if a pillar's viability is genuinely unknown. Take 10–20 candidate phrases,
call `get_keyword_metrics` **once** for all of them, never one call per phrase.

### 2b. Bank (free, do this once per topic area)

Write the validated phrases into the OpenSEO project with `save_keywords`
(free). Every later cycle reads them with `list_saved_keywords` (free) instead
of buying the same data again.

### 3. Build the plan

```powershell
& $python "$SKILL_DIR\scripts\build_plan.py" --raw <raw.md> --product bgproof --platforms x,reddit,shorts
```

Reads the raw evidence, buckets it into pillars, and drafts a 12-post calendar.
Edit the hooks — the script proposes, it does not write final copy.

### 4. Write the plan

Every post needs: hook (first sentence, not an intro), format, asset, platform,
and the metric it is meant to move. If a post cannot name its asset, it is not a
post yet.

### 5. Measure and audit

| Question | Source |
|---|---|
| Did social send anyone? | Cloudflare Web Analytics referrer (x.com, reddit.com, tiktok.com) |
| Did anyone search the brand? | Search Console, branded queries from 0 to >0 |
| Did the content get used? | Platform saves, not likes |
| Did the tool get used? | `tool_completed` events, if analytics is on |

## Rules that override everything

1. **Text first.** Default formats are threads, text posts, answers, single-image
   posts and polls. A cycle must be publishable with **zero video**. Video is an
   upgrade for a later cycle, never a prerequisite: if a post cannot ship as
   text or text + one still image, it moves out of this cycle.
2. **Value first.** Ten posts, at most two carry a site link. Links live in the
   bio or a pinned reply.
3. **Never repeat the category's own pitch.** If the plan's hook could be posted
   by a competitor unchanged, rewrite it.
4. **Publish a failure.** At least one post per cycle shows a case the product
   misses, with the cause. This is the credibility asset; do not delete it when
   someone asks about it.
5. **No claim the build cannot show.** No perfect edges, no 100% accuracy, no
   lossless, no video, no SVG. Check `EVAL-*.md` before claiming quality.
6. **One asset per post.** A still image counts as an asset; "a 20-second
   screencast" does not count until it exists. Without its asset, a post moves
   to next cycle.
7. **Falsifier per cycle.** State in advance what would make the plan wrong.

## Platform notes

| Platform | Fits | Format | Trap |
|---|---|---|---|
| X | tutorial, industry take, changelog | thread ≤5 or one post; conclusion first | link in the last reply, not the body |
| Reddit | tutorial, failure cases, answers | answer first, tool in a comment or absent | self-promo rules differ per sub; read them |
| LinkedIn | e-commerce sellers | one scenario + one still image | no emoji bullet lists |
| Blog / own site | long tutorials, the ones you keep linking to | 800–1,500 words + screenshots | does not travel on its own; needs the social post to point at it |
| TikTok / Shorts | demo, tutorial | 9:16, result in the first 2 s | **opt-in only** (`--video`); never blocks a cycle |

Do not plan Instagram Reels or Facebook groups in cycle one: same asset as
Shorts, weaker distribution.

## Falsifiers

- **Cycle fails** if social referrals total < 50 visits in four weeks. Change the
  hook or the platform; do not increase frequency.
- **Pillar fails** if saves are high but referrals are 0: the content is useful
  but detached from the product. Make the closing line concrete.
- **Channel fails** if two posts are removed on the same subreddit: stop posting
  the tool there; answer-only from then on.
