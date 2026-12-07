"""Turn a last30days raw brief into pillars, candidate hooks and a four-week skeleton.

Usage:
    python build_plan.py --raw <raw.md> [--product bgproof] [--platforms x,reddit,shorts]
                         [--out plan.md] [--csv calendar.csv]

The script drafts; it does not write final copy. Every hook it proposes is the
evidence title, so it still needs editing before posting.
"""
import argparse
import csv
import json
import re
from datetime import date
from pathlib import Path

PILLARS = {
    "tutorial": ("A. Tutorial / check", ["how to", "guide", "steps", "step-by-step", "tutorial", "fix", "why does", "what is"]),
    "failure": ("B. Honest failure", ["fail", "hard", "worst", "problem", "issue", "glass", "hair", "food", "edge"]),
    "demo": ("C. Verifiable demo", ["offline", "no upload", "browser", "free", "open-source", "local", "without"]),
    "news": ("D. Industry take", ["launch", "release", "update", "new", "acquired", "shutdown", "v2", "v3", "model"]),
    "product": ("E. Product update", ["changelog", "fixed", "improved", "now supports"]),
}

CLUSTER_RE = re.compile(r"^###\s+(\d+)\.\s+(.*?)\s+\(score\s+(\d+),\s+(\d+)\s+items?,\s+sources:\s*([^)]+)\)", re.I)


def parse(raw: Path):
    text = raw.read_text(encoding="utf-8", errors="ignore")
    items, current = [], None
    for line in text.splitlines():
        m = CLUSTER_RE.match(line.strip())
        if m:
            current = {
                "rank": int(m.group(1)),
                "title": m.group(2).strip(),
                "score": int(m.group(3)),
                "items": int(m.group(4)),
                "sources": m.group(5).strip(),
                "quotes": [],
            }
            items.append(current)
            continue
        if current is not None:
            s = line.strip()
            if s.startswith("- ") and len(current["quotes"]) < 3:
                current["quotes"].append(s[2:][:240])
    return items


def bucket(title: str) -> str:
    low = title.lower()
    for key, (_, needles) in PILLARS.items():
        if any(n in low for n in needles):
            return key
    return "news"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--product", default="the product")
    ap.add_argument("--platforms", default="x,reddit")
    ap.add_argument("--video", action="store_true",
                    help="allow video platforms (shorts/tiktok/youtube). Off by default: text first.")
    ap.add_argument("--out")
    ap.add_argument("--csv")
    args = ap.parse_args()

    raw = Path(args.raw)
    if not raw.exists():
        raise SystemExit(f"raw brief not found: {raw}")
    items = parse(raw)
    if not items:
        raise SystemExit("no evidence clusters found — is this a last30days --emit=compact brief?")

    by_pillar: dict[str, list] = {k: [] for k in PILLARS}
    for it in items:
        by_pillar[bucket(it["title"])].append(it)

    platforms = [p.strip() for p in args.platforms.split(",") if p.strip()]
    video_platforms = {"shorts", "tiktok", "youtube", "reels", "instagram"}
    if not args.video:
        platforms = [p for p in platforms if p not in video_platforms]
        if not platforms:
            platforms = ["x", "reddit"]
    today = date.today().isoformat()

    def fmt_for(pillar_key: str, platform: str) -> str:
        if platform in ("shorts", "tiktok", "youtube", "reels"):
            return "9:16 video (opt-in)"
        if platform == "x":
            return "thread" if pillar_key in ("tutorial", "news") else "post"
        if platform == "reddit":
            return "answer" if pillar_key == "tutorial" else "post"
        if platform == "linkedin":
            return "post + 1 still image"
        return "post"

    def asset_for(format_: str) -> str:
        return "none (text only)" if "video" not in format_ else "video — opt-in"

    lines = [
        f"# Social plan draft — {args.product} ({today})",
        "",
        f"Source: `{raw.name}` — {len(items)} evidence clusters. "
        "Hooks below are the raw evidence titles; rewrite each one before publishing.",
        "",
        "## Pillar inventory",
        "",
    ]
    for key, (label, _) in PILLARS.items():
        rows = sorted(by_pillar[key], key=lambda r: -r["score"])
        lines.append(f"### {label} — {len(rows)} clusters")
        if not rows:
            lines.append("_No evidence in this cycle. Do not invent a post for it._")
        for r in rows[:4]:
            quote = f"\n  > {r['quotes'][0]}" if r["quotes"] else ""
            lines.append(f"- **{r['title']}** — score {r['score']}, {r['sources']}{quote}")
        lines.append("")

    order = ["tutorial", "tutorial", "demo", "failure", "tutorial", "news",
             "demo", "failure", "news", "tutorial", "product", "demo"]
    calendar = []
    pool = {k: sorted(by_pillar[k], key=lambda r: -r["score"]) for k in PILLARS}
    idx = {k: 0 for k in PILLARS}
    for i, key in enumerate(order, start=1):
        week = (i - 1) // 3 + 1
        candidates = pool[key]
        item = candidates[idx[key] % len(candidates)] if candidates else None
        idx[key] += 1
        calendar.append({
            "post": i,
            "week": week,
            "pillar": PILLARS[key][0],
            "platform": platforms[(i - 1) % len(platforms)],
            "format": fmt_for(key, platforms[(i - 1) % len(platforms)]),
            "evidence": item["title"] if item else "",
            "score": item["score"] if item else "",
            "hook_to_edit": item["title"] if item else "WRITE ONE — no evidence found",
            "asset": asset_for(fmt_for(key, platforms[(i - 1) % len(platforms)])),
            "metric": "saves" if key in ("tutorial", "demo") else "replies",
        })

    lines += ["## Four-week skeleton", "",
              "| # | wk | pillar | platform | format | evidence | hook to edit | asset | metric |",
              "|---:|---:|---|---|---|---|---|---|---|"]
    for c in calendar:
        lines.append(f"| {c['post']} | {c['week']} | {c['pillar']} | {c['platform']} | {c['format']} | "
                     f"{c['score']} | {c['hook_to_edit'][:60]} | {c['asset']} | {c['metric']} |")
    lines += [
        "",
        "## Before publishing",
        "",
        "1. Rewrite every hook so a competitor could not post it unchanged.",
        "2. At most 2 of the 12 carry a link; the rest point at the bio.",
        "3. One post must show a case the product misses, with the cause.",
        "4. Text first: a post ships as text, or text plus one still image. "
        "Anything that needs a screencast moves to the next cycle.",
        "",
        "## Falsifier",
        "",
        "Cycle fails if social referrals total < 50 visits in four weeks. "
        "Change hook or platform; do not increase frequency.",
    ]

    out = Path(args.out) if args.out else raw.with_name(f"plan-{today}.md")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"plan -> {out}")

    if args.csv:
        cp = Path(args.csv)
        with cp.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(calendar[0].keys()))
            w.writeheader()
            w.writerows(calendar)
        print(f"calendar -> {cp}")

    print(f"pillars: " + ", ".join(f"{PILLARS[k][0].split('.')[0]}={len(by_pillar[k])}" for k in PILLARS))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
