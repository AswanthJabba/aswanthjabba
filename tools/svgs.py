import base64, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairocffi as cairo
from xml.sax.saxutils import escape as esc

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
FD = f"{OUT}/fonts"
C = "#00F0FF"; M = "#FF2BD6"; L = "#8CFF59"; W_ = "#EAF6FF"; G = "#7F8FA6"; BGC = "#060A16"; GB = "#00ADD8"; AMB = "#FFC759"


def b64(name):
    return base64.b64encode(open(f"{FD}/{name}.woff2", "rb").read()).decode()


FONT_FILES = {"Orb": "Orbitron-Black", "OrbB": "Orbitron-Bold", "Mono": "JetBrainsMono-Regular",
              "MonoB": "JetBrainsMono-Bold", "Raj": "Rajdhani-SemiBold"}


def fontcss(used):
    return "".join(f"@font-face{{font-family:'{k}';src:url(data:font/woff2;base64,{b64(FONT_FILES[k])}) format('woff2');}}"
                   for k in used)


_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10); _c = cairo.Context(_s)
CAIRO_FAM = {"Orb": ("Orbitron Black", False), "OrbB": ("Orbitron", True), "Mono": ("JetBrains Mono", False),
             "MonoB": ("JetBrains Mono", True), "Raj": ("Rajdhani SemiBold", False)}


def measure(fam, size, s, ls=0):
    f, b = CAIRO_FAM[fam]
    _c.select_font_face(f, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if b else cairo.FONT_WEIGHT_NORMAL)
    _c.set_font_size(size)
    return _c.text_extents(s)[4] + ls * len(s)


def svg(w, h, body, css, fonts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>{fontcss(fonts)}{css}</style>{body}</svg>')


def T(x, y, s, fam, size, fill, extra="", ls=0, anchor="start", op=1):
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" '
            f'letter-spacing="{ls}" text-anchor="{anchor}" opacity="{op}" {extra}>{esc(s)}</text>')


def card(w, h, rx=12):
    return (f'<defs><linearGradient id="sweep" x1="0" x2="1"><stop offset="0" stop-color="{C}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{C}" stop-opacity=".10"/><stop offset="1" stop-color="{C}" stop-opacity="0"/></linearGradient>'
            f'<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".28"/></pattern>'
            f'<clipPath id="cl"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath></defs>'
            f'<rect width="{w}" height="{h}" rx="{rx}" fill="{BGC}"/>'
            f'<g clip-path="url(#cl)"><rect class="sweep" x="-300" y="0" width="300" height="{h}" fill="url(#sweep)"/></g>')


def frame_lines(w, h, rx=12, L_=18):
    p = f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="{rx}" fill="none" stroke="{C}" stroke-opacity=".28" stroke-width="1.5"/>'
    for (x, y, dx, dy) in [(6, 6, 1, 1), (w - 6, 6, -1, 1), (6, h - 6, 1, -1), (w - 6, h - 6, -1, -1)]:
        p += f'<path d="M{x+dx*L_} {y} L{x} {y} L{x} {y+dy*L_}" fill="none" stroke="{C}" stroke-width="2"/>'
    return p


def overlay(w, h, rx=12):
    return f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#scan)" pointer-events="none"/>'


BASE_CSS = (f".sweep{{animation:sw 6s linear infinite}}@keyframes sw{{0%{{transform:translateX(0)}}100%{{transform:translateX(1500px)}}}}"
            f".blink{{animation:bl 1.1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}"
            f".glow{{filter:drop-shadow(0 0 6px rgba(0,240,255,.55))}}"
            f".mglow{{filter:drop-shadow(0 0 6px rgba(255,43,214,.6))}}")

os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- section headers
def header(idx, title, status, fname):
    w, h = 900, 64
    tx = 102
    tw = measure("Orb", 22, title, 4)
    lx0 = tx + tw + 22; lx1 = w - 150
    css = BASE_CSS + (
        ".gA{animation:gA 5s steps(1) infinite}.gB{animation:gB 5s steps(1) infinite}"
        "@keyframes gA{0%,86%,100%{transform:translate(0,0);opacity:0}87%{transform:translate(-4px,1px);opacity:.9}"
        "89%{transform:translate(3px,-1px);opacity:.9}91%{transform:translate(-2px,0);opacity:.8}93%{opacity:0}}"
        "@keyframes gB{0%,86%,100%{transform:translate(0,0);opacity:0}87%{transform:translate(4px,-1px);opacity:.9}"
        "89%{transform:translate(-3px,1px);opacity:.9}91%{transform:translate(2px,0);opacity:.8}93%{opacity:0}}"
        f".pk{{stroke-dasharray:60 {int(lx1-lx0)+120};animation:pk 2.6s linear infinite}}"
        f"@keyframes pk{{0%{{stroke-dashoffset:60}}100%{{stroke-dashoffset:-{int(lx1-lx0)}}}}}"
        ".dia{transform-box:fill-box;transform-origin:center;animation:rot 6s linear infinite}"
        "@keyframes rot{to{transform:rotate(360deg)}}"
        ".pulse{animation:pu 1.6s ease-in-out infinite}@keyframes pu{0%,100%{opacity:.35}50%{opacity:1}}")
    b = card(w, h)
    b += f'<g class="dia"><rect x="27" y="21" width="22" height="22" fill="none" stroke="{M}" stroke-width="2" transform="rotate(45 38 32)"/></g>'
    b += f'<rect x="34" y="28" width="8" height="8" fill="{C}" class="pulse" transform="rotate(45 38 32)"/>'
    b += T(60, 40, f"{idx:02d}", "Orb", 15, M, 'class="mglow"', 1)
    b += T(tx, 41, title, "Orb", 22, M, 'class="gA"', 4, op=0)
    b += T(tx, 41, title, "Orb", 22, C, 'class="gB"', 4, op=0)
    b += T(tx, 41, title, "Orb", 22, W_, 'class="glow"', 4)
    b += f'<line x1="{lx0}" y1="32" x2="{lx1}" y2="32" stroke="{C}" stroke-opacity=".25" stroke-width="1.5" stroke-dasharray="2 5"/>'
    b += f'<line x1="{lx0}" y1="32" x2="{lx1}" y2="32" stroke="{C}" stroke-width="2.5" stroke-linecap="round" class="pk glow"/>'
    b += f'<circle cx="{w-130}" cy="32" r="4" fill="{L}" class="pulse"/>'
    b += T(w - 118, 36, status, "MonoB", 11, L, "", 2)
    b += frame_lines(w, h) + overlay(w, h)
    open(f"{OUT}/{fname}", "w").write(svg(w, h, b, css, ["Orb", "MonoB"]))


HEADERS = [(1, "ABOUT.EXE", "LOADED", "h-about.svg"),
           (2, "MISSION_LOG", "TRACKED", "h-experience.svg"),
           (3, "TECH_ARSENAL", "ARMED", "h-stack.svg"),
           (4, "SIDE_QUESTS", "ARCHIVED", "h-projects.svg"),
           (5, "TELEMETRY", "SYNCED", "h-stats.svg"),
           (6, "UPLINK", "OPEN", "h-contact.svg")]
for hh in HEADERS:
    header(*hh)


# ---------------------------------------------------------------- HUD stat tiles
def hud():
    w, h = 900, 230
    tiles = [("4+", "YEARS SHIPPING", "@ HCLSOFTWARE", C),
             ("1.3", "SCAP TOOL", "CERTIFIED", M),
             ("GO", "PRIMARY STACK", "BACKEND / SAAS", GB),
             ("NITW", "M.TECH", "CS & INFO SECURITY", L)]
    css = BASE_CSS + (".r{transform-box:fill-box;transform-origin:center}"
                      ".r1{animation:rot 9s linear infinite}.r2{animation:rot 6s linear infinite reverse}"
                      ".r3{animation:rot 14s linear infinite}@keyframes rot{to{transform:rotate(360deg)}}"
                      ".boot{animation:boot 6s ease-out infinite}"
                      "@keyframes boot{0%{opacity:0}6%{opacity:1}92%{opacity:1}100%{opacity:1}}"
                      ".fl{animation:fl 6s steps(1) infinite}@keyframes fl{0%,40%,44%,100%{opacity:1}42%{opacity:.25}}")
    b = card(w, h)
    b += T(28, 34, "[ OPERATOR SPEC SHEET ]", "MonoB", 11, C, "", 3, op=.8)
    b += T(w - 28, 34, "ID: AJ-0x1F  //  STATUS: ACTIVE", "Mono", 11, C, "", 2, "end", .55)
    cw = (w - 40) / 4
    for i, (val, l1, l2, col) in enumerate(tiles):
        cx = 20 + cw * i + cw / 2; cy = 112
        delay = f'style="animation-delay:-{i*1.3:.1f}s"'
        b += f'<g class="r r1" {delay}><circle cx="{cx}" cy="{cy}" r="54" fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="70 14 6 14" opacity=".9"/></g>'
        b += f'<g class="r r2" {delay}><circle cx="{cx}" cy="{cy}" r="46" fill="none" stroke="{C}" stroke-width="1" stroke-dasharray="2 6" opacity=".7"/></g>'
        b += f'<g class="r r3" {delay}><circle cx="{cx}" cy="{cy}" r="61" fill="none" stroke="{col}" stroke-width="4" stroke-dasharray="20 363" opacity=".95"/></g>'
        b += f'<circle cx="{cx}" cy="{cy}" r="38" fill="{col}" opacity=".07"/>'
        fs = 30 if len(val) <= 3 else 22
        b += T(cx, cy + fs * 0.36, val, "Orb", fs, W_, f'class="glow fl" {delay}', 1, "middle")
        b += T(cx, 196, l1, "OrbB", 12, col, "", 2, "middle")
        b += T(cx, 214, l2, "Mono", 10.5, G, "", 1.5, "middle")
        if i:
            x = 20 + cw * i
            b += f'<line x1="{x}" y1="60" x2="{x}" y2="200" stroke="{C}" stroke-opacity=".15" stroke-dasharray="3 5"/>'
    b += frame_lines(w, h) + overlay(w, h)
    open(f"{OUT}/hud.svg", "w").write(svg(w, h, b, css, ["Orb", "OrbB", "Mono", "MonoB"]))


hud()


# ---------------------------------------------------------------- timeline
def timeline():
    items = [
        ("JAN 2024 — PRESENT", "SENIOR SOFTWARE ENGINEER", "HCLSOFTWARE · BIGFIX SCAP & BIGFIX UI SAAS", True,
         ["Primary developer of the new BigFix SCAP tool; took it through SCAP 1.3 certification.",
          "Go backend on the BFUI SaaS platform: GCS storage service, API v2 migration, Temporal."]),
        ("SEP 2022 — JAN 2024", "SOFTWARE ENGINEER", "HCLSOFTWARE · BIGFIX", False,
         ["Built RHEL inspectors for the BigFix SCAP 1.3 tool in Python (pyscap).",
          "Contributed to BigFix CISA KEV and BigFix Compliance."]),
        ("AUG 2021 — JUL 2022", "TEACHING ASSISTANT", "NIT WARANGAL", False,
         ["Instruction and evaluation for DBMS and Data Structures courses."]),
        ("MAY 2021 — JUL 2021", "DATA ANALYST INTERN", "HCLSOFTWARE", False,
         ["Dashboards with Elasticsearch, Kibana, Vega and Vega-Lite on SAFe."]),
    ]
    w = 900
    ys = []; y = 70
    for it in items:
        ys.append(y); y += 92 + 20 * len(it[4])
    h = y + 6
    sx = 64
    css = BASE_CSS + (
        f".pkt{{animation:dn 4s linear infinite}}@keyframes dn{{0%{{transform:translateY(0);opacity:0}}8%{{opacity:1}}92%{{opacity:1}}100%{{transform:translateY({h-110}px);opacity:0}}}}"
        ".ping{transform-box:fill-box;transform-origin:center;animation:ping 1.8s ease-out infinite}"
        "@keyframes ping{0%{transform:scale(.6);opacity:.9}100%{transform:scale(2.6);opacity:0}}"
        ".row{animation:in .9s ease-out both}@keyframes in{0%{opacity:0;transform:translateX(-10px)}100%{opacity:1;transform:none}}")
    b = card(w, h)
    b += T(28, 36, "[ MISSION LOG // CAREER.TIMELINE ]", "MonoB", 11, C, "", 3, op=.8)
    b += T(w - 28, 36, "4 ENTRIES", "Mono", 11, C, "", 2, "end", .55)
    b += f'<defs><linearGradient id="sp" gradientUnits="userSpaceOnUse" x1="0" y1="{ys[0]}" x2="0" y2="{h-30}"><stop offset="0" stop-color="{M}"/><stop offset="1" stop-color="{C}" stop-opacity=".2"/></linearGradient></defs>'
    b += f'<line x1="{sx}" y1="{ys[0]}" x2="{sx}" y2="{h-30}" stroke="url(#sp)" stroke-width="2"/>'
    b += f'<g class="pkt"><rect x="{sx-2}" y="{ys[0]}" width="4" height="34" rx="2" fill="{C}" class="glow"/></g>'
    for k, ((date, role, org, cur, desc), y0) in enumerate(zip(items, ys)):
        col = M if cur else C
        d = f'style="animation-delay:{0.2+k*0.35:.2f}s"'
        if cur:
            b += f'<circle cx="{sx}" cy="{y0+14}" r="9" fill="none" stroke="{M}" stroke-width="2" class="ping"/>'
        b += f'<circle cx="{sx}" cy="{y0+14}" r="{7 if cur else 5}" fill="{BGC}" stroke="{col}" stroke-width="2.5"/>'
        b += f'<circle cx="{sx}" cy="{y0+14}" r="{3 if cur else 2}" fill="{col}"/>'
        g = f'<g class="row" {d}>'
        g += T(sx + 30, y0 + 9, date, "MonoB", 11, col, "", 2)
        if cur:
            g += f'<rect x="{sx+30+measure("MonoB",11,date,2)+10}" y="{y0-3}" width="62" height="17" rx="3" fill="{M}" opacity=".18"/>'
            g += T(sx + 30 + measure("MonoB", 11, date, 2) + 41, y0 + 9, "ACTIVE", "MonoB", 10, M, 'class="blink"', 2, "middle")
        g += T(sx + 30, y0 + 36, role, "Orb", 19, W_, 'class="glow"', 2)
        g += T(sx + 30, y0 + 58, org, "Raj", 15, col, "", 1.5)
        for j, line in enumerate(desc):
            g += T(sx + 30, y0 + 82 + j * 20, "› " if False else "", "Mono", 12.5, G)
            g += f'<rect x="{sx+31}" y="{y0+75+j*20}" width="5" height="5" fill="{col}" opacity=".8" transform="rotate(45 {sx+33.5} {y0+77.5+j*20})"/>'
            g += T(sx + 46, y0 + 82 + j * 20, line, "Mono", 12.5, "#C9D6E6")
        b += g + "</g>"
    b += frame_lines(w, h) + overlay(w, h)
    open(f"{OUT}/timeline.svg", "w").write(svg(w, h, b, css, ["Orb", "Mono", "MonoB", "Raj"]))
    print("timeline h", h)


timeline()


# ---------------------------------------------------------------- project cards
def project(fname, code, title, sub, lines, tags, col):
    w, h = 440, 230
    per = 2 * (w + h)
    css = BASE_CSS + (f".tr{{stroke-dasharray:140 {per-140};animation:tr 5s linear infinite}}"
                      f"@keyframes tr{{to{{stroke-dashoffset:-{per}}}}}")
    b = card(w, h)
    b += f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="none" stroke="{col}" stroke-width="2.5" class="tr glow"/>'
    b += T(22, 34, code, "MonoB", 10.5, col, "", 3)
    b += T(w - 22, 34, "STATUS: COMPLETE", "Mono", 10, L, "", 2, "end", .8)
    for j, t in enumerate(title):
        b += T(22, 66 + j * 24, t, "Orb", 17, W_, 'class="glow"', 1.5)
    yb = 66 + len(title) * 24
    b += T(22, yb, sub, "Raj", 14, col, "", 1)
    for j, ln in enumerate(lines):
        b += T(22, yb + 26 + j * 18, ln, "Mono", 11.5, "#C9D6E6")
    x = 22
    for tg in tags:
        tw = measure("MonoB", 10, tg, 1) + 16
        b += f'<rect x="{x}" y="{h-40}" width="{tw}" height="20" rx="3" fill="none" stroke="{col}" stroke-opacity=".7"/>'
        b += T(x + 8, h - 26, tg, "MonoB", 10, col, "", 1)
        x += tw + 8
    b += overlay(w, h)
    open(f"{OUT}/{fname}", "w").write(svg(w, h, b, css, ["Orb", "Mono", "MonoB", "Raj"]))


project("proj-hpc.svg", "PRJ-01 // M.TECH THESIS", ["HPC CONTINGENCY", "ANALYSIS"], "Power grids · DST National Supercomputing Mission",
        ["Parallelised contingency analysis of", "large-scale power grids on CPU + GPU."],
        ["C", "OPENMPI", "CUDA", "HPC"], C)
project("proj-asl.svg", "PRJ-02 // DEEP LEARNING", ["ASL HAND GESTURE", "RECOGNITION"], "American Sign Language · computer vision",
        ["Deep learning model with image processing", "to recognise ASL hand gestures."],
        ["PYTHON", "DEEP LEARNING", "CV"], M)


# ---------------------------------------------------------------- footer
def footer():
    w, h = 900, 130
    css = BASE_CSS + ".bar{transform-box:fill-box;transform-origin:center;animation:eq 1.2s ease-in-out infinite}" \
                     "@keyframes eq{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}"
    b = card(w, h)
    import random
    r = random.Random(3)
    n = 64
    for i in range(n):
        x = 30 + i * (w - 60) / n
        hh = 14 + 40 * abs(__import__("math").sin(i * 0.37)) + r.uniform(0, 10)
        col = C if i % 3 else M
        b += (f'<rect class="bar" x="{x:.1f}" y="{40-hh/2:.1f}" width="6" height="{hh:.1f}" rx="2" fill="{col}" opacity=".55" '
              f'style="animation-delay:-{r.uniform(0,1.2):.2f}s;animation-duration:{r.uniform(0.9,1.7):.2f}s"/>')
    b += T(w / 2, 96, "END OF TRANSMISSION", "Orb", 20, W_, 'class="glow"', 6, "middle")
    msg = "thanks for dropping by  //  ping me anytime"
    b += T(w / 2 - 8, 118, msg, "Mono", 12, C, "", 1, "middle", .8)
    mw = measure("Mono", 12, msg, 1)
    b += f'<rect x="{w/2 - 8 + mw/2 + 4}" y="107" width="8" height="14" fill="{C}" class="blink"/>'
    b += frame_lines(w, h) + overlay(w, h)
    open(f"{OUT}/footer.svg", "w").write(svg(w, h, b, css, ["Orb", "Mono"]))


footer()
for f in sorted(os.listdir(OUT)):
    p = f"{OUT}/{f}"
    if os.path.isfile(p): print(f, os.path.getsize(p))
