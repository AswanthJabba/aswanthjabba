import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fx import *

W, H = 1000, 700
FPS = 20
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
FR = "/tmp/profile-frames/term"
fresh(FR)

CODE = '''package main

// whoami.go
type Engineer struct {
    Name, Role, Base string
    Stack, Focus     []string
}

func main() {
    me := Engineer{
        Name:  "Aswanth Jabba",
        Role:  "Senior Software Engineer @ HCLSoftware",
        Base:  "Hyderabad, India",
        Stack: []string{"Go", "Temporal", "Docker", "GCS", "Python"},
        Focus: []string{"SaaS backends", "SCAP compliance", "security"},
    }
    me.Ship()
}'''

def _row(tag, label, status, col):
    return (f"[ {tag} ]  " + (label + " ").ljust(40, ".") + " " + status, col)

OUTPUT = [
    ("$ go run whoami.go", WHITE),
    _row("OK", "SCAP 1.3 certification", "PASSED", LIME),
    _row("OK", "BigFix SaaS storage service (GCS)", "LIVE", LIME),
    _row("OK", "REST API v2 migration", "DONE", LIME),
    _row("OK", "Temporal workflows", "RUNNING", LIME),
    _row(">>", "next.challenge", "LOADING", CYAN),
]

KW = {"package", "type", "struct", "func", "string"}
GRAY = (0.45, 0.52, 0.62)
TYPE = CYAN
STR = (0.62, 1.0, 0.45)
KWC = MAGENTA
IDENT = WHITE
FIELD = (1.0, 0.78, 0.35)


def tokens(line):
    if line.strip().startswith("//"):
        return [(line, GRAY)]
    out = []
    for m in re.finditer(r'"[^"]*"|[A-Za-z_][A-Za-z0-9_]*|\s+|.', line):
        tk = m.group(0)
        if tk.startswith('"'): c = STR
        elif tk in KW: c = KWC
        elif tk[0].isupper(): c = TYPE
        elif re.match(r'[A-Za-z_]', tk): c = IDENT
        else: c = GRAY
        out.append((tk, c))
    # field names before ':' in struct literal
    for i in range(len(out) - 1):
        if out[i][1] == TYPE and out[i + 1][0] == ":":
            out[i] = (out[i][0], FIELD)
    return out


lines = CODE.split("\n")
# typing schedule: total chars typed by frame
seq = []   # list of (line_idx, chars_visible)
typed = 0
plan = []
for li, ln in enumerate(lines):
    lead = len(ln) - len(ln.lstrip())
    plan.append((li, lead))
    k = lead
    while k < len(ln):
        k = min(len(ln), k + 3)
        plan.append((li, k))
    plan.append((li, len(ln)))           # tiny pause at line end
TYPE_FRAMES = len(plan)
RUN_START = TYPE_FRAMES + 10
OUT_GAP = 7
HOLD = 70
N = RUN_START + OUT_GAP * len(OUTPUT) + HOLD
print("frames", N, "seconds", N / FPS)

LH = 22
X0, Y0 = 64, 112
FS = 15

# static chrome
base, bctx = surface(W, H)
bctx.set_source_rgb(*BG); bctx.paint()
# window
bctx.set_source_rgba(0.03, 0.05, 0.10, 1); bctx.rectangle(20, 20, W - 40, H - 40); bctx.fill()
bctx.set_source_rgba(*CYAN, 0.55); bctx.set_line_width(1.5); bctx.rectangle(20, 20, W - 40, H - 40); bctx.stroke()
bctx.set_source_rgba(*CYAN, 0.08); bctx.rectangle(20, 20, W - 40, 44); bctx.fill()
bctx.set_source_rgba(*CYAN, 0.35); bctx.move_to(20, 64); bctx.line_to(W - 20, 64); bctx.stroke()
for i, c in enumerate([MAGENTA, (1, 0.75, 0.2), LIME]):
    bctx.set_source_rgba(*c, 0.9); bctx.arc(46 + i * 22, 42, 6, 0, 6.3); bctx.fill()
text(bctx, W / 2, 47, "aswanth@gopher-01: ~/profile — zsh", CYAN, 0.75, "JetBrains Mono", 13, False, "c")
text(bctx, W - 44, 47, "UTF-8 · GO", MAGENTA, 0.8, "JetBrains Mono", 12, True, "r", 1)
corners(bctx, 10, 10, W - 20, H - 20, 22, CYAN, 0.95, 2)
# line-number gutter
bctx.set_source_rgba(*CYAN, 0.12); bctx.move_to(50, 70); bctx.line_to(50, H - 26); bctx.stroke()
base_np = to_np(base)

for fi in range(N):
    s, ctx = surface(W, H)
    if fi < TYPE_FRAMES:
        cur_li, cur_k = plan[fi]
    else:
        cur_li, cur_k = len(lines) - 1, len(lines[-1])
    y = Y0 - 20
    # line numbers + code
    for li in range(cur_li + 1):
        ln = lines[li]
        vis = ln if li < cur_li else ln[:cur_k]
        yy = Y0 + li * LH - 18
        text(ctx, 44, yy, f"{li + 1:>2}", GRAY, 0.6, "JetBrains Mono", 12, False, "r")
        x = X0
        font(ctx, "JetBrains Mono", FS)
        adv = ctx.text_extents("M")[4]
        pos = 0
        for tk, c in tokens(ln):
            if pos >= len(vis): break
            part = tk[: len(vis) - pos]
            text(ctx, x, yy, part, c, 1, "JetBrains Mono", FS)
            x += adv * len(part); pos += len(tk)
        if li == cur_li and fi < RUN_START and (fi // 6) % 2 == 0 or (li == cur_li and fi < TYPE_FRAMES):
            ctx.set_source_rgba(*CYAN, 0.9); ctx.rectangle(X0 + adv * len(vis) + 2, yy - 15, 9, 19); ctx.fill()
    # output pane
    oy = Y0 + len(lines) * LH + 4
    if fi >= RUN_START - 4:
        ctx.set_source_rgba(*CYAN, 0.3); ctx.move_to(40, oy - 12); ctx.line_to(W - 40, oy - 12); ctx.stroke()
    n_out = 0 if fi < RUN_START else min(len(OUTPUT), 1 + (fi - RUN_START) // OUT_GAP)
    for i in range(n_out):
        msg, col = OUTPUT[i]
        yy = oy + 12 + i * 22
        if i == 0:
            text(ctx, X0, yy, msg, col, 0.95, "JetBrains Mono", 15, True)
        else:
            text(ctx, X0, yy, msg, col, 0.95, "JetBrains Mono", 14, False)
    if n_out == len(OUTPUT) and (fi // 8) % 2 == 0:
        yy = oy + 12 + n_out * 22
        text(ctx, X0, yy, "$", WHITE, 0.9, "JetBrains Mono", 15, True)
        ctx.set_source_rgba(*CYAN, 0.9); ctx.rectangle(X0 + 18, yy - 14, 9, 18); ctx.fill()

    img = glow(to_np(s), 0.55, 4, 6)
    frame = cv2.add(base_np, img)
    frame[::3] = (frame[::3].astype(np.uint16) * 88 // 100).astype(np.uint8)
    cv2.imwrite(f"{FR}/{fi:04d}.png", frame)

write_gif(FR, f"{OUT}/terminal.gif", FPS, colors=64)
