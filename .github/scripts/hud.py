"""Shared HUD theme + SVG building blocks for all generated profile graphics."""
import json
import math
import os
import textwrap
from xml.sax.saxutils import escape

_HERE = os.path.dirname(os.path.abspath(__file__))
# Brand logos from Simple Icons (CC0 data; logos remain trademarks of their owners).
BRANDS = json.load(open(os.path.join(_HERE, "icon_paths.json")))
# Brands Simple Icons does not carry: (monogram text, colour)
MONOS = {"csharp": ("C#", "#B06EE0"), "sqlserver": ("SQL", "#CC2927"), "azure": ("Az", "#0078D4"),
         "signalr": ("SR", "#1BA1E2"), "sql": ("SQL", "#7C8DA6")}

THEMES = {
    False: dict(bg1="#f5f9fd", bg2="#e8f0f8", edge="#0e7490", glow="#0891b2", title="#06121f", text="#0f2740",
                muted="#41566d", accent="#0891b2", accent2="#4f46e5", track="#cfdceb", tile="#ffffff", grid="#c9d8e8",
                fx=False),
    True: dict(bg1="#060b16", bg2="#0b1424", edge="#1fb6d4", glow="#22d3ee", title="#f2fbff", text="#d6f0fb",
               muted="#9bb7cc", accent="#22d3ee", accent2="#818cf8", track="#12223a", tile="#0d2036", grid="#102338",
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
    "mail": '<rect x="1.5" y="3" width="13" height="10" rx="1.5"/><path d="M2 4l6 5 6-5"/>',
    "in": '<rect x="2" y="2" width="12" height="12" rx="2"/><path d="M5.5 7v4M5.5 5v.1M8 11V7m0 2c0-1.2 1-2 2-2s1.5.8 1.5 2v2"/>',
    "globe": '<circle cx="8" cy="8" r="6.3"/><path d="M1.7 8h12.6M8 1.7c2 2 2 10.6 0 12.6M8 1.7c-2 2-2 10.6 0 12.6"/>',
    "briefcase": '<rect x="1.5" y="4.5" width="13" height="9" rx="1.5"/><path d="M5.5 4.5V3a1 1 0 011-1h3a1 1 0 011 1v1.5M1.5 8.5h13"/>',
    "user": '<circle cx="8" cy="5.5" r="2.8"/><path d="M2.5 14c0-3 2.5-4.7 5.5-4.7s5.5 1.700 5.5 4.700"/>',
    "grid": '<rect x="2" y="2" width="5" height="5"/><rect x="9" y="2" width="5" height="5"/><rect x="2" y="9" width="5" height="5"/><rect x="9" y="9" width="5" height="5"/>',
    "cert": '<circle cx="8" cy="6" r="3.8"/><path d="M5.5 9.2L4.5 14.5 8 12.700l3.500 1.800-1-5.300"/>',
    "pulse": '<path d="M1 8h3l1.800-4.500L9 12.500 10.800 8H15"/>',
    "flame": '<path d="M8 1.5c.5 2.5 3.5 3.8 3.5 7A3.5 3.5 0 018 12a3.5 3.5 0 01-3.5-3.5c0-1.4.7-2.4 1.4-3 .2 1 .7 1.5 1.3 1.7C7 5.5 7.2 3.3 8 1.5z"/>',
}


def icon(name, x, y, color, size=16):
    return (f'<g transform="translate({x} {y}) scale({size / 16})" fill="none" stroke="{color}" '
            f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" color="{color}">{ICONS[name]}</g>')


def frame(w, h, t, uid, body, tag=None, icon_name=None, status="ONLINE"):
    c = 16  # chamfer
    poly = (f"{c},.5 {w - .5},.5 {w - .5},{h - c} {w - c},{h - .5} .5,{h - .5} .5,{c}")
    br = ""  # corner brackets
    for x1, y1, x2, y2, x3, y3 in ((.5, c + 10, .5, c, c, .5), (w - c - 10, h - .5, w - c, h - .5, w - .5, h - c)):
        br += (f'<path d="M{x1} {y1}L{x2} {y2}L{x3} {y3}" fill="none" stroke="{t["glow"]}" stroke-width="2.2" '
               f'stroke-linecap="square"/>')
    head = ""
    if tag:
        head = (f'<g class="a">{icon(icon_name, 26, 20, t["accent"], 16)}'
                f'<text x="48" y="33" fill="{t["title"]}" font-size="15" font-weight="800" letter-spacing="2.4">'
                f'{escape(tag)}</text>'
                f'<text x="{w - 26}" y="33" fill="{t["muted"]}" font-size="10.5" text-anchor="end" letter-spacing="1.5">'
                f'{status}</text><circle cx="{w - 26 - 8 - len(status) * 7.4}" cy="30" r="3" fill="{t["accent"]}"/>'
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




def wrap(text, width):
    return textwrap.wrap(text, width=width, break_long_words=False)


def chips(items, x, y, max_x, t, size=11.5, gap=8):
    """Flow tag chips left to right, wrapping at max_x. Items are str or (icon slug, label).
    Returns (svg, bottom_y)."""
    out, cx, cy = "", x, y
    cw, h = size * 0.6, round(size * 2.1)
    for it in items:
        slug, label = it if isinstance(it, tuple) else (None, it)
        ic = h - 8 if slug else 0
        w = len(label) * cw + 20 + (ic + 6 if slug else 0)
        if cx + w > max_x:
            cx, cy = x, cy + h + 8
        out += (f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="{h}" fill="{t["tile"]}" stroke="{t["edge"]}" '
                f'stroke-opacity=".55"/><rect x="{cx:.1f}" y="{cy}" width="3" height="{h}" fill="{t["accent"]}"/>')
        tx = cx + 12
        if slug:
            out += brand(slug, tx, cy + 4, ic, t)
            tx += ic + 6
        out += f'<text x="{tx:.1f}" y="{cy + h / 2 + size * .35:.1f}" fill="{t["text"]}" font-size="{size}" font-weight="600">{escape(label)}</text>'
        cx += w + gap
    return out, cy + h


def _lum(hexv):
    r, g, b = (int(hexv[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _mix(hexv, target, k):
    return "#" + "".join(f"{round(int(hexv[i:i + 2], 16) * (1 - k) + target * k):02x}" for i in (0, 2, 4))


def brand_color(hexv, t):
    """Keep the brand hue but make sure it stays visible on the theme background."""
    hexv = hexv.lstrip("#")
    lum = _lum(hexv)
    if t["fx"]:                       # dark theme: lift dark brands toward white
        if lum < 0.08:
            return t["title"]
        if lum < 0.32:
            return _mix(hexv, 255, 0.5 if lum < 0.2 else 0.35)
    elif lum > 0.8:                   # light theme: darken pale brands
        return _mix(hexv, 0, 0.28)
    return "#" + hexv


def brand(slug, x, y, size, t):
    """Official logo (Simple Icons) or hexagon monogram, drawn at (x, y) in a size x size box."""
    if slug in BRANDS:
        b = BRANDS[slug]
        return (f'<path transform="translate({x} {y}) scale({size / 24:.4f})" d="{b["path"]}" '
                f'fill="{brand_color(b["hex"], t)}"/>')
    text, col = MONOS[slug]
    cx, cy, r = x + size / 2, y + size / 2, size / 2 - 1
    pts = " ".join(f"{cx + r * math.cos(math.radians(60 * i - 30)):.1f},"
                   f"{cy + r * math.sin(math.radians(60 * i - 30)):.1f}" for i in range(6))
    col = brand_color(col.lstrip("#"), t)
    fs = size * (0.34 if len(text) > 2 else 0.42)
    return (f'<polygon points="{pts}" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-width="{max(1.5, size / 22):.1f}"/>'
            f'<text x="{cx}" y="{cy + fs * .36:.1f}" fill="{col}" font-size="{fs:.1f}" font-weight="800" '
            f'text-anchor="middle" font-family="{FONT}">{escape(text)}</text>')
