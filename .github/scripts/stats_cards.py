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

THEMES = {
    False: dict(bg1="#ffffff", bg2="#f1f5f9", border="#d5dde8", title="#0f172a", text="#1e293b",
                muted="#64748b", accent="#2563eb", accent2="#7c3aed", track="#e2e8f0", tile="#f8fafc"),
    True: dict(bg1="#0f172a", bg2="#111c33", border="#25324a", title="#f1f5f9", text="#e2e8f0",
               muted="#94a3b8", accent="#60a5fa", accent2="#a78bfa", track="#1e293b", tile="#16213a"),
}
FONT = "'Segoe UI',Helvetica,Arial,sans-serif"
CSS = """
<style>
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes ring{from{stroke-dashoffset:var(--c)}to{stroke-dashoffset:var(--o)}}
.a{opacity:0;animation:rise .6s ease-out forwards}
.g{transform-box:fill-box;transform-origin:left;animation:grow .9s ease-out both}
@media (prefers-reduced-motion:reduce){.a{opacity:1;animation:none}.g{animation:none}}
</style>"""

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
    counts = {d["date"]: d["contributionCount"] for d in days}
    today = date.today()
    cur, d = 0, today
    if not counts.get(str(d)):  # today may not have contributions yet
        d -= timedelta(days=1)
    while counts.get(str(d)):
        cur += 1
        d -= timedelta(days=1)
    longest = run = 0
    for day in sorted(counts):
        run = run + 1 if counts[day] else 0
        longest = max(longest, run)
    return cur, longest


# 16x16 line icons, stroked with currentColor
ICONS = {
    "star": '<path d="M8 1.5l2 4.2 4.5.6-3.3 3.2.8 4.5L8 11.8 4 14l.8-4.5L1.5 6.3 6 5.7z"/>',
    "commit": '<circle cx="8" cy="8" r="2.8"/><path d="M1 8h4.2M10.8 8H15"/>',
    "pr": '<circle cx="4" cy="3.5" r="1.7"/><circle cx="4" cy="12.5" r="1.7"/><circle cx="12" cy="12.5" r="1.7"/><path d="M4 5.2v5.6M12 10.8V6.5a2 2 0 00-2-2H8.5"/>',
    "issue": '<circle cx="8" cy="8" r="6.3"/><circle cx="8" cy="8" r="1" fill="currentColor"/>',
    "repo": '<path d="M3 2.5h8.5a1.5 1.5 0 011.5 1.5v9.5H4.5A1.5 1.5 0 013 12V2.5z"/><path d="M3 12a1.5 1.5 0 011.5-1.5H13"/>',
    "people": '<circle cx="6" cy="5.5" r="2.4"/><path d="M1.5 13.5c0-2.5 2-4 4.5-4s4.5 1.5 4.5 4M11 3.4a2.4 2.4 0 010 4.2M12.5 9.7c1.4.5 2.2 1.7 2.2 3.5"/>',
    "code": '<path d="M5.5 4L1.5 8l4 4M10.5 4l4 4-4 4"/>',
    "flame": '<path d="M8 1.5c.5 2.5 3.5 3.8 3.5 7A3.5 3.5 0 018 12a3.5 3.5 0 01-3.5-3.5c0-1.4.7-2.4 1.4-3 .2 1 .7 1.5 1.3 1.7C7 5.5 7.2 3.3 8 1.5z"/>',
}


def icon(name, x, y, color, size=16):
    return (f'<g transform="translate({x} {y}) scale({size / 16})" fill="none" stroke="{color}" '
            f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" color="{color}">{ICONS[name]}</g>')


def frame(w, h, t, uid, body, title=None, icon_name=None):
    head = ""
    if title:
        head = (f'<g class="a">{icon(icon_name, 24, 22, t["accent"], 18)}'
                f'<text x="50" y="36" fill="{t["title"]}" font-size="16" font-weight="600" '
                f'letter-spacing=".3">{escape(title)}</text>'
                f'<rect x="24" y="48" width="36" height="2.5" rx="1.25" fill="url(#ac{uid})"/></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}">{CSS}<defs>'
            f'<linearGradient id="bg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/>'
            f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>'
            f'<linearGradient id="ac{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["accent"]}"/>'
            f'<stop offset="1" stop-color="{t["accent2"]}"/></linearGradient></defs>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="url(#bg{uid})" stroke="{t["border"]}"/>'
            f'<rect x="14" y=".5" width="{w - 28}" height="2" rx="1" fill="url(#ac{uid})" opacity=".9"/>'
            f'{head}{body}</svg>')


def stats_card(u, t):
    c = u["contributionsCollection"]
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    tiles = [("star", stars, "Stars earned"), ("commit", c["totalCommitContributions"], "Commits, past year"),
             ("pr", c["totalPullRequestContributions"], "Pull requests"), ("issue", c["totalIssueContributions"], "Issues opened"),
             ("repo", u["repositories"]["totalCount"], "Public repositories"),
             ("people", c["totalRepositoriesWithContributedCommits"], "Repos contributed to")]
    body = ""
    for i, (ic, v, label) in enumerate(tiles):
        x, y = 24 + (i % 2) * 187, 66 + (i // 2) * 44
        body += (f'<g class="a" style="animation-delay:{.1 + i * .08:.2f}s">'
                 f'<rect x="{x}" y="{y}" width="175" height="36" rx="9" fill="{t["tile"]}" stroke="{t["border"]}" stroke-width=".6"/>'
                 f'{icon(ic, x + 11, y + 10, t["accent"])}'
                 f'<text x="{x + 36}" y="{y + 16}" fill="{t["title"]}" font-size="14" font-weight="700">{v:,}</text>'
                 f'<text x="{x + 36}" y="{y + 29}" fill="{t["muted"]}" font-size="10">{escape(label)}</text></g>')
    return frame(398, 204, t, "s", body, "GitHub Overview", "code")


def langs_card(u, t):
    totals, colors = {}, {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            totals[n] = totals.get(n, 0) + e["size"]
            colors[n] = e["node"]["color"] or "#94a3b8"
    top = sorted(totals.items(), key=lambda kv: -kv[1])[:6]
    whole = sum(v for _, v in top) or 1
    bar, x = "", 24.0
    for n, v in top:
        w = 350 * v / whole
        bar += f'<rect x="{x:.1f}" y="68" width="{max(w - 1.5, 1):.1f}" height="8" fill="{colors[n]}"/>'
        x += w
    body = (f'<clipPath id="cl"><rect x="24" y="68" width="350" height="8" rx="4"/></clipPath>'
            f'<g class="a" style="animation-delay:.1s"><g clip-path="url(#cl)"><g class="g">{bar}</g></g></g>')
    for i, (n, v) in enumerate(top):
        cx, cy = 24 + (i % 2) * 187, 98 + (i // 2) * 32
        pct = 100 * v / whole
        body += (f'<g class="a" style="animation-delay:{.2 + i * .07:.2f}s">'
                 f'<circle cx="{cx + 5}" cy="{cy - 4}" r="4.5" fill="{colors[n]}"/>'
                 f'<text x="{cx + 17}" y="{cy}" fill="{t["text"]}" font-size="12" font-weight="600">{escape(n)}</text>'
                 f'<text x="{cx + 175}" y="{cy}" fill="{t["muted"]}" font-size="11" text-anchor="end">{pct:.1f}%</text>'
                 f'<rect x="{cx}" y="{cy + 7}" width="175" height="3" rx="1.5" fill="{t["track"]}"/>'
                 f'<rect class="g" x="{cx}" y="{cy + 7}" width="{175 * pct / 100:.1f}" height="3" rx="1.5" fill="{colors[n]}"/></g>')
    return frame(398, 204, t, "l", body, "Languages & Tooling", "code")


def streak_card(u, t):
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    cur, longest = streaks(days)
    r, circ = 38, 2 * 3.14159265 * 38
    frac = min(1, cur / longest) if longest else 0
    off = circ * (1 - frac)
    body = ""
    for x, v, label, sub in ((150, cal["totalContributions"], "Total Contributions", "in the last year"),
                             (700, longest, "Longest Streak", "consecutive days")):
        body += (f'<g class="a"><text x="{x}" y="66" fill="{t["title"]}" font-size="30" font-weight="700" '
                 f'text-anchor="middle">{v:,}</text>'
                 f'<text x="{x}" y="88" fill="{t["text"]}" font-size="13" font-weight="600" text-anchor="middle">{label}</text>'
                 f'<text x="{x}" y="105" fill="{t["muted"]}" font-size="11" text-anchor="middle">{sub}</text></g>')
    body += (f'<g class="a"><circle cx="425" cy="68" r="{r}" fill="none" stroke="{t["track"]}" stroke-width="6"/>'
             f'<circle cx="425" cy="68" r="{r}" fill="none" stroke="url(#ack)" stroke-width="6" stroke-linecap="round" '
             f'stroke-dasharray="{circ:.1f}" style="--c:{circ:.1f};--o:{off:.1f};stroke-dashoffset:{off:.1f};animation:ring 1.2s ease-out both" '
             f'transform="rotate(-90 425 68)"/>'
             f'{icon("flame", 417, 36, t["accent"], 16)}'
             f'<text x="425" y="78" fill="{t["title"]}" font-size="26" font-weight="700" text-anchor="middle">{cur}</text>'
             f'<text x="425" y="93" fill="{t["muted"]}" font-size="9" text-anchor="middle">DAYS</text>'
             f'<text x="425" y="130" fill="{t["text"]}" font-size="13" font-weight="600" text-anchor="middle">Current Streak</text></g>')
    for x in (290, 560):
        body += f'<line x1="{x}" y1="38" x2="{x}" y2="100" stroke="{t["border"]}"/>'
    return frame(850, 150, t, "k", body)


if __name__ == "__main__":
    user = fetch()
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("stats", stats_card), ("top-langs", langs_card), ("streak", streak_card)):
        for dark in (False, True):
            with open(os.path.join(OUT, f"{name}{'-dark' if dark else ''}.svg"), "w") as f:
                f.write(fn(user, THEMES[dark]))
