"""Builds card.svg from your public GitHub data. Standard library only."""
import json, os, urllib.request
from html import escape

USER = os.environ.get("GH_USER", "ykhmou")
NAME = "Yassir"
ROLE = "Aspiring Software Engineer"
FOCUS = "Backend & systems"
LANG = "Python"

QUERY = """query($u:String!){user(login:$u){
 followers{totalCount}
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){
  totalCount nodes{name description stargazerCount primaryLanguage{name}}}
 contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{contributionCount weekday}}}}}}"""

def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    u = body["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    return {
        "repos": u["repositories"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
        "contributions": cal["totalContributions"],
        "followers": u["followers"]["totalCount"],
        "projects": sorted(({"name": n["name"], "desc": n["description"] or "",
                             "stars": n["stargazerCount"],
                             "lang": (n["primaryLanguage"] or {}).get("name", "")}
                            for n in u["repositories"]["nodes"]),
                           key=lambda p: -p["stars"]),
        "days": [[(d["weekday"], d["contributionCount"]) for d in w["contributionDays"]]
                 for w in cal["weeks"]],
        "weeks": [sum(d["contributionCount"] for d in w["contributionDays"])
                  for w in cal["weeks"]],
    }

def render(s):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 420" width="860" height="420">',
      '<style>text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:#e6edf3}'
      '.m{fill:#8b949e}.g{fill:#3fb950}.c{animation:b 1s steps(1) infinite}@keyframes b{50%{opacity:0}}</style>',
      '<rect x="1" y="1" width="858" height="418" rx="12" fill="#0d1117" stroke="#30363d"/>',
      '<circle cx="24" cy="22" r="6" fill="#ff5f56"/><circle cx="44" cy="22" r="6" fill="#ffbd2e"/>'
      '<circle cx="64" cy="22" r="6" fill="#27c93f"/>',
      '<path d="M1 44H859" stroke="#30363d"/>']
    def text(x, y, value, size=15, cls="", extra=""):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" {extra}>{escape(str(value))}</text>')
    text(430, 27, f"{USER}@github: ~", 13, "m", 'text-anchor="middle"')
    text(32, 82, "$ whoami", cls="g")
    text(32, 126, NAME, 38, extra='font-weight="bold"')
    out.append('<rect class="c" x="180" y="96" width="16" height="34" fill="#3fb950"/>')
    text(32, 154, f"{ROLE} | {FOCUS} | {LANG}", cls="m")
    text(32, 194, "$ git stats", cls="g")
    for i, (label, key) in enumerate([("repositories", "repos"), ("stars", "stars"),
                                      ("contributions", "contributions"), ("followers", "followers")]):
        x = 32 + i * 205
        text(x, 232, f"{s[key]:,}", 28)
        text(x, 254, label, 13, "m")
    text(32, 298, "$ git log --weekly", cls="g")
    weeks = s["weeks"][-53:]
    if weeks:
        top = max(weeks) or 1
        for i, n in enumerate(weeks):
            h = max(3, round(78 * n / top))
            color = "#3fb950" if n else "#21262d"
            out.append(f'<rect x="{32 + i*15}" y="{394-h}" width="11" height="{h}" rx="2" fill="{color}"/>')
    else:
        text(32, 350, "activity graph appears after the first workflow run", 14, "m")
    out.append("</svg>")
    return "\n".join(out)


import math, random

def frame(h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {h}" width="860" height="{h}">'
            '<style>text{font-family:ui-monospace,Menlo,Consolas,monospace;fill:#e6edf3}.m{fill:#8b949e}</style>'
            f'<rect x="1" y="1" width="858" height="{h-2}" rx="12" fill="#0d1117" stroke="#30363d"/>'
            + "".join(body) + "</svg>")

def t(x, y, v, size=13, cls="", anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" text-anchor="{anchor}">{escape(str(v))}</text>'

def galaxy(projects):
    r = random.Random(7)
    b = [t(28, 36, "REPO GALAXY"), t(28, 56, "each planet is a repository", 12, "m")]
    for _ in range(140):
        b.append(f'<circle cx="{r.randint(10,850)}" cy="{r.randint(70,350)}" r="{r.choice([.6,1,1.4])}" fill="#8b949e" opacity=".5"/>')
    b.append('<circle cx="430" cy="200" r="34" fill="#a371f7" opacity=".25"/><circle cx="430" cy="200" r="12" fill="#f0f6fc"/>')
    for i, p in enumerate(projects[:6]):
        rx, ry, dur = 100 + i*48, 42 + i*20, 24 + i*9
        path = f"M{430-rx},200a{rx},{ry} 0 1,0 {2*rx},0a{rx},{ry} 0 1,0 {-2*rx},0"
        b.append(f'<path d="{path}" fill="none" stroke="#30363d"/>')
        b.append(f'<g><animateMotion dur="{dur}s" begin="-{dur*(i*0.37%1):.1f}s" repeatCount="indefinite" path="{path}"/>'
                 f'<circle r="{7+min(p["stars"],10)}" fill="{["#58a6ff","#3fb950","#f78166","#d2a8ff"][i%4]}"/>'
                 + t(0, -14, p["name"], 12, "", "middle") + "</g>")
    return frame(360, b)

def cards(projects):
    shown = projects[:6]
    b = [t(28, 36, "PROJECTS")]
    for i, p in enumerate(shown):
        x, y = 28 + (i % 2)*410, 56 + (i//2)*112
        desc = p["desc"] if len(p["desc"]) <= 44 else p["desc"][:43] + "..."
        b.append(f'<rect x="{x}" y="{y}" width="394" height="98" rx="8" fill="#161b22" stroke="#30363d"/>')
        b.append(t(x+16, y+30, p["name"], 17) + t(x+16, y+54, desc, 12, "m"))
        b.append(t(x+16, y+80, f'{p["lang"] or "Markdown"}  |  stars: {p["stars"]}', 12, "m"))
    return frame(68 + max(1, (len(shown)+1)//2)*112, b)

def game(days):
    loop, b, targets = 12, [], []
    cells = []
    for col, week in enumerate(days[-53:]):
        for row, n in week:
            cells.append((28 + col*15.2, 24 + row*15.2, n))
    top = max((c[2] for c in cells), default=0) or 1
    active = [c for c in cells if c[2]]
    targets = sorted(random.Random(3).sample(active, min(16, len(active))))
    hits = {c: (k+1)/(len(targets)+1) for k, c in enumerate(targets)}
    for c in cells:
        x, y, n = c
        color = "#161b22" if not n else ["#0e4429","#006d32","#26a641","#39d353"][min(3, int(4*n/top))]
        anim = ""
        if c in hits:
            h = hits[c]
            anim = (f'<animate attributeName="opacity" dur="{loop}s" repeatCount="indefinite" '
                    f'values="1;1;0;0" keyTimes="0;{h:.3f};{h+.005:.3f};1"/>')
        b.append(f'<rect x="{x:.1f}" y="{y}" width="12" height="12" rx="2" fill="{color}">{anim}</rect>')
    if targets:
        xs = [c[0]+6 for c in targets]
        times = [0] + [hits[c] - .03 for c in targets] + [1]
        pos = [xs[0]] + xs + [xs[0]]
        b.append('<g><animateTransform attributeName="transform" type="translate" '
                 f'dur="{loop}s" repeatCount="indefinite" values="{";".join(f"{x:.1f} 0" for x in pos)}" '
                 f'keyTimes="{";".join(f"{v:.3f}" for v in times)}"/>'
                 '<path d="M0 160L10 188L0 182L-10 188Z" fill="#58a6ff"/></g>')
        for c in targets:
            h, x, y = hits[c], c[0]+6, c[1]+6
            k = f"0;{h-.03:.3f};{h:.3f};{h+.001:.3f};1"
            b.append(f'<circle cx="{x:.1f}" cy="165" r="3" fill="#f0f6fc" opacity="0">'
                     f'<animate attributeName="cy" dur="{loop}s" repeatCount="indefinite" values="165;165;{y};165;165" keyTimes="{k}"/>'
                     f'<animate attributeName="opacity" dur="{loop}s" repeatCount="indefinite" calcMode="discrete" values="0;1;0;0" keyTimes="0;{h-.03:.3f};{h:.3f};1"/></circle>')
    return frame(205, b)

if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN")
    stats = fetch(token) if token else {
        "repos": 3, "stars": 0, "contributions": 1006, "followers": 0, "weeks": [],
        # preview only: made-up activity, replaced by real data on the first run
        "days": [[(d, random.Random(w*7+d).choice([0,0,1,3,6,9])) for d in range(7)] for w in range(53)],
        "projects": [{"name": n, "desc": "", "stars": 0, "lang": l} for n, l in
                     [("py-game-engine","Python"),("flight-sumilator","Python"),("ykhmou","")]]}
    with open("card.svg", "w", encoding="utf-8") as f:
        f.write(render(stats))
    for name, svg in [("game.svg", game(stats["days"])), ("galaxy.svg", galaxy(stats["projects"])),
                      ("projects.svg", cards(stats["projects"]))]:
        with open(name, "w", encoding="utf-8") as f:
            f.write(svg)
