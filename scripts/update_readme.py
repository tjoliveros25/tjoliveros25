#!/usr/bin/env python3
"""Draw the profile banner and cards in the Mission Briefing style of tjoliveros25.github.io.

Writes assets/banner.svg and assets/cards/*.svg (stats, projects, activity, section headers)
as plain SVG images for the README. Run daily by .github/workflows/update-readme.yml, which
passes the workflow's GITHUB_TOKEN so live numbers come from the GitHub GraphQL API.

Local preview without the network:
    python scripts/update_readme.py --sample       # made-up numbers, to check the layout
    python scripts/update_readme.py --placeholder  # "--" everywhere, for a first commit
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "tjoliveros25")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "assets", "cards")

# ---------------------------------------------------------------- what the cards say (edit here)
PROFILE = {
    "tag": "// CYBERSECURITY · AFROTC",
    "name": "Tristan James Oliveros",
    "role": "Cybersecurity student · ICS/SCADA team lead",
    "tagline": "I secure systems, lead small teams, and build tools that make security work easier to check.",
    "facts": [("SCHOOL", "Fayetteville State · 2029"), ("DEGREE", "B.S. Cybersecurity & CS"),
              ("ROTC", "AFROTC Det 607"), ("HONORS", "VICEROY Scholar")],
    "status": "OPEN TO INTERNSHIPS & RESEARCH",
    "ops": "CompTIA Security+ · ICS/SCADA research paper",
    "site": "tjoliveros25.github.io",
}
# repo, title, one-line context, description, stack tags, award (amber pill) or None, icon
PROJECTS = [
    ("cmmc-preflight", "CMMC Preflight", "Hackathon build · live",
     "Browser-only checker that tests a defense supplier's Terraform plan against 10 NIST SP 800-171 settings and explains each fix.",
     ["JavaScript", "Terraform", "AWS"], "1st place · NPower + MetLife", "shield"),
    ("diningin", "DiningIn", "Event tool · live",
     "Seating planner for formal events: draw the room to scale, seat every guest, then run the door on the night.",
     ["HTML", "JavaScript", "Supabase"], None, "tables"),
    ("det607-warrior-knowledge", "Warrior Knowledge", "AFROTC Det 607 · live",
     "Six-week study site for cadets with flashcards, picture questions, a timeline and a practice test.",
     ["HTML", "CSS", "JavaScript"], None, "medal"),
    ("afoqt-study-library", "AFOQT Study Library", "Open resource",
     "Index of official and free AFOQT and TBAS resources for cadets, with no test questions.",
     ["Markdown", "GitHub Actions"], None, "book"),
    ("htb-research-helper", "HTB Research Helper", "Research tooling",
     "Collects and validates evidence for a study on AI-generated penetration-test reports; v2 continued by @JxDog72.",
     ["Python", "Nmap", "Linux"], None, "terminal"),
    ("tjoliveros25.github.io", "tjoliveros25.github.io", "Portfolio",
     "My site: a terminal intro that opens into a mission briefing.",
     ["HTML", "CSS", "JavaScript"], None, "globe"),
]

# ---------------------------------------------------------------- Mission Briefing palette (from the site's CSS)
W = 840
BG, BG2 = "#0a1020", "#0e1628"
CARD = "#111a2d"                      # rgba(30,41,59,.35) over the page
LINE = "#38bdf8"                      # used with stroke-opacity .14-.35
HEAD, TEXT, MUT = "#e2e8f0", "#93a4c3", "#64748b"
ACCENT, TEAL, OK, AMBER = "#38bdf8", "#5eead4", "#4ade80", "#fcd34d"
TERM_BG, TERM_LINE, TERM_GREEN = "#0a1210", "#1f3b2a", "#39ff88"
HEAT = ["#142036", "#0c3b5c", "#0b5c8c", "#0ea5e9", "#7dd3fc"]
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Roboto,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'Cascadia Code','JetBrains Mono',Menlo,Consolas,monospace"


def svg(w, h, body, title, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<title>{escape(title)}</title><defs>{defs}</defs>{body}</svg>\n')


def panel(w, h, uid, glow=True, r=14):
    """Page-style background: navy gradient, 40px grid, cyan glow top-left, thin cyan border."""
    d = (f'<linearGradient id="bg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>'
         f'<pattern id="grid{uid}" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#64d2ff" stroke-opacity=".05"/></pattern>'
         f'<radialGradient id="glow{uid}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(0 0) scale({w * .6} {h * 1.4})"><stop offset="0" stop-color="{ACCENT}" stop-opacity=".16"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>'
         f'<clipPath id="clip{uid}"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>')
    b = (f'<g clip-path="url(#clip{uid})"><rect width="{w}" height="{h}" fill="url(#bg{uid})"/><rect width="{w}" height="{h}" fill="url(#grid{uid})"/>'
         + (f'<rect width="{w}" height="{h}" fill="url(#glow{uid})"/>' if glow else "") + "</g>"
         f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="none" stroke="{LINE}" stroke-opacity=".18"/>')
    return d, b


def tag(s, x, y, size=11.5, color=ACCENT):
    return f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" letter-spacing="2" fill="{color}">{escape(s)}</text>'


def cell(x, y, w, h, label, value, vsize=14.5, vcolor=HEAD, vfont=None, scale=1):
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{8 * scale}" fill="{CARD}" fill-opacity=".85" stroke="{LINE}" stroke-opacity=".16"/>'
            f'<text x="{x + 12 * scale}" y="{y + 20 * scale}" font-family="{MONO}" font-size="{10 * scale}" letter-spacing="{1.5 * scale}" fill="{MUT}">{escape(label)}</text>'
            f'<text x="{x + 12 * scale}" y="{y + h - 13 * scale}" font-family="{vfont or SANS}" font-size="{vsize}" font-weight="600" fill="{vcolor}">{escape(value)}</text>')


def wrap(text, limit):
    lines, cur = [], ""
    for w_ in text.split():
        if cur and len(cur) + 1 + len(w_) > limit:
            lines.append(cur)
            cur = w_
        else:
            cur = f"{cur} {w_}".strip()
    return lines + ([cur] if cur else [])


def short(n):
    if n is None:
        return "--"
    if n >= 10000:
        return f"{n / 1000:.0f}K"
    if n >= 1000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    return f"{n:,}"


# ---------------------------------------------------------------- banner (the site's hero, as a card)
def banner(d):
    w, h = W, 380
    defs, b = panel(w, h, "b")
    p = PROFILE
    parts = [b, tag(p["tag"], 36, 50)]
    parts.append(f'<text x="34" y="100" font-family="{SANS}" font-size="33" font-weight="800" fill="{HEAD}" letter-spacing="-.4">{escape(p["name"])}</text>')
    parts.append(f'<text x="36" y="132" font-family="{SANS}" font-size="16.5" fill="#cbd5e1">{escape(p["role"])}</text>')
    for i, line in enumerate(wrap(p["tagline"], 46)):
        parts.append(f'<text x="36" y="{164 + i * 21}" font-family="{SANS}" font-size="14" fill="{TEXT}">{escape(line)}</text>')
    # status box (like the site's)
    sy = 218
    parts.append(f'<rect x="36.5" y="{sy + .5}" width="396" height="55" rx="8" fill="{ACCENT}" fill-opacity=".06" stroke="{LINE}" stroke-opacity=".3"/>')
    parts.append(f'<text x="50" y="{sy + 22}" font-family="{MONO}" font-size="10.8" fill="{ACCENT}">STATUS: <tspan fill="{OK}">● {escape(p["status"])}</tspan></text>')
    parts.append(f'<text x="50" y="{sy + 42}" font-family="{MONO}" font-size="10.8" fill="{ACCENT}">CURRENT OPS: <tspan fill="{HEAD}">{escape(p["ops"])}</tspan></text>')
    # right: mission fact cells, 2 x 2
    parts.append(tag("// MISSION", 446, 50))
    cw, ch, gx = 171, 58, 12
    for i, (k, v) in enumerate(p["facts"]):
        x, y = 446 + (i % 2) * (cw + gx), 66 + (i // 2) * (ch + 12)
        parts.append(cell(x, y, cw, ch, k, v, 13))
    # radar (from the old banner, recolored)
    rx, ry = 640, 246
    radar = "".join(f'<circle cx="{rx}" cy="{ry}" r="{r}" fill="none" stroke="{ACCENT}" stroke-opacity="{o}"/>' for r, o in ((44, .25), (28, .2), (12, .2)))
    radar += (f'<line x1="{rx - 50}" y1="{ry}" x2="{rx + 50}" y2="{ry}" stroke="{ACCENT}" stroke-opacity=".15"/>'
              f'<line x1="{rx}" y1="{ry - 48}" x2="{rx}" y2="{ry + 48}" stroke="{ACCENT}" stroke-opacity=".15"/>'
              f'<g><path d="M{rx} {ry} L{rx + 44} {ry} A44 44 0 0 0 {rx + 31} {ry - 31} Z" fill="{ACCENT}" fill-opacity=".18"/>'
              f'<animateTransform attributeName="transform" type="rotate" from="0 {rx} {ry}" to="-360 {rx} {ry}" dur="6s" repeatCount="indefinite"/></g>'
              f'<circle cx="{rx + 22}" cy="{ry - 17}" r="3" fill="{OK}"><animate attributeName="opacity" values="1;.25;1" dur="3s" repeatCount="indefinite"/></circle>'
              f'<circle cx="{rx - 30}" cy="{ry + 14}" r="2.5" fill="{ACCENT}"><animate attributeName="opacity" values=".3;1;.3" dur="4s" repeatCount="indefinite"/></circle>')
    parts.append(radar)
    parts.append(f'<text x="{rx + 70}" y="{ry - 30}" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{MUT}">DET 607</text>'
                 f'<text x="{rx + 70}" y="{ry - 14}" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{MUT}">ICS/SCADA</text>'
                 f'<text x="{rx + 70}" y="{ry + 2}" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{MUT}">CTF</text>')
    # terminal strip
    ty = 298
    parts.append(f'<rect x="36.5" y="{ty + .5}" width="{w - 73}" height="46" rx="8" fill="{TERM_BG}" stroke="{TERM_LINE}"/>')
    parts.append(f'<text x="54" y="{ty + 28}" font-family="{MONO}" font-size="13.5" fill="{TERM_GREEN}">guest@oliveros:~$ <tspan fill="{HEAD}">open </tspan><tspan fill="{ACCENT}">{escape(p["site"])}</tspan></text>')
    cx = 54 + (len("guest@oliveros:~$ open ") + len(p["site"])) * 8.15 + 4
    parts.append(f'<rect x="{cx:.0f}" y="{ty + 15}" width="8" height="17" fill="{TERM_GREEN}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    parts.append(f'<text x="{w - 54}" y="{ty + 28}" text-anchor="end" font-family="{MONO}" font-size="11" fill="#6f9c82">press ` on the site to open the terminal</text>')
    return svg(w, h, "".join(parts), f"{p['name']}: {p['role']}", defs)


# ---------------------------------------------------------------- stats
def stats_card(d):
    w, h = W, 122
    defs, b = panel(w, h, "s", glow=False)
    items = [("COMMITS", short(d["commits"])), ("PULL REQUESTS", short(d["prs"])),
             ("STARS EARNED", short(d["stars"])), ("BEST STREAK", "--" if d["best"] is None else f"{d['best']} days")]
    parts = [b, tag("// TELEMETRY", 24, 30)]
    meta = f"live from GitHub · {short(d['followers'])} followers · {short(d['repos'])} public repos"
    parts.append(f'<text x="{w - 24}" y="30" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUT}">{escape(meta)}</text>')
    cw = (w - 48 - 3 * 12) / 4
    for i, (k, v) in enumerate(items):
        parts.append(cell(24 + i * (cw + 12), 44, cw, 56, k, v, 20, HEAD))
    return svg(w, h, "".join(parts), "GitHub stats: commits, pull requests, stars earned, best streak", defs)


# ---------------------------------------------------------------- section headers
def header(name):
    w, h = W, 40
    t = tag("// " + name, 2, 25, 13)
    x = 2 + (len(name) + 3) * 9.9 + 14
    return svg(w, h, t + f'<line x1="{x:.0f}" y1="20.5" x2="{w - 2}" y2="20.5" stroke="{LINE}" stroke-opacity=".22"/>', name.title())


# ---------------------------------------------------------------- project cards (drawn at 2x, shown at 49%)
ICONS = {  # 24x24 line icons
    "shield": '<path d="M12 2.5 4.5 5.5v6c0 4.6 3.2 8.6 7.5 10 4.3-1.4 7.5-5.4 7.5-10v-6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "tables": '<circle cx="12" cy="12" r="4"/><circle cx="12" cy="3.5" r="1.6"/><circle cx="12" cy="20.5" r="1.6"/><circle cx="3.5" cy="12" r="1.6"/><circle cx="20.5" cy="12" r="1.6"/><circle cx="6" cy="6" r="1.4"/><circle cx="18" cy="18" r="1.4"/><circle cx="18" cy="6" r="1.4"/><circle cx="6" cy="18" r="1.4"/>',
    "medal": '<circle cx="12" cy="15" r="5.5"/><path d="M8.5 10.5 6 2.5h4l2 5 2-5h4l-2.5 8"/><path d="m12 12.3.9 1.8 2 .3-1.45 1.4.35 2-1.8-.95-1.8.95.35-2L9.1 14.4l2-.3z"/>',
    "book": '<path d="M3.5 5.5c2.8-1.3 5.6-1.3 8.5 0v14c-2.9-1.3-5.7-1.3-8.5 0z"/><path d="M12 5.5c2.9-1.3 5.7-1.3 8.5 0v14c-2.8-1.3-5.6-1.3-8.5 0"/>',
    "terminal": '<rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="m6.5 9.5 3 2.5-3 2.5M11.5 15h5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9S14.6 18.4 12 21c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/>',
}


def project_card(p, info):
    w, h = W, 360
    repo, title, ctx, desc, stack, award, icon = p
    defs, b = panel(w, h, "p" + repo.replace(".", ""), glow=True, r=22)
    parts = [b]
    parts.append(f'<rect x="40" y="40" width="84" height="84" rx="18" fill="{ACCENT}" fill-opacity=".1" stroke="{LINE}" stroke-opacity=".35"/>')
    parts.append(f'<g transform="translate(58 58) scale(2)" fill="none" stroke="{ACCENT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>')
    parts.append(f'<text x="150" y="78" font-family="{SANS}" font-size="34" font-weight="700" fill="{HEAD}">{escape(title)}</text>')
    parts.append(f'<text x="150" y="114" font-family="{MONO}" font-size="21" letter-spacing="1" fill="{MUT}">{escape(ctx.upper())}</text>')
    y = 170
    for i, line in enumerate(wrap(desc, 54)[:3]):
        parts.append(f'<text x="40" y="{y + i * 34}" font-family="{SANS}" font-size="25" fill="{TEXT}">{escape(line)}</text>')
    # footer: award pill or stack tags, then stars and language
    fy, x = 306, 40
    if award:
        aw = len(award) * 13.2 + 70
        parts.append(f'<rect x="{x}" y="{fy - 26}" width="{aw:.0f}" height="40" rx="20" fill="{AMBER}" fill-opacity=".1" stroke="{AMBER}" stroke-opacity=".35"/>')
        parts.append(f'<text x="{x + 20}" y="{fy}" font-family="{MONO}" font-size="21" font-weight="600" fill="{AMBER}">🏆 {escape(award)}</text>')
        x += aw + 12
    for s in stack:
        if award and x > w - 330:
            break
        tw = len(s) * 12.6 + 36
        parts.append(f'<rect x="{x:.0f}" y="{fy - 26}" width="{tw:.0f}" height="40" rx="20" fill="#2dd4bf" fill-opacity=".1"/>')
        parts.append(f'<text x="{x + 18:.0f}" y="{fy}" font-family="{MONO}" font-size="21" fill="{TEAL}">{escape(s)}</text>')
        x += tw + 10
    stars = (info or {}).get("stars")
    parts.append(f'<text x="{w - 40}" y="{fy}" text-anchor="end" font-family="{MONO}" font-size="22" fill="{TEXT}">★ {"--" if stars is None else stars}</text>')
    return svg(w, h, "".join(parts), f"{title}: {desc}", defs)


# ---------------------------------------------------------------- activity
def activity_card(d):
    w, h, cols, cell_, gap = W, 228, 26, 14, 4
    defs, b = panel(w, h, "a", glow=False)
    parts = [b, tag("// ACTIVITY", 24, 32), f'<text x="{24 + 14 * 9.9 + 10:.0f}" y="32" font-family="{MONO}" font-size="11" fill="{MUT}">last 26 weeks</text>']
    today = dt.date.fromisoformat(d["today"]) if d.get("today") else dt.date.today()
    end = today + dt.timedelta(days=(5 - today.weekday()) % 7)
    start = end - dt.timedelta(days=cols * 7 - 1)
    counts = dict(d.get("days") or [])
    nz = sorted(c for c in counts.values() if c > 0)
    q = [nz[int(len(nz) * f)] for f in (.25, .5, .75)] if nz else [1, 2, 3]
    x0, y0 = 24, 52
    for i in range(cols * 7):
        day = start + dt.timedelta(days=i)
        if day > today:
            continue
        c = counts.get(day.isoformat(), 0)
        lvl = 0 if not c else 1 + sum(c > t for t in q)
        parts.append(f'<rect x="{x0 + (i // 7) * (cell_ + gap)}" y="{y0 + (i % 7) * (cell_ + gap)}" width="{cell_}" height="{cell_}" rx="3" fill="{HEAT[min(lvl, 4)]}"/>')
    # legend
    ly = y0 + 7 * (cell_ + gap) + 12
    parts.append(f'<text x="{x0}" y="{ly + 9}" font-family="{MONO}" font-size="10" fill="{MUT}">less</text>')
    for i, c in enumerate(HEAT):
        parts.append(f'<rect x="{x0 + 34 + i * 16}" y="{ly}" width="11" height="11" rx="2" fill="{c}"/>')
    parts.append(f'<text x="{x0 + 34 + 5 * 16 + 4}" y="{ly + 9}" font-family="{MONO}" font-size="10" fill="{MUT}">more</text>')
    days_ = lambda n: "--" if n is None else f"{n} day" + ("" if n == 1 else "s")
    sx, cw = x0 + cols * (cell_ + gap) + 22, w - (x0 + cols * (cell_ + gap) + 22) - 24
    for i, (k, v) in enumerate([("CURRENT STREAK", days_(d["current"])), ("BEST STREAK", days_(d["best"])),
                                ("PAST YEAR", "--" if d["year"] is None else f"{d['year']:,} contributions")]):
        parts.append(cell(sx, 46 + i * 58, cw, 50, k, v, 15))
    return svg(w, h, "".join(parts), "Contribution activity for the last 26 weeks, streaks and past-year total", defs)


# ---------------------------------------------------------------- data
def gql(query, variables=None):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set")
    req = urllib.request.Request("https://api.github.com/graphql", method="POST",
                                 data=json.dumps({"query": query, "variables": variables or {}}).encode(),
                                 headers={"Authorization": f"Bearer {token}", "User-Agent": f"{USER}-profile-cards",
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if res.get("errors") and not res.get("data"):
        sys.exit("GitHub API error: " + json.dumps(res["errors"])[:400])
    return res["data"]


def streaks(days, today):
    counts = dict(days)
    best = run = 0
    d = min(dt.date.fromisoformat(x) for x in counts) if counts else today
    while d <= today:
        run = run + 1 if counts.get(d.isoformat(), 0) > 0 else 0
        best = max(best, run)
        d += dt.timedelta(days=1)
    cur, d = 0, today
    if counts.get(d.isoformat(), 0) == 0:  # today still counts as open
        d -= dt.timedelta(days=1)
    while counts.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    return cur, best


def fetch():
    u = gql("""query($l:String!){user(login:$l){createdAt followers{totalCount} pullRequests{totalCount}
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100){totalCount nodes{stargazerCount}}}}""",
            {"l": USER})["user"]
    today = dt.datetime.now(dt.timezone.utc).date()
    first = int(u["createdAt"][:4])
    parts = [f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z")'
             '{totalCommitContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}'
             for y in range(first, today.year + 1)]
    alias = " ".join(f'p{i}:repository(owner:$l,name:"{p[0]}"){{stargazerCount}}' for i, p in enumerate(PROJECTS))
    c = gql(f'query($l:String!){{user(login:$l){{{" ".join(parts)}}} {alias}}}', {"l": USER})
    days, commits = [], 0
    for y in range(first, today.year + 1):
        col = c["user"][f"y{y}"]
        commits += col["totalCommitContributions"]
        for wk in col["contributionCalendar"]["weeks"]:
            days += [(x["date"], x["contributionCount"]) for x in wk["contributionDays"]]
    days = [x for x in days if x[0] <= today.isoformat()]
    cur, best = streaks(days, today)
    year_ago = (today - dt.timedelta(days=365)).isoformat()
    projects = {p[0]: {"stars": c[f"p{i}"]["stargazerCount"]} for i, p in enumerate(PROJECTS) if c.get(f"p{i}")}
    return {"followers": u["followers"]["totalCount"], "repos": u["repositories"]["totalCount"],
            "stars": sum(n["stargazerCount"] for n in u["repositories"]["nodes"]), "prs": u["pullRequests"]["totalCount"],
            "commits": commits, "current": cur, "best": best, "year": sum(n for x, n in days if x > year_ago),
            "days": days, "today": today.isoformat(), "projects": projects}


def sample():
    import random
    random.seed(7)
    today = dt.date(2027, 1, 2)
    days = [((today - dt.timedelta(days=i)).isoformat(), random.choice([0, 0, 1, 2, 3, 5, 8])) for i in range(400)]
    cur, best = streaks(days, today)
    return {"followers": 24, "repos": 11, "stars": 31, "prs": 57, "commits": 1284, "current": cur, "best": best,
            "year": sum(n for _, n in days[:365]), "days": days, "today": today.isoformat(),
            "projects": {p[0]: {"stars": s} for p, s in zip(PROJECTS, [6, 3, 2, 4, 1, 1])}}


def placeholder():
    return {"followers": None, "repos": None, "stars": None, "prs": None, "commits": None, "current": None,
            "best": None, "year": None, "days": [], "today": None, "projects": {}}


def main():
    d = sample() if "--sample" in sys.argv else placeholder() if "--placeholder" in sys.argv else fetch()
    os.makedirs(OUT, exist_ok=True)
    files = {os.path.join(ROOT, "assets", "banner.svg"): banner(d),
             os.path.join(OUT, "stats.svg"): stats_card(d), os.path.join(OUT, "activity.svg"): activity_card(d)}
    for sec in ["PROJECTS", "SCOREBOARD", "RESEARCH", "TOOLBOX", "CONNECT"]:
        files[os.path.join(OUT, f"h-{sec.lower()}.svg")] = header(sec)
    for p in PROJECTS:
        files[os.path.join(OUT, f"project-{p[0].replace('.', '-')}.svg")] = project_card(p, d["projects"].get(p[0]))
    changed = 0
    for path, body in files.items():
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old != body:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(body)
            changed += 1
    print(f"{changed} image(s) updated, {len(files) - changed} unchanged.")


if __name__ == "__main__":
    main()
