#!/usr/bin/env python3
"""Generate assets/telemetry.svg: a futuristic, animated GitHub stats card.

Runs in GitHub Actions (see .github/workflows/profile.yml). Standard library only.
Env: GH_TOKEN (the workflow's GITHUB_TOKEN), GH_USER (defaults to the repo owner).
Without a token it writes a placeholder card that says "awaiting first sync".
"""
import base64, datetime as dt, json, os, sys, urllib.request
from xml.sax.saxutils import escape as esc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "telemetry.svg")
FD = os.path.join(ROOT, "assets", "fonts")
USER = os.environ.get("GH_USER", "aswanthjabba")
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")

C, M, L, W, G, BG = "#00F0FF", "#FF2BD6", "#8CFF59", "#EAF6FF", "#7F8FA6", "#060A16"

QUERY = """query($login:String!){ user(login:$login){
  followers{totalCount}
  repositories(ownerAffiliations:OWNER, isFork:false, first:100, orderBy:{field:STARGAZERS,direction:DESC}){
    totalCount nodes{ stargazerCount languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } }
  contributionsCollection{ totalCommitContributions totalPullRequestContributions restrictedContributionsCount
    contributionCalendar{ totalContributions weeks{ contributionDays{ contributionCount date } } } }
}}"""


def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
                                 headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json",
                                          "User-Agent": "profile-telemetry"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]["user"]


def crunch(u):
    cc = u["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cc["contributionCalendar"]["weeks"]][-52:]
    # streaks (today may still be empty, so don't break the current streak on it)
    cur = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0: cur += 1
        elif i == 0: continue
        else: break
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        best = max(best, run)
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or C])[0] += e["size"]
    tot = sum(v[0] for v in langs.values()) or 1
    top = sorted(((k, v[0] / tot, v[1]) for k, v in langs.items()), key=lambda x: -x[1])[:5]
    return {
        "contrib": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "prs": cc["totalPullRequestContributions"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "followers": u["followers"]["totalCount"],
        "cur": cur, "best": best, "weeks": weeks, "langs": top,
    }


def font(name, key):
    p = os.path.join(FD, name + ".woff2")
    b = base64.b64encode(open(p, "rb").read()).decode()
    return f"@font-face{{font-family:'{key}';src:url(data:font/woff2;base64,{b}) format('woff2');}}"


def T(x, y, s, fam, size, fill, extra="", ls=0, anchor="start", op=1):
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" letter-spacing="{ls}" '
            f'text-anchor="{anchor}" opacity="{op}" {extra}>{esc(str(s))}</text>')


def render(s, synced):
    w, h = 900, 330
    css = (font("Orbitron-Black", "Orb") + font("Orbitron-Bold", "OrbB") + font("JetBrainsMono-Regular", "Mono")
           + font("JetBrainsMono-Bold", "MonoB")
           + ".sweep{animation:sw 6s linear infinite}@keyframes sw{to{transform:translateX(1500px)}}"
           ".glow{filter:drop-shadow(0 0 6px rgba(0,240,255,.55))}"
           ".blink{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
           ".bar{transform-box:fill-box;transform-origin:bottom;animation:up 7s cubic-bezier(.2,.8,.2,1) infinite both}"
           "@keyframes up{0%{transform:scaleY(0)}12%,90%{transform:scaleY(1)}100%{transform:scaleY(0)}}"
           ".lb{transform-box:fill-box;transform-origin:left;animation:lb 7s cubic-bezier(.2,.8,.2,1) infinite both}"
           "@keyframes lb{0%{transform:scaleX(0)}15%,90%{transform:scaleX(1)}100%{transform:scaleX(0)}}"
           ".pu{animation:pu 1.6s ease-in-out infinite}@keyframes pu{0%,100%{opacity:.35}50%{opacity:1}}")
    b = (f'<defs><linearGradient id="sweep" x1="0" x2="1"><stop offset="0" stop-color="{C}" stop-opacity="0"/>'
         f'<stop offset=".5" stop-color="{C}" stop-opacity=".10"/><stop offset="1" stop-color="{C}" stop-opacity="0"/></linearGradient>'
         f'<linearGradient id="bg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{M}"/><stop offset="1" stop-color="{C}"/></linearGradient>'
         f'<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".28"/></pattern>'
         f'<clipPath id="cl"><rect width="{w}" height="{h}" rx="12"/></clipPath></defs>'
         f'<rect width="{w}" height="{h}" rx="12" fill="{BG}"/>'
         f'<g clip-path="url(#cl)"><rect class="sweep" x="-300" width="300" height="{h}" fill="url(#sweep)"/></g>')
    b += T(28, 34, "[ GITHUB TELEMETRY // LIVE FEED ]", "MonoB", 11, C, "", 3, op=.8)
    stamp = f"LAST SYNC {dt.datetime.now(dt.timezone.utc):%Y-%m-%d} UTC" if synced else "AWAITING FIRST SYNC"
    b += f'<circle cx="{w-28-len(stamp)*8.6-12}" cy="30" r="4" fill="{L if synced else M}" class="pu"/>'
    b += T(w - 28, 34, stamp, "Mono", 11, L if synced else M, "", 2, "end", .8)

    def v(k): return f"{s[k]:,}" if synced else "--"
    tiles = [(v("contrib"), "CONTRIBUTIONS", "LAST 12 MONTHS", C), (v("commits"), "COMMITS", "LAST 12 MONTHS", M),
             (f'{v("cur")}' + ("d" if synced else ""), "CURRENT STREAK", f'BEST {v("best")}' + ("d" if synced else ""), L),
             (v("stars"), "STARS EARNED", f'{v("repos")} REPOS  ·  {v("followers")} FOLLOWERS', C)]
    tw = (w - 56) / 4
    for i, (val, l1, l2, col) in enumerate(tiles):
        x = 28 + i * tw
        b += f'<rect x="{x+4}" y="52" width="{tw-8}" height="92" rx="6" fill="{col}" fill-opacity=".05" stroke="{col}" stroke-opacity=".35"/>'
        b += f'<rect x="{x+4}" y="52" width="3" height="92" fill="{col}"/>'
        b += T(x + 20, 96, val, "Orb", 28, W, 'class="glow"', 1)
        b += T(x + 20, 117, l1, "OrbB", 10.5, col, "", 2)
        b += T(x + 20, 133, l2, "Mono", 9.5, G, "", 1)

    # weekly activity bars
    b += T(28, 176, "WEEKLY ACTIVITY // 52W", "MonoB", 10, C, "", 2, op=.75)
    weeks = s["weeks"] if synced else [0] * 52
    mx = max(weeks + [1])
    bx, base, bh = 32, 304, 112
    b += f'<line x1="{bx}" y1="{base+.5}" x2="{bx+52*10}" y2="{base+.5}" stroke="{C}" stroke-opacity=".3"/>'
    for i, n in enumerate(weeks):
        hh = max(2, bh * n / mx)
        b += (f'<rect class="bar" x="{bx+i*10}" y="{base-hh:.1f}" width="7" height="{hh:.1f}" rx="1.5" fill="url(#bg)" '
              f'opacity="{.35 + .65 * n / mx:.2f}" style="animation-delay:{i*0.025:.3f}s"/>')
    # languages
    lx = 590
    b += T(lx, 176, "LANGUAGE MATRIX", "MonoB", 10, C, "", 2, op=.75)
    langs = s["langs"] if synced else []
    if not langs:
        b += T(lx, 214, "no public code indexed yet", "Mono", 11, G)
    for i, (name, frac, col) in enumerate(langs):
        y = 200 + i * 22
        b += T(lx, y + 9, name.upper()[:12], "MonoB", 10, W, "", 1)
        b += f'<rect x="{lx+104}" y="{y}" width="150" height="10" rx="2" fill="{C}" fill-opacity=".08"/>'
        b += f'<rect class="lb" x="{lx+104}" y="{y}" width="{max(3, 150*frac):.1f}" height="10" rx="2" fill="{col}" style="animation-delay:{i*0.12:.2f}s"/>'
        b += T(lx + 282, y + 9, f"{frac*100:.0f}%", "Mono", 10, G, "", 0, "end")

    b += f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="12" fill="none" stroke="{C}" stroke-opacity=".28" stroke-width="1.5"/>'
    for (x, y, dx, dy) in [(6, 6, 1, 1), (w - 6, 6, -1, 1), (6, h - 6, 1, -1), (w - 6, h - 6, -1, -1)]:
        b += f'<path d="M{x+dx*18} {y} L{x} {y} L{x} {y+dy*18}" fill="none" stroke="{C}" stroke-width="2"/>'
    b += f'<rect width="{w}" height="{h}" rx="12" fill="url(#scan)"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{css}</style>{b}</svg>'


def main():
    synced, stats = False, {"weeks": [], "langs": []}
    if TOKEN and "--demo" not in sys.argv:
        try:
            stats = crunch(fetch()); synced = True
        except Exception as e:  # keep the old card rather than fail the workflow
            print("telemetry fetch failed:", e, file=sys.stderr)
            if os.path.exists(OUT):
                return
    if "--demo" in sys.argv:  # local preview only
        import random
        r = random.Random(1)
        stats = {"contrib": 1234, "commits": 987, "prs": 56, "repos": 18, "stars": 42, "followers": 77, "cur": 9, "best": 31,
                 "weeks": [r.randint(0, 40) for _ in range(52)],
                 "langs": [("Go", .46, "#00ADD8"), ("Python", .27, "#3572A5"), ("JavaScript", .14, "#f1e05a"),
                           ("C", .08, "#555555"), ("HTML", .05, "#e34c26")]}
        synced = True
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else OUT
    open(out, "w").write(render(stats, synced))
    print("wrote", out, "synced" if synced else "placeholder")


if __name__ == "__main__":
    main()
