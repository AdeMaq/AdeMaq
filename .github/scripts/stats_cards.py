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


THEMES = {
    False: dict(bg1="#f5f9fd", bg2="#e8f0f8", edge="#0e7490", glow="#0891b2", title="#0b1b2e", text="#16314a",
                muted="#5b7088", accent="#0891b2", accent2="#4f46e5", track="#cfdceb", tile="#ffffff", grid="#c9d8e8",
                fx=False),
    True: dict(bg1="#060b16", bg2="#0b1424", edge="#1fb6d4", glow="#22d3ee", title="#e6f7ff", text="#bfe6f5",
               muted="#6f8fa8", accent="#22d3ee", accent2="#818cf8", track="#12223a", tile="#0a1a2e", grid="#102338",
               fx=True),
}
FONT = "'JetBrains Mono','Fira Code','SF Mono',Consolas,'Courier New',monospace"
CSS = """
<style>
@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes ring{from{stroke-dashoffset:var(--c)}to{stroke-dashoffset:var(--o)}}
@keyframes scan{from{transform:translateX(-80px);opacity:.5}to{transform:translateX(var(--w));opacity:0}}
.a{opacity:0;animation:rise .55s ease-out forwards}
.g{transform-box:fill-box;transform-origin:left;animation:grow .9s ease-out both}
.sc{animation:scan 1.8s ease-in-out .2s both}
@media (prefers-reduced-motion:reduce){.a{opacity:1;animation:none}.g{animation:none}.sc{display:none}}
</style>"""

ICONS = {
    "star": '<path d="M8 1.5l2 4.2 4.5.6-3.3 3.2.8 4.5L8 11.8 4 14l.8-4.5L1.5 6.3 6 5.7z"/>',
    "commit": '<circle cx="8" cy="8" r="2.8"/><path d="M1 8h4.2M10.8 8H15"/>',
    "pr": '<circle cx="4" cy="3.5" r="1.7"/><circle cx="4" cy="12.5" r="1.7"/><circle cx="12" cy="12.5" r="1.7"/><path d="M4 5.2v5.6M12 10.8V6.5a2 2 0 00-2-2H8.5"/>',
    "issue": '<circle cx="8" cy="8" r="6.3"/><circle cx="8" cy="8" r="1" fill="currentColor"/>',
    "repo": '<path d="M3 2.5h8.5a1.5 1.5 0 011.5 1.5v9.5H4.5A1.5 1.5 0 013 12V2.5z"/><path d="M3 12a1.5 1.5 0 011.5-1.5H13"/>',
    "people": '<circle cx="6" cy="5.5" r="2.4"/><path d="M1.5 13.5c0-2.5 2-4 4.5-4s4.5 1.5 4.5 4M11 3.4a2.4 2.4 0 010 4.2M12.5 9.7c1.4.5 2.2 1.7 2.2 3.5"/>',
    "chip": '<rect x="4" y="4" width="8" height="8" rx="1"/><path d="M6.5 1.5v2.5M9.5 1.5v2.5M6.5 12v2.5M9.5 12v2.5M1.5 6.5H4M1.5 9.5H4M12 6.5h2.5M12 9.5h2.5"/>',
    "flame": '<path d="M8 1.5c.5 2.5 3.5 3.8 3.5 7A3.5 3.5 0 018 12a3.5 3.5 0 01-3.5-3.5c0-1.4.7-2.4 1.4-3 .2 1 .7 1.5 1.3 1.7C7 5.5 7.2 3.3 8 1.5z"/>',
}


def icon(name, x, y, color, size=16):
    return (f'<g transform="translate({x} {y}) scale({size / 16})" fill="none" stroke="{color}" '
            f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" color="{color}">{ICONS[name]}</g>')


def frame(w, h, t, uid, body, tag=None, icon_name=None):
    c = 16  # chamfer
    poly = (f"{c},.5 {w - .5},.5 {w - .5},{h - c} {w - c},{h - .5} .5,{h - .5} .5,{c}")
    br = ""  # corner brackets
    for x1, y1, x2, y2, x3, y3 in ((.5, c + 10, .5, c, c, .5), (w - c - 10, h - .5, w - c, h - .5, w - .5, h - c)):
        br += (f'<path d="M{x1} {y1}L{x2} {y2}L{x3} {y3}" fill="none" stroke="{t["glow"]}" stroke-width="2.2" '
               f'stroke-linecap="square"/>')
    head = ""
    if tag:
        head = (f'<g class="a">{icon(icon_name, 26, 20, t["accent"], 16)}'
                f'<text x="48" y="33" fill="{t["title"]}" font-size="13" font-weight="700" letter-spacing="2.2">'
                f'{escape(tag)}</text>'
                f'<text x="{w - 26}" y="33" fill="{t["muted"]}" font-size="9" text-anchor="end" letter-spacing="1.5">'
                f'ONLINE</text><circle cx="{w - 74}" cy="30" r="3" fill="{t["accent"]}"/>'
                f'<line x1="26" y1="44" x2="{w - 26}" y2="44" stroke="{t["edge"]}" stroke-opacity=".35"/>'
                f'<rect x="26" y="43" width="46" height="2" fill="url(#ac{uid})"/></g>')
    glow = (f'<filter id="gl{uid}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.3" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>') if t["fx"] else ""
    scan = (f'<rect class="sc" style="--w:{w + 80}px" x="0" y="2" width="70" height="{h - 4}" fill="url(#sw{uid})"/>'
            if t["fx"] else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}">{CSS}<defs>'
            f'<linearGradient id="bg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/>'
            f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>'
            f'<linearGradient id="ac{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["accent"]}"/>'
            f'<stop offset="1" stop-color="{t["accent2"]}"/></linearGradient>'
            f'<linearGradient id="sw{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["glow"]}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{t["glow"]}" stop-opacity=".35"/></linearGradient>'
            f'<pattern id="dg{uid}" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="{t["grid"]}"/></pattern>'
            f'{glow}</defs>'
            f'<polygon points="{poly}" fill="url(#bg{uid})" stroke="{t["edge"]}" stroke-opacity=".55"/>'
            f'<polygon points="{poly}" fill="url(#dg{uid})"/>{br}{head}{body}{scan}</svg>')


def glow_attr(t, uid):
    return f' filter="url(#gl{uid})"' if t["fx"] else ""


def stats_card(u, t):
    c = u["contributionsCollection"]
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    tiles = [("star", stars, "STARS"), ("commit", c["totalCommitContributions"], "COMMITS / YR"),
             ("pr", c["totalPullRequestContributions"], "PULL REQUESTS"), ("issue", c["totalIssueContributions"], "ISSUES"),
             ("repo", u["repositories"]["totalCount"], "REPOSITORIES"),
             ("people", c["totalRepositoriesWithContributedCommits"], "CONTRIBUTED TO")]
    body = ""
    for i, (ic, v, label) in enumerate(tiles):
        x, y = 26 + (i % 2) * 186, 58 + (i // 2) * 46
        body += (f'<g class="a" style="animation-delay:{.1 + i * .08:.2f}s">'
                 f'<rect x="{x}" y="{y}" width="174" height="38" fill="{t["tile"]}" stroke="{t["edge"]}" stroke-opacity=".3"/>'
                 f'<rect x="{x}" y="{y}" width="3" height="38" fill="{t["accent"]}"/>'
                 f'{icon(ic, x + 13, y + 11, t["accent"])}'
                 f'<text x="{x + 38}" y="{y + 17}" fill="{t["title"]}" font-size="15" font-weight="700"{glow_attr(t, "s")}>{v:,}</text>'
                 f'<text x="{x + 38}" y="{y + 30}" fill="{t["muted"]}" font-size="8.5" letter-spacing="1.2">{label}</text></g>')
    return frame(398, 204, t, "s", body, "SYS//OVERVIEW", "chip")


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
        f'<rect x="{26 + i * sw:.1f}" y="56" width="{sw - 1.6:.1f}" height="11" fill="{col}"/>' for i, col in enumerate(segs)) + "</g>"
    for i, (n, v) in enumerate(top):
        cx, cy = 26 + (i % 2) * 186, 92 + (i // 2) * 32
        pct = 100 * v / whole
        body += (f'<g class="a" style="animation-delay:{.2 + i * .07:.2f}s">'
                 f'<rect x="{cx}" y="{cy - 9}" width="8" height="8" fill="{colors[n]}"/>'
                 f'<text x="{cx + 15}" y="{cy - 1}" fill="{t["text"]}" font-size="11" font-weight="700">{escape(n)}</text>'
                 f'<text x="{cx + 174}" y="{cy - 1}" fill="{t["accent"]}" font-size="10.5" text-anchor="end">{pct:.1f}%</text>'
                 f'<rect x="{cx}" y="{cy + 6}" width="174" height="2.5" fill="{t["track"]}"/>'
                 f'<rect class="g" x="{cx}" y="{cy + 6}" width="{174 * pct / 100:.1f}" height="2.5" fill="{colors[n]}"/></g>')
    return frame(398, 204, t, "l", body, "SYS//LANGUAGES", "chip")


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
        body += (f'<g class="a"><text x="{x}" y="92" fill="{t["title"]}" font-size="32" font-weight="700" '
                 f'text-anchor="middle"{glow_attr(t, "k")}>{v:,}</text>'
                 f'<text x="{x}" y="114" fill="{t["text"]}" font-size="10.5" font-weight="700" letter-spacing="1.6" '
                 f'text-anchor="middle">{label}</text>'
                 f'<text x="{x}" y="132" fill="{t["muted"]}" font-size="10" text-anchor="middle">{rng}</text></g>')
    cx, cy = 425, 96
    body += (f'<g class="a"><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["track"]}" stroke-width="7" stroke-dasharray="2.2 3"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ack)" stroke-width="7" '
             f'stroke-dasharray="2.2 3" opacity=".25" transform="rotate(-90 {cx} {cy})"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ack)" stroke-width="7" '
             f'pathLength="{circ:.1f}" stroke-dasharray="{circ:.1f}" '
             f'style="--c:{circ:.1f};--o:{off:.1f};stroke-dashoffset:{off:.1f};animation:ring 1.2s ease-out both" '
             f'transform="rotate(-90 {cx} {cy})" stroke-linecap="butt"{glow_attr(t, "k")}/>'
             f'{icon("flame", cx - 8, cy - 30, t["accent"], 16)}'
             f'<text x="{cx}" y="{cy + 8}" fill="{t["title"]}" font-size="25" font-weight="700" text-anchor="middle"{glow_attr(t, "k")}>{cur}</text>'
             f'<text x="{cx}" y="{cy + 22}" fill="{t["muted"]}" font-size="8.5" letter-spacing="1.5" text-anchor="middle">DAYS</text>'
             f'<text x="{cx}" y="{cy + 58}" fill="{t["text"]}" font-size="10.5" font-weight="700" letter-spacing="1.6" text-anchor="middle">CURRENT STREAK</text>'
             f'<text x="{cx}" y="{cy + 74}" fill="{t["muted"]}" font-size="10" text-anchor="middle">{span(cs, ce)}</text></g>')
    for x in (285, 565):
        body += f'<line x1="{x}" y1="62" x2="{x}" y2="162" stroke="{t["edge"]}" stroke-opacity=".3" stroke-dasharray="3 4"/>'
    return frame(850, 190, t, "k", body, "SYS//STREAK", "flame")


if __name__ == "__main__":
    user = fetch()
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("stats", stats_card), ("top-langs", langs_card), ("streak", streak_card)):
        for dark in (False, True):
            with open(os.path.join(OUT, f"{name}{'-dark' if dark else ''}.svg"), "w") as f:
                f.write(fn(user, THEMES[dark]))
