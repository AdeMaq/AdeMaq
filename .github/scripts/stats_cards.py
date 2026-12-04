"""Render GitHub stats, top-languages and streak cards as self-contained SVGs."""
import json
import os
import sys
import urllib.request
from datetime import date, timedelta
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "AdeMaq")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoriesWithContributedCommits
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

def fetch():
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(payload["errors"])
    return payload["data"]["user"]


def streaks(days):
    """Return ((cur, start, end), (longest, start, end)) from calendar days."""
    counts = {d["date"]: d["contributionCount"] for d in days}
    today = date.today()
    end = today if counts.get(str(today)) else today - timedelta(days=1)
    d, cur = end, 0
    while counts.get(str(d)):
        cur += 1
        d -= timedelta(days=1)
    cur_range = (cur, d + timedelta(days=1), end) if cur else (0, None, None)
    best, run, run_start, best_range = 0, 0, None, (0, None, None)
    for day in sorted(counts):
        if counts[day]:
            if run == 0:
                run_start = date.fromisoformat(day)
            run += 1
            if run > best:
                best, best_range = run, (run, run_start, date.fromisoformat(day))
        else:
            run = 0
    return cur_range, best_range


def span(a, b):
    if not a:
        return "No active streak"
    f = lambda x: f"{x:%b} {x.day}"
    return f"{f(a)}, {a.year} - {f(b)}, {b.year}" if a.year != b.year else f"{f(a)} - {f(b)}, {b.year}"


from hud import THEMES, icon, frame, glow_attr, escape


def stats_card(u, t):
    c = u["contributionsCollection"]
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    tiles = [("star", stars, "STARS"), ("commit", c["totalCommitContributions"], "COMMITS / YR"),
             ("pr", c["totalPullRequestContributions"], "PULL REQUESTS"), ("issue", c["totalIssueContributions"], "ISSUES"),
             ("repo", u["repositories"]["totalCount"], "REPOSITORIES"),
             ("people", c["totalRepositoriesWithContributedCommits"], "CONTRIBUTED TO")]
    body = ""
    for i, (ic, v, label) in enumerate(tiles):
        x, y = 26 + (i % 2) * 186, 60 + (i // 2) * 60
        body += (f'<g class="a" style="animation-delay:{.1 + i * .08:.2f}s">'
                 f'<rect x="{x}" y="{y}" width="174" height="52" fill="{t["tile"]}" stroke="{t["edge"]}" stroke-opacity=".3"/>'
                 f'<rect x="{x}" y="{y}" width="4" height="52" fill="{t["accent"]}"/>'
                 f'{icon(ic, x + 12, y + 15, t["accent"], 22)}'
                 f'<text x="{x + 44}" y="{y + 24}" fill="{t["title"]}" font-size="23" font-weight="700"{glow_attr(t, "s")}>{v:,}</text>'
                 f'<text x="{x + 44}" y="{y + 43}" fill="{t["muted"]}" font-size="11.5" letter-spacing=".8">{label}</text></g>')
    return frame(398, 254, t, "s", body, "SYS//OVERVIEW", "chip")


def langs_card(u, t):
    totals, colors = {}, {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            totals[n] = totals.get(n, 0) + e["size"]
            colors[n] = e["node"]["color"] or "#94a3b8"
    top = sorted(totals.items(), key=lambda kv: -kv[1])[:6]
    whole = sum(v for _, v in top) or 1
    segs, n_seg, sw = [], 50, 7.0
    cum, idx = 0.0, 0
    for n, v in top:
        cum += v / whole * n_seg
        while idx < round(cum) and idx < n_seg:
            segs.append(colors[n])
            idx += 1
    while len(segs) < n_seg:
        segs.append(colors[top[-1][0]] if top else t["track"])
    body = '<g class="a" style="animation-delay:.1s">' + "".join(
        f'<rect x="{26 + i * sw:.1f}" y="58" width="{sw - 1.6:.1f}" height="13" fill="{col}"/>' for i, col in enumerate(segs)) + "</g>"
    for i, (n, v) in enumerate(top):
        cx, cy = 26 + (i % 2) * 186, 110 + (i // 2) * 46
        pct = 100 * v / whole
        body += (f'<g class="a" style="animation-delay:{.2 + i * .07:.2f}s">'
                 f'<rect x="{cx}" y="{cy - 12}" width="12" height="12" fill="{colors[n]}"/>'
                 f'<text x="{cx + 20}" y="{cy - 1}" fill="{t["text"]}" font-size="15" font-weight="700">{escape(n)}</text>'
                 f'<text x="{cx + 174}" y="{cy - 1}" fill="{t["accent"]}" font-size="14.5" font-weight="700" text-anchor="end">{pct:.1f}%</text>'
                 f'<rect x="{cx}" y="{cy + 9}" width="174" height="4" fill="{t["track"]}"/>'
                 f'<rect class="g" x="{cx}" y="{cy + 9}" width="{174 * pct / 100:.1f}" height="4" fill="{colors[n]}"/></g>')
    return frame(398, 254, t, "l", body, "SYS//LANGUAGES", "chip")


def streak_card(u, t):
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    (cur, cs, ce), (best, bs, be) = streaks(days)
    first, last = date.fromisoformat(days[0]["date"]), date.fromisoformat(days[-1]["date"])
    r, circ = 40, 2 * 3.14159265 * 40
    frac = min(1, cur / best) if best else 0
    off = circ * (1 - frac)
    body = ""
    for x, v, label, rng in ((140, cal["totalContributions"], "TOTAL CONTRIBUTIONS", span(first, last)),
                             (710, best, "LONGEST STREAK", span(bs, be) if best else "-")):
        body += (f'<g class="a"><text x="{x}" y="100" fill="{t["title"]}" font-size="46" font-weight="800" '
                 f'text-anchor="middle"{glow_attr(t, "k")}>{v:,}</text>'
                 f'<text x="{x}" y="128" fill="{t["text"]}" font-size="14.5" font-weight="800" letter-spacing="1.4" '
                 f'text-anchor="middle">{label}</text>'
                 f'<text x="{x}" y="150" fill="{t["muted"]}" font-size="13.5" text-anchor="middle">{rng}</text></g>')
    cx, cy = 425, 102
    body += (f'<g class="a"><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["track"]}" stroke-width="7" stroke-dasharray="2.2 3"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ack)" stroke-width="7" '
             f'stroke-dasharray="2.2 3" opacity=".25" transform="rotate(-90 {cx} {cy})"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ack)" stroke-width="7" '
             f'pathLength="{circ:.1f}" stroke-dasharray="{circ:.1f}" '
             f'style="--c:{circ:.1f};--o:{off:.1f};stroke-dashoffset:{off:.1f};animation:ring 1.2s ease-out both" '
             f'transform="rotate(-90 {cx} {cy})" stroke-linecap="butt"{glow_attr(t, "k")}/>'
             f'{icon("flame", cx - 8, cy - 30, t["accent"], 16)}'
             f'<text x="{cx}" y="{cy + 11}" fill="{t["title"]}" font-size="32" font-weight="800" text-anchor="middle"{glow_attr(t, "k")}>{cur}</text>'
             f'<text x="{cx}" y="{cy + 28}" fill="{t["muted"]}" font-size="12" letter-spacing="1.5" text-anchor="middle">DAYS</text>'
             f'<text x="{cx}" y="{cy + 64}" fill="{t["text"]}" font-size="14.5" font-weight="800" letter-spacing="1.4" text-anchor="middle">CURRENT STREAK</text>'
             f'<text x="{cx}" y="{cy + 83}" fill="{t["muted"]}" font-size="13.5" text-anchor="middle">{span(cs, ce)}</text></g>')
    for x in (285, 565):
        body += f'<line x1="{x}" y1="66" x2="{x}" y2="184" stroke="{t["edge"]}" stroke-opacity=".3" stroke-dasharray="3 4"/>'
    return frame(850, 222, t, "k", body, "SYS//STREAK", "flame")


if __name__ == "__main__":
    user = fetch()
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("stats", stats_card), ("top-langs", langs_card), ("streak", streak_card)):
        for dark in (False, True):
            with open(os.path.join(OUT, f"{name}{'-dark' if dark else ''}.svg"), "w") as f:
                f.write(fn(user, THEMES[dark]))
