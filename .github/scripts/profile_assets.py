"""Generate the static, themed SVG sections of the profile README into assets/.

Run:  python3 .github/scripts/profile_assets.py assets
Edit the DATA block below, re-run, commit the regenerated SVGs.
"""
import base64
import math
import os
import sys

from hud import THEMES, brand, chips, escape, frame, glow_attr, icon, wrap

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
W = 850
CHAR = 7.2  # px per character at font-size 12

# ----------------------------------------------------------------------------- DATA
SPOTLIGHT = dict(
    name="JQZ HOMECARE",
    sub="HOME-VISIT THERAPY MANAGEMENT PLATFORM",
    blurb="A Clean Architecture healthcare platform that manages home-visit therapy, with role-based access for "
          "admins and practitioners, built on ASP.NET Core, Angular and .NET MAUI and designed for Azure deployment.",
    points=[
        ("GEOLOCATION PIPELINE", "Multi-source resolver supporting 10+ map-link formats with a reverse-geocoding "
                                 "fallback, removing manual address entry from field-visit scheduling."),
        ("RESTFUL APIS", "Location and patient-management endpoints integrated with Geoapify geocoding, improving "
                         "data accuracy across admin and practitioner workflows."),
        ("INTEGRATIONS", "Google Maps geolocation, Firebase Cloud Messaging push notifications and an "
                         "Azure-ready deployment design."),
    ],
    tech=[("dotnet", "ASP.NET Core"), ("dotnet", ".NET MAUI"), ("angular", "Angular"), ("sqlserver", "SQL Server"),
          ("firebase", "Firebase"), ("googlemaps", "Google Maps"), ("azure", "Azure")],
)

EXPERIENCE = [
    dict(role="SOFTWARE DEVELOPER", org="Devbasis Technology", place="Lahore, Pakistan", when="JUN 2026 - PRESENT",
         bullets=[
             "Converted to full-time after a 3-month internship; own end-to-end feature delivery on JQZ HomeCare "
             "(ASP.NET Core, Angular, .NET MAUI).",
             "Engineered a multi-source geolocation pipeline (10+ map-link formats, reverse-geocoding fallback) "
             "that removed manual address entry from field-visit scheduling.",
             "Shipped location and patient-management REST APIs integrated with Geoapify, improving data accuracy "
             "across admin and practitioner workflows.",
             "Built a circular crop overlay (SkiaSharp) and ML Kit face-guided camera capture on a CameraX-backed "
             "custom MAUI Handler for ChronicleOnline.",
         ]),
    dict(role="WEB DEVELOPMENT INTERN", org="Cybros", place="Lahore, Pakistan", when="JUN 2025 - AUG 2025",
         bullets=[
             "Delivered full-stack features with PostgreSQL, MongoDB, TypeORM, React.js, Node.js and Express.js in "
             "an Agile sprint cycle; validated REST endpoints with Postman.",
         ]),
]

SKILLS = [  # (category, [(icon slug, label)])
    ("LANGUAGES", [("csharp", "C#"), ("typescript", "TypeScript"), ("javascript", "JavaScript"), ("python", "Python"),
                   ("cplusplus", "C++"), ("kotlin", "Kotlin"), ("sql", "SQL")]),
    ("FRONTEND & MOBILE", [("angular", "Angular"), ("react", "React"), ("redux", "Redux"), ("dotnet", ".NET MAUI"),
                           ("blazor", "Blazor"), ("bootstrap", "Bootstrap"), ("tailwindcss", "Tailwind")]),
    ("BACKEND & DATA", [("dotnet", "ASP.NET Core"), ("nodedotjs", "Node.js"), ("express", "Express.js"),
                        ("signalr", "SignalR"), ("socketdotio", "Socket.IO"), ("jsonwebtokens", "JWT"),
                        ("sqlserver", "SQL Server"), ("postgresql", "PostgreSQL"), ("mysql", "MySQL"),
                        ("mongodb", "MongoDB"), ("typeorm", "TypeORM"), ("fastapi", "FastAPI")]),
    ("TOOLS & CLOUD", [("git", "Git"), ("github", "GitHub"), ("docker", "Docker"), ("jenkins", "Jenkins"),
                       ("postman", "Postman"), ("swagger", "Swagger"), ("figma", "Figma"), ("firebase", "Firebase"),
                       ("googlemaps", "Google Maps"), ("azure", "Azure"), ("jira", "Jira"), ("vite", "Vite"),
                       ("pytorch", "PyTorch")]),
]

PROJECTS = [
    ("teamsync", "TeamSync", "React · Node.js · Express · MongoDB · Socket.IO", "https://github.com/AdeMaq/teamsync",
     "Remote-team workspace SaaS: workspaces, projects, Kanban tasks, real-time chat and a progress dashboard. "
     "Layered modular architecture with JWT auth.", "IN DEVELOPMENT"),
    ("rentall", "RentAll", ".NET · Angular · Stripe", "https://github.com/AdeMaq/RentAll",
     "Peer-to-peer rental marketplace with availability tracking and booking calendars. Stripe-secured deposits, "
     "JWT authentication, Swagger-documented REST APIs."),
    ("fitbot", "FitBot", "ASP.NET Core · React · FastAPI · PyTorch", "https://github.com/AdeMaq/FYP-Health-Assistant",
     "4-microservice AI fitness platform. DenseNet121 predicts BMI from a single photo (R² 0.88-0.92), with a "
     "real-time biomechanical engine for posture correction."),
    ("chronicles", "Chronicles Online", ".NET MAUI", "https://github.com/AdeMaq/ChroniclesOnlineApp",
     "Cross-platform mobile app at Devbasis Technology with a custom camera handler (SkiaSharp crop overlay, "
     "ML Kit face guidance)."),
    ("wise", "Wise Market Clone", "React · Node.js · Express · PostgreSQL", "https://github.com/AdeMaq/MyApp",
     "PERN e-commerce clone built during my Cybros internship: 15+ REST endpoints (Express.js, TypeORM), Redux "
     "across 8 modular components."),
    ("skillhunt", "Skill Hunt", "ASP.NET MVC · SQL Server · Docker", "https://github.com/AdeMaq/JobPortal-SkillHunt",
     "Role-based job portal for employers and seekers, built on Clean Architecture and SOLID principles, "
     "deployed via Docker."),
    ("weather", "Weather App", "Kotlin", "https://github.com/AdeMaq/WeatherApp",
     "Native Android weather application built with Kotlin."),
    ("election", "Online Election System", "C# · Observer Pattern · SQL Server",
     "https://github.com/AdeMaq/online-electionsystem",
     "Secure voting platform with role-based access, MFA and real-time result tracking via the Observer pattern."),
    ("youtube", "YouTube Exercise Recommender", "React · Node.js · YouTube API · NLP",
     "https://github.com/AdeMaq/youtube-exercise",
     "Rule-based NLP engine that parses fitness prompts and recommends workout videos via the YouTube API."),
]

PROJECT_ICONS = {'teamsync': ['react', 'nodedotjs', 'express', 'mongodb', 'socketdotio'], 'rentall': ['dotnet', 'angular', 'stripe', 'jsonwebtokens', 'swagger'], 'fitbot': ['dotnet', 'react', 'fastapi', 'pytorch', 'docker'], 'chronicles': ['dotnet', 'kotlin'], 'wise': ['react', 'nodedotjs', 'express', 'postgresql', 'redux'], 'skillhunt': ['dotnet', 'sqlserver', 'docker'], 'weather': ['kotlin', 'androidstudio'], 'election': ['csharp', 'sqlserver'], 'youtube': ['react', 'nodedotjs', 'youtube']}

SECTIONS = [("about", "ABOUT ME", "user"), ("spotlight", "SPOTLIGHT", "pulse"), ("experience", "EXPERIENCE", "briefcase"),
            ("stack", "TECH STACK", "chip"), ("projects", "FEATURED PROJECTS", "grid"),
            ("activity", "GITHUB ACTIVITY", "pulse"), ("certs", "CERTIFICATIONS", "cert")]

BUTTONS = [("email", "EMAIL", "mail"), ("linkedin", "LINKEDIN", "in"), ("portfolio", "PORTFOLIO", "globe")]


# ----------------------------------------------------------------------------- builders
def write(name, dark, svg):
    path = os.path.join(OUT, f"{name}{'-dark' if dark else ''}.svg")
    with open(path, "w") as f:
        f.write(svg)


def text_lines(lines, x, y, t, size=14.5, color=None, lh=22, weight=400):
    return "".join(f'<text x="{x}" y="{y + i * lh}" fill="{color or t["text"]}" font-size="{size}" '
                   f'font-weight="{weight}">{escape(l)}</text>' for i, l in enumerate(lines))


def rule(x1, x2, y, t, uid):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{t["edge"]}" stroke-opacity=".5"/>'
            f'<rect x="{x1}" y="{y - 1}" width="56" height="3" fill="url(#ac{uid})"/>')


def plain(w, h, t, uid, body):
    """Frameless SVG that still carries the shared CSS and gradients."""
    full = frame(w, h, t, uid, body)
    return full[:full.index('<polygon')] + full[full.index('<g class="a">'):]


def avatar_data_uri(dark):
    """Outline portrait generated by stylize_avatar.py (avatar-dark.png / avatar-light.png)."""
    name = "avatar-dark.png" if dark else "avatar-light.png"
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def banner(t):
    gl = glow_attr(t, "b")
    nw = 480                       # fixed text length so the layout is identical in every font
    group = 124 + 32 + nw
    x0 = (W - group) / 2
    cx, cy, r = x0 + 62, 78, 50
    nx = x0 + 156
    ticks = "".join(
        f'<line x1="{cx + 56 * math.cos(math.radians(a)):.1f}" y1="{cy + 56 * math.sin(math.radians(a)):.1f}" '
        f'x2="{cx + 62 * math.cos(math.radians(a)):.1f}" y2="{cy + 62 * math.sin(math.radians(a)):.1f}" '
        f'stroke="{t["accent"]}" stroke-width="2.5"/>' for a in (0, 90, 180, 270))
    sz = 2 * r * 1.55              # portrait slightly oversized so the face fills the circle
    photo = (f'<defs><clipPath id="av"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
             f'<radialGradient id="avbg" cx=".5" cy=".4" r=".75"><stop offset="0" stop-color="{t["bg2"]}"/>'
             f'<stop offset="1" stop-color="{t["bg1"]}"/></radialGradient>'
             f'<pattern id="avdots" width="7" height="7" patternUnits="userSpaceOnUse">'
             f'<circle cx="1" cy="1" r=".8" fill="{t["edge"]}" fill-opacity=".45"/></pattern></defs>'
             f'<g clip-path="url(#av)"><circle cx="{cx}" cy="{cy}" r="{r + 5}" fill="url(#avbg)"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r + 5}" fill="url(#avdots)"/>'
             f'<image href="{avatar_data_uri(t["fx"])}" x="{cx - sz / 2:.1f}" y="{cy - sz * .50:.1f}" width="{sz:.1f}" '
             f'height="{sz:.1f}" preserveAspectRatio="xMidYMid meet"/></g>'
             f'<circle cx="{cx}" cy="{cy}" r="{r + 3}" fill="none" stroke="url(#acb)" stroke-width="3.5"{gl}/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r + 11}" fill="none" stroke="{t["edge"]}" stroke-opacity=".7" '
             f'stroke-width="1.5" stroke-dasharray="2 6"/>{ticks}')
    body = (f'<g class="a">{photo}'
            f'<text x="{nx}" y="94" fill="{t["title"]}" font-size="44" font-weight="800" letter-spacing="8" '
            f'textLength="{nw}" lengthAdjust="spacing"{gl}>ADEEBA MAQBOOL</text>'
            f'<line x1="{nx}" y1="110" x2="{nx + nw - 14}" y2="110" stroke="{t["edge"]}" stroke-opacity=".6"/>'
            f'<rect x="{nx}" y="108.5" width="64" height="3" fill="url(#acb)"/>'
            f'<rect x="{nx + nw - 8}" y="106" width="8" height="8" fill="{t["accent"]}"/></g>')
    return frame(W, 156, t, "b", body)


def section_header(label, ic, idx, t):
    lw = len(label) * (20 * 0.6 + 3.6)
    body = (f'<g class="a">{icon(ic, 4, 11, t["accent"], 24)}'
            f'<text x="40" y="30" fill="{t["title"]}" font-size="20" font-weight="800" letter-spacing="3.6"'
            f'{glow_attr(t, "h")}>{escape(label)}</text>'
            f'<text x="{W - 6}" y="30" fill="{t["muted"]}" font-size="14" letter-spacing="2" text-anchor="end">'
            f'{idx:02d}</text>'
            f'<line x1="{40 + lw + 16}" y1="24" x2="{W - 52}" y2="24" stroke="{t["edge"]}" stroke-opacity=".55"/>'
            f'<rect x="{W - 52}" y="20" width="8" height="8" fill="{t["accent"]}"/>'
            f'<rect x="4" y="44" width="70" height="3" fill="url(#ach)"/></g>')
    return plain(W, 52, t, "h", body)


def button(label, ic, t, logo=None):
    w, h = 214, 52
    mark = brand(logo, 20, 12, 28, t) if logo else icon(ic, 20, 12, t["accent"], 28)
    body = (f'<g class="a">{mark}<text x="62" y="32" fill="{t["title"]}" font-size="15.5" font-weight="800" '
            f'letter-spacing="2.4">{label}</text></g>')
    return frame(w, h, t, "u", body)


def status(t):
    w, h = 470, 46
    body = (f'<g class="a"><circle cx="26" cy="23" r="5" fill="{t["accent"]}"{glow_attr(t, "t")}/>'
            f'<text x="42" y="28" fill="{t["title"]}" font-size="14" font-weight="800" letter-spacing="2">'
            f'OPEN TO OPPORTUNITIES</text>'
            f'<text x="{w - 20}" y="28" fill="{t["muted"]}" font-size="13.5" letter-spacing="1.6" text-anchor="end">'
            f'LAHORE, PK</text></g>')
    return frame(w, h, t, "t", body)


def spotlight(t):
    d = SPOTLIGHT
    y = 96
    body = (f'<g class="a"><text x="26" y="37" fill="{t["title"]}" font-size="21" font-weight="800" letter-spacing="3.5"'
            f'{glow_attr(t, "p")}>{d["name"]}</text>'
            f'<text x="{W - 26}" y="37" fill="{t["accent"]}" font-size="12.5" font-weight="700" letter-spacing="1.4" '
            f'text-anchor="end">{d["sub"]}</text>{rule(26, W - 26, 50, t, "p")}</g>')
    lines = wrap(d["blurb"], 88)
    body += '<g class="a" style="animation-delay:.1s">' + text_lines(lines, 26, y, t) + "</g>"
    y += len(lines) * 22 + 14
    for i, (label, txt) in enumerate(d["points"]):
        tl = wrap(txt, 60)
        hgt = max(len(tl) * 22 + 22, 52)
        body += (f'<g class="a" style="animation-delay:{.15 + i * .08:.2f}s">'
                 f'<rect x="26" y="{y}" width="{W - 52}" height="{hgt}" fill="{t["tile"]}" stroke="{t["edge"]}" '
                 f'stroke-opacity=".5"/><rect x="26" y="{y}" width="4" height="{hgt}" fill="{t["accent"]}"/>'
                 f'<text x="46" y="{y + hgt / 2 + 5}" fill="{t["accent"]}" font-size="13" font-weight="800" '
                 f'letter-spacing="1.2">{label}</text>'
                 + text_lines(tl, 272, y + 26, t, lh=22) + "</g>")
        y += hgt + 10
    cs, bottom = chips(d["tech"], 26, y + 8, W - 26, t, size=12.5, gap=8)
    body += f'<g class="a" style="animation-delay:.45s">{cs}</g>'
    return frame(W, bottom + 26, t, "p", body)


def experience_card(e, t, n):
    y = 104
    body = (f'<g class="a"><text x="26" y="37" fill="{t["title"]}" font-size="20" font-weight="800" letter-spacing="3"'
            f'{glow_attr(t, f"e{n}")}>{e["role"]}</text>'
            f'<text x="{W - 26}" y="37" fill="{t["accent"]}" font-size="14" font-weight="700" letter-spacing="1.6" '
            f'text-anchor="end">{e["when"]}</text>'
            f'<text x="26" y="77" fill="{t["title"]}" font-size="16" font-weight="800">{escape(e["org"])}</text>'
            f'<text x="{26 + len(e["org"]) * 9.8 + 18}" y="77" fill="{t["muted"]}" font-size="14.5">'
            f'{escape(e["place"])}</text>{rule(26, W - 26, 50, t, f"e{n}")}</g>')
    for i, b in enumerate(e["bullets"]):
        tl = wrap(b, 84)
        body += (f'<g class="a" style="animation-delay:{.1 + i * .08:.2f}s">'
                 f'<rect x="28" y="{y - 10}" width="9" height="9" fill="{t["accent"]}"/>'
                 + text_lines(tl, 50, y, t, lh=22) + "</g>")
        y += len(tl) * 22 + 13
    return frame(W, y + 10, t, f"e{n}", body)


def skills_card(t):
    tw, th, gap, per = 106, 106, 8, 7
    y = 26
    body = ""
    n = 0
    for label, items in SKILLS:
        body += (f'<g class="a"><text x="26" y="{y + 13}" fill="{t["accent"]}" font-size="14" font-weight="800" '
                 f'letter-spacing="2.2">{escape(label)}</text>'
                 f'<line x1="{26 + len(label) * 11.2 + 14}" y1="{y + 8}" x2="{W - 26}" y2="{y + 8}" '
                 f'stroke="{t["edge"]}" stroke-opacity=".4"/></g>')
        y += 32
        for i, (slug, name) in enumerate(items):
            x, yy = 26 + (i % per) * (tw + gap), y + (i // per) * (th + gap)
            body += (f'<g class="a" style="animation-delay:{.05 + n * .025:.3f}s">'
                     f'<rect x="{x}" y="{yy}" width="{tw}" height="{th}" fill="{t["tile"]}" stroke="{t["edge"]}" '
                     f'stroke-opacity=".5"/><rect x="{x}" y="{yy}" width="{tw}" height="3" fill="url(#ack)"/>'
                     f'{brand(slug, x + tw / 2 - 25, yy + 15, 50, t)}'
                     f'<text x="{x + tw / 2}" y="{yy + 92}" fill="{t["title"]}" font-size="13.5" font-weight="700" '
                     f'text-anchor="middle">{escape(name)}</text></g>')
            n += 1
        rows = (len(items) + per - 1) // per
        y += rows * (th + gap) + 12
    return frame(W, y - 2, t, "k", body)


def project_lines(desc):
    return wrap(desc, 40)[:5]


def project_card(pid, name, stack, desc, t, badge=None, height=250):
    w = 398
    tl = project_lines(desc)
    tag = ""
    if badge:
        bw = len(badge) * 8.4 + 20
        tag = (f'<rect x="{w - 26 - bw:.1f}" y="19" width="{bw:.1f}" height="23" fill="{t["tile"]}" stroke="{t["accent"]}"/>'
               f'<text x="{w - 26 - bw / 2:.1f}" y="35" fill="{t["accent"]}" font-size="11.5" font-weight="800" '
               f'letter-spacing="1.2" text-anchor="middle">{badge}</text>')
    icons = "".join(brand(s_, 26 + i * 40, 62, 30, t) for i, s_ in enumerate(PROJECT_ICONS.get(pid, [])))
    body = (f'<g class="a"><text x="26" y="36" fill="{t["title"]}" font-size="18" font-weight="800" letter-spacing="1.2"'
            f'{glow_attr(t, pid)}>{escape(name.upper())}</text>{tag}{rule(26, w - 26, 50, t, pid)}</g>'
            f'<g class="a" style="animation-delay:.1s">{icons}</g>'
            f'<g class="a" style="animation-delay:.18s">' + text_lines(tl, 26, 124, t, size=14, lh=21) + "</g>"
            f'<g class="a" style="animation-delay:.26s"><text x="26" y="{height - 22}" fill="{t["accent"]}" font-size="13.5" '
            f'font-weight="800" letter-spacing="1.8">VIEW REPOSITORY</text>'
            f'<path d="M{w - 44} {height - 28}h16m-6-6l6 6-6 6" fill="none" stroke="{t["accent"]}" stroke-width="2.2"/></g>')
    return frame(w, height, t, pid, body)


def footer(t):
    body = (f'<g class="a"><text x="{W / 2}" y="42" fill="{t["title"]}" font-size="18" font-weight="800" '
            f'letter-spacing="3" text-anchor="middle"{glow_attr(t, "f")}>LET\'S BUILD SOMETHING GREAT TOGETHER</text>'
            f'<text x="{W / 2}" y="72" fill="{t["muted"]}" font-size="14" letter-spacing="1" text-anchor="middle">'
            f'OPEN TO .NET, FULL-STACK AND BACKEND ROLES · LAHORE, PAKISTAN</text></g>')
    return frame(W, 104, t, "f", body)


def main():
    os.makedirs(OUT, exist_ok=True)
    logos = {"email": "gmail", "linkedin": "linkedin"}
    for dark in (False, True):
        t = THEMES[dark]
        write("banner", dark, banner(t))
        write("status", dark, status(t))
        write("spotlight", dark, spotlight(t))
        write("skills", dark, skills_card(t))
        write("footer", dark, footer(t))
        for key, label, ic in BUTTONS:
            write(f"btn-{key}", dark, button(label, ic, t, logos.get(key)))
        for i, (key, label, ic) in enumerate(SECTIONS, 1):
            write(f"h-{key}", dark, section_header(label, ic, i, t))
        for n, e in enumerate(EXPERIENCE):
            write(f"exp-{n}", dark, experience_card(e, t, n))
        card_h = 124 + max(len(project_lines(p[4])) for p in PROJECTS) * 21 + 58
        for pid, name, stack, url, desc, *badge in PROJECTS:
            write(f"proj-{pid}", dark, project_card(pid, name, stack, desc, t, badge[0] if badge else None, card_h))


if __name__ == "__main__":
    main()
