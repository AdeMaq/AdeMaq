"""Generate the static, themed SVG sections of the profile README into assets/.

Run:  python3 .github/scripts/profile_assets.py assets
Edit the DATA block below, re-run, commit the regenerated SVGs.
"""
import os
import sys

from hud import THEMES, chips, escape, frame, glow_attr, icon, wrap

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
W = 850
CHAR = 6.3  # px per character at font-size 10.5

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
    tech=["ASP.NET Core", ".NET MAUI", "Angular", "SQL Server", "Firebase", "Google Maps", "Azure"],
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

SKILLS = [
    ("LANGUAGES", ["C#", "TypeScript", "JavaScript", "Python", "C++", "SQL", "Kotlin"]),
    ("FRONTEND & MOBILE", ["Angular", "React", "Redux", ".NET MAUI", "Blazor WASM", "Bootstrap"]),
    ("BACKEND & DATA", ["ASP.NET Core", "Node.js", "Express.js", "SignalR", "SQL Server", "PostgreSQL",
                        "MySQL", "MongoDB", "TypeORM"]),
    ("TOOLS & PRACTICES", ["Git / GitHub", "Docker", "Jenkins", "Postman", "Swagger", "Figma", "Clean Architecture",
                           "REST APIs", "JWT", "Agile / Scrum", "CI/CD"]),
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

SECTIONS = [("about", "ABOUT ME", "user"), ("spotlight", "SPOTLIGHT", "pulse"), ("experience", "EXPERIENCE", "briefcase"),
            ("stack", "TECH STACK", "chip"), ("projects", "FEATURED PROJECTS", "grid"),
            ("activity", "GITHUB ACTIVITY", "pulse"), ("certs", "CERTIFICATIONS", "cert")]

BUTTONS = [("email", "EMAIL", "mail"), ("linkedin", "LINKEDIN", "in"), ("portfolio", "PORTFOLIO", "globe")]


# ----------------------------------------------------------------------------- builders
def write(name, dark, svg):
    path = os.path.join(OUT, f"{name}{'-dark' if dark else ''}.svg")
    with open(path, "w") as f:
        f.write(svg)


def text_lines(lines, x, y, t, size=10.5, color=None, lh=16, weight=400):
    return "".join(f'<text x="{x}" y="{y + i * lh}" fill="{color or t["text"]}" font-size="{size}" '
                   f'font-weight="{weight}">{escape(l)}</text>' for i, l in enumerate(lines))


def banner(t):
    gl = glow_attr(t, "b")
    ticks = "".join(f'<rect x="{26 + i * 9}" y="{78 - (i % 3) * 5}" width="4" height="{8 + (i % 3) * 5}" '
                    f'fill="{t["accent"]}" opacity="{.25 + .08 * (i % 5)}"/>' for i in range(9))
    ticks_r = "".join(f'<rect x="{W - 26 - 4 - i * 9}" y="{78 - (i % 3) * 5}" width="4" height="{8 + (i % 3) * 5}" '
                      f'fill="{t["accent2"]}" opacity="{.25 + .08 * (i % 5)}"/>' for i in range(9))
    body = (f'<g class="a">{ticks}{ticks_r}'
            f'<line x1="26" y1="40" x2="190" y2="40" stroke="{t["edge"]}" stroke-opacity=".5"/>'
            f'<line x1="{W - 190}" y1="40" x2="{W - 26}" y2="40" stroke="{t["edge"]}" stroke-opacity=".5"/>'
            f'<line x1="26" y1="110" x2="190" y2="110" stroke="{t["edge"]}" stroke-opacity=".5"/>'
            f'<line x1="{W - 190}" y1="110" x2="{W - 26}" y2="110" stroke="{t["edge"]}" stroke-opacity=".5"/>'
            f'<text x="{W / 2}" y="87" fill="{t["title"]}" font-size="38" font-weight="700" letter-spacing="9" '
            f'text-anchor="middle"{gl}>ADEEBA MAQBOOL</text></g>')
    return frame(W, 150, t, "b", body)


def section_header(label, ic, idx, t):
    body = (f'<g class="a">{icon(ic, 4, 11, t["accent"], 18)}'
            f'<text x="32" y="25" fill="{t["title"]}" font-size="14" font-weight="700" letter-spacing="3"'
            f'{glow_attr(t, "h")}>{escape(label)}</text>'
            f'<text x="{W - 6}" y="25" fill="{t["muted"]}" font-size="10" letter-spacing="2" text-anchor="end">'
            f'{idx:02d}</text>'
            f'<line x1="{32 + len(label) * 11 + 14}" y1="20" x2="{W - 44}" y2="20" stroke="{t["edge"]}" '
            f'stroke-opacity=".45"/><rect x="{W - 44}" y="17" width="6" height="6" fill="{t["accent"]}"/>'
            f'<rect x="4" y="38" width="60" height="2" fill="url(#ach)"/></g>')
    return plain(W, 44, t, "h", body)


def plain(w, h, t, uid, body):
    """Frameless SVG (shares CSS + gradients with HUD frame)."""
    full = frame(w, h, t, uid, body)
    # strip the polygon frame + brackets, keep defs/css/body
    start = full.index('<polygon')
    end = full.index('<g class="a">')
    return full[:start] + full[end:]


def button(label, ic, t):
    w, h = 172, 40
    body = (f'<g class="a">{icon(ic, 18, 12, t["accent"], 16)}'
            f'<text x="44" y="25" fill="{t["title"]}" font-size="11" font-weight="700" letter-spacing="2.2">'
            f'{label}</text></g>')
    return frame(w, h, t, "u", body)


def status(t):
    w, h = 360, 34
    body = (f'<g class="a"><circle cx="22" cy="17" r="3.5" fill="{t["accent"]}"{glow_attr(t, "t")}/>'
            f'<text x="34" y="21" fill="{t["title"]}" font-size="10" font-weight="700" letter-spacing="1.8">'
            f'OPEN TO OPPORTUNITIES</text>'
            f'<text x="{w - 18}" y="21" fill="{t["muted"]}" font-size="10" letter-spacing="1.5" text-anchor="end">'
            f'LAHORE, PK</text></g>')
    return frame(w, h, t, "t", body)


def spotlight(t):
    d = SPOTLIGHT
    y = 84
    body = (f'<g class="a"><text x="26" y="33" fill="{t["title"]}" font-size="15" font-weight="700" letter-spacing="3"'
            f'{glow_attr(t, "p")}>{d["name"]}</text>'
            f'<text x="{W - 26}" y="33" fill="{t["accent"]}" font-size="9.5" letter-spacing="1.8" text-anchor="end">'
            f'{d["sub"]}</text><line x1="26" y1="44" x2="{W - 26}" y2="44" stroke="{t["edge"]}" stroke-opacity=".35"/>'
            f'<rect x="26" y="43" width="46" height="2" fill="url(#acp)"/></g>')
    lines = wrap(d["blurb"], 118)
    body += '<g class="a" style="animation-delay:.1s">' + text_lines(lines, 26, y, t, color=t["text"]) + "</g>"
    y += len(lines) * 16 + 12
    for i, (label, txt) in enumerate(d["points"]):
        tl = wrap(txt, 88)
        hgt = max(len(tl) * 15 + 14, 36)
        body += (f'<g class="a" style="animation-delay:{.15 + i * .08:.2f}s">'
                 f'<rect x="26" y="{y}" width="{W - 52}" height="{hgt}" fill="{t["tile"]}" stroke="{t["edge"]}" '
                 f'stroke-opacity=".3"/><rect x="26" y="{y}" width="3" height="{hgt}" fill="{t["accent"]}"/>'
                 f'<text x="44" y="{y + 20}" fill="{t["accent"]}" font-size="9.5" font-weight="700" '
                 f'letter-spacing="1.4">{label}</text>'
                 + text_lines(tl, 228, y + 19, t, size=10.5, lh=15) + "</g>")
        y += hgt + 8
    cs, bottom = chips(d["tech"], 26, y + 6, W - 26, t)
    body += f'<g class="a" style="animation-delay:.45s">{cs}</g>'
    return frame(W, bottom + 24, t, "p", body)


def experience_card(e, t, n):
    y = 88
    body = (f'<g class="a"><text x="26" y="33" fill="{t["title"]}" font-size="14" font-weight="700" letter-spacing="2.5"'
            f'{glow_attr(t, f"e{n}")}>{e["role"]}</text>'
            f'<text x="{W - 26}" y="33" fill="{t["accent"]}" font-size="10" letter-spacing="1.8" text-anchor="end">'
            f'{e["when"]}</text>'
            f'<text x="26" y="62" fill="{t["text"]}" font-size="11.5" font-weight="700">{escape(e["org"])}</text>'
            f'<text x="{26 + len(e["org"]) * 7.2 + 14}" y="62" fill="{t["muted"]}" font-size="10.5">'
            f'{escape(e["place"])}</text>'
            f'<line x1="26" y1="44" x2="{W - 26}" y2="44" stroke="{t["edge"]}" stroke-opacity=".35"/>'
            f'<rect x="26" y="43" width="46" height="2" fill="url(#ace{n})"/></g>')
    for i, b in enumerate(e["bullets"]):
        tl = wrap(b, 112)
        body += (f'<g class="a" style="animation-delay:{.1 + i * .08:.2f}s">'
                 f'<rect x="28" y="{y - 8}" width="6" height="6" fill="{t["accent"]}"/>'
                 + text_lines(tl, 46, y, t, lh=15) + "</g>")
        y += len(tl) * 15 + 9
    return frame(W, y + 8, t, f"e{n}", body)


def skills_card(t):
    y = 28
    body = ""
    for i, (label, items) in enumerate(SKILLS):
        cs, bottom = chips(items, 190, y, W - 26, t)
        body += (f'<g class="a" style="animation-delay:{i * .08:.2f}s">'
                 f'<text x="26" y="{y + 13}" fill="{t["accent"]}" font-size="10" font-weight="700" '
                 f'letter-spacing="1.8">{escape(label)}</text>{cs}</g>')
        y = bottom + 20
        if i < len(SKILLS) - 1:
            body += (f'<line x1="26" y1="{y - 10}" x2="{W - 26}" y2="{y - 10}" stroke="{t["edge"]}" '
                     f'stroke-opacity=".2" stroke-dasharray="3 4"/>')
    return frame(W, y - 4, t, "k", body)


def project_card(pid, name, stack, desc, t, badge=None):
    w = 398
    tl = wrap(desc, 56)[:3]
    tag = ""
    if badge:
        bw = len(badge) * 6.4 + 16
        tag = (f'<rect x="{w - 26 - bw:.1f}" y="21" width="{bw:.1f}" height="17" fill="{t["tile"]}" stroke="{t["accent"]}"/>'
               f'<text x="{w - 26 - bw / 2:.1f}" y="33" fill="{t["accent"]}" font-size="8.5" font-weight="700" '
               f'letter-spacing="1.2" text-anchor="middle">{badge}</text>')
    body = (f'<g class="a"><text x="26" y="33" fill="{t["title"]}" font-size="13" font-weight="700" letter-spacing="1.2"'
            f'{glow_attr(t, pid)}>{escape(name.upper())}</text>'
            f'{tag}<line x1="26" y1="44" x2="{w - 26}" y2="44" stroke="{t["edge"]}" stroke-opacity=".35"/>'
            f'<rect x="26" y="43" width="46" height="2" fill="url(#ac{pid})"/>'
            f'<text x="26" y="64" fill="{t["accent"]}" font-size="9.5" letter-spacing=".6">{escape(stack)}</text></g>'
            f'<g class="a" style="animation-delay:.12s">' + text_lines(tl, 26, 88, t, lh=15) + "</g>"
            f'<g class="a" style="animation-delay:.2s"><text x="26" y="150" fill="{t["accent"]}" font-size="9.5" '
            f'font-weight="700" letter-spacing="1.8">VIEW REPOSITORY</text>'
            f'<path d="M{w - 40} 145h12m-4-4l4 4-4 4" fill="none" stroke="{t["accent"]}" stroke-width="1.5"/></g>')
    return frame(w, 166, t, pid, body)


def footer(t):
    body = (f'<g class="a"><text x="{W / 2}" y="36" fill="{t["title"]}" font-size="13" font-weight="700" '
            f'letter-spacing="3" text-anchor="middle"{glow_attr(t, "f")}>LET\'S BUILD SOMETHING GREAT TOGETHER</text>'
            f'<text x="{W / 2}" y="60" fill="{t["muted"]}" font-size="10.5" letter-spacing="1" text-anchor="middle">'
            f'OPEN TO .NET, FULL-STACK AND BACKEND ROLES · LAHORE, PAKISTAN</text></g>')
    return frame(W, 84, t, "f", body)


def main():
    os.makedirs(OUT, exist_ok=True)
    for dark in (False, True):
        t = THEMES[dark]
        write("banner", dark, banner(t))
        write("status", dark, status(t))
        write("spotlight", dark, spotlight(t))
        write("skills", dark, skills_card(t))
        write("footer", dark, footer(t))
        for key, label, ic in BUTTONS:
            write(f"btn-{key}", dark, button(label, ic, t))
        for i, (key, label, ic) in enumerate(SECTIONS, 1):
            write(f"h-{key}", dark, section_header(label, ic, i, t))
        for n, e in enumerate(EXPERIENCE):
            write(f"exp-{n}", dark, experience_card(e, t, n))
        for pid, name, stack, url, desc, *badge in PROJECTS:
            write(f"proj-{pid}", dark, project_card(pid, name, stack, desc, t, badge[0] if badge else None))


if __name__ == "__main__":
    main()
