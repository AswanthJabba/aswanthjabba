import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fx import *

W, H = 1200, 420
FPS, N = 20, 100          # 5 s seamless loop
HZ = 268                  # horizon y
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
FR = "/tmp/profile-frames/hero"
fresh(FR); os.makedirs(OUT, exist_ok=True)
rnd = random.Random(7)

# ---------- static background ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
bg = np.zeros((H, W, 3), np.float32)
bg[:] = np.array(BG[::-1]) * 255
d1 = np.exp(-(((xx - 600) / 520) ** 2 + ((yy - HZ) / 90) ** 2))
d2 = np.exp(-(((xx - 1010) / 260) ** 2 + ((yy - 150) / 200) ** 2))
bg += d1[..., None] * np.array([120, 20, 70]) * 0.55      # magenta horizon haze (BGR)
bg += d2[..., None] * np.array([110, 80, 0]) * 0.45       # cyan glow behind ring
vig = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 1.2)) ** 2)
bg = np.clip(bg * vig[..., None], 0, 255).astype(np.uint8)

stars = [(rnd.uniform(0, W), rnd.uniform(0, HZ - 10), rnd.uniform(0.4, 1.6), rnd.randint(1, 3), rnd.random()) for _ in range(140)]

NAME = "ASWANTH JABBA"
SUB = "SENIOR SOFTWARE ENGINEER  //  GOLANG BACKEND  //  HCLSOFTWARE"
TAGLINE = "> shipping secure, scalable backend systems"
GLYPHS = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#$%&*<>/\\"
TAGS = ["GO", "TEMPORAL", "DOCKER", "GCP", "SCAP 1.3", "PYTHON", "LINUX", "SECURITY"]

# glitch bursts (frame ranges) inside the loop
BURSTS = [(30, 34), (71, 74)]


def in_burst(f):
    return any(a <= f <= b for a, b in BURSTS)


def draw_grid(ctx, t):
    f = 260.0                      # focal
    cam = 1.0
    # horizontal lines (move toward viewer 2 cells per loop)
    for i in range(0, 60):
        z = 0.35 + (i + 1 - ((t * 2) % 1.0)) * 0.55
        y = HZ + f * cam / z
        if y > H + 2 or y < HZ: continue
        a = min(1.0, (y - HZ) / 90) * 0.85
        ctx.set_source_rgba(*MAGENTA, a); ctx.set_line_width(1.2 + (y - HZ) / 120)
        ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    # vertical lines converge at vanishing point
    for k in range(-26, 27):
        xb = W / 2 + k * 70
        ctx.set_line_width(1.2)
        g = cairo.LinearGradient(0, HZ, 0, H)
        g.add_color_stop_rgba(0, *MAGENTA, 0.0)
        g.add_color_stop_rgba(0.35, *MAGENTA, 0.35)
        g.add_color_stop_rgba(1, *CYAN, 0.75)
        ctx.set_source(g)
        ctx.move_to(W / 2 + k * 3.2, HZ); ctx.line_to(xb, H); ctx.stroke()
    # horizon
    ctx.set_source_rgba(*MAGENTA, 0.95); ctx.set_line_width(2)
    ctx.move_to(0, HZ); ctx.line_to(W, HZ); ctx.stroke()


def draw_ring(ctx, t, cx=1010, cy=152):
    ang = t * 2 * math.pi
    ctx.set_line_width(2)
    # outer ticks rotating 1 rev / loop
    for i in range(72):
        a = ang + i * 2 * math.pi / 72
        r1, r2 = 108, (118 if i % 6 == 0 else 113)
        ctx.set_source_rgba(*CYAN, 0.9 if i % 6 == 0 else 0.45)
        ctx.move_to(cx + r1 * math.cos(a), cy + r1 * math.sin(a))
        ctx.line_to(cx + r2 * math.cos(a), cy + r2 * math.sin(a)); ctx.stroke()
    # segmented arcs counter-rotating
    for j, (r, n, sp, col, lw) in enumerate([(96, 3, -1, MAGENTA, 4), (84, 5, 1, CYAN, 2), (70, 2, -2, GOBLUE, 6)]):
        ctx.set_source_rgba(*col, 0.9); ctx.set_line_width(lw)
        for s in range(n):
            a0 = sp * ang + s * 2 * math.pi / n
            ctx.arc(cx, cy, r, a0, a0 + 2 * math.pi / n * 0.62); ctx.stroke()
    # radar sweep
    a = ang
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, 62)
    g.add_color_stop_rgba(0, *CYAN, 0.0); g.add_color_stop_rgba(1, *CYAN, 0.28)
    ctx.set_source(g); ctx.move_to(cx, cy); ctx.arc(cx, cy, 62, a - 0.9, a); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*CYAN, 0.9); ctx.set_line_width(1.5)
    ctx.move_to(cx, cy); ctx.line_to(cx + 62 * math.cos(a), cy + 62 * math.sin(a)); ctx.stroke()
    # core text
    text(ctx, cx, cy + 12, "GO", WHITE, 1, "Orbitron", 34, True, "c")
    text(ctx, cx, cy - 24, "CORE", CYAN, 0.8, "JetBrains Mono", 10, False, "c", 3)
    pulse = 0.5 + 0.5 * math.sin(ang * 4)
    text(ctx, cx, cy + 32, "ONLINE", LIME, 0.55 + 0.45 * pulse, "JetBrains Mono", 10, True, "c", 3)
    load = 72 + 18 * math.sin(ang * 2)
    text(ctx, cx + 150, cy + 112, f"LOAD {load:04.1f}%", CYAN, 0.6, "JetBrains Mono", 10, False, "r", 2)


for fi in range(N):
    t = fi / N
    s, ctx = surface(W, H)
    # stars
    for (x, y, r, k, ph) in stars:
        a = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(2 * math.pi * (k * t + ph)))
        ctx.set_source_rgba(*WHITE, a * 0.8); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    draw_grid(ctx, t)
    draw_ring(ctx, t)

    # HUD frame
    corners(ctx, 22, 22, W - 44, H - 44, 26, CYAN, 0.9, 2)
    text(ctx, 60, 64, "[ SYS://PROFILE.LOAD ]", CYAN, 0.75, "JetBrains Mono", 13, True)
    dots = "." * (1 + int(t * 12) % 4)
    text(ctx, 262, 64, f"{dots:<4} ACCESS GRANTED", LIME, 0.85, "JetBrains Mono", 13, True)
    ctx.set_source_rgba(*BG, 0.85); ctx.rectangle(W - 290, 360, 240, 26); ctx.fill()
    ctx.set_source_rgba(*CYAN, 0.5); ctx.set_line_width(1); ctx.rectangle(W - 290, 360, 240, 26); ctx.stroke()
    text(ctx, W - 170, 378, "17.38N 78.48E // HYDERABAD.IN", CYAN, 0.9, "JetBrains Mono", 11, False, "c")

    # NAME (glitch-scramble during bursts)
    name = NAME
    if in_burst(fi):
        r2 = random.Random(fi)
        name = "".join(c if c == " " or r2.random() > 0.35 else r2.choice(GLYPHS) for c in NAME)
    for dx, col, a in ([(-3, MAGENTA, 0.8), (3, CYAN, 0.8)] if in_burst(fi) else [(-1.5, MAGENTA, 0.45), (1.5, CYAN, 0.45)]):
        text(ctx, 60 + dx, 168, name, col, a, "Orbitron", 62, True, spacing=4)
    text(ctx, 60, 168, name, WHITE, 1, "Orbitron", 62, True, spacing=4)

    # subtitle
    text(ctx, 62, 208, SUB, CYAN, 0.95, "Rajdhani SemiBold", 22, False, spacing=1.2)

    # tagline with blinking cursor
    tw = text(ctx, 62, 240, TAGLINE, WHITE, 0.8, "JetBrains Mono", 15)
    if (fi // 8) % 2 == 0:
        ctx.set_source_rgba(*CYAN, 0.95); ctx.rectangle(62 + tw + 6, 228, 9, 15); ctx.fill()

    # tag chips on floor band
    x = 60
    font(ctx, "JetBrains Mono", 12, True)
    hl = int(t * len(TAGS) * 2) % len(TAGS)
    for i, tg in enumerate(TAGS):
        w = ctx.text_extents(tg)[4] + 22
        on = i == hl
        ctx.set_source_rgba(*BG, 0.85); ctx.rectangle(x, 360, w, 26); ctx.fill()
        ctx.set_source_rgba(*(CYAN if not on else MAGENTA), 0.95 if on else 0.6); ctx.set_line_width(1.5)
        ctx.rectangle(x, 360, w, 26); ctx.stroke()
        text(ctx, x + 11, 378, tg, WHITE if on else CYAN, 1 if on else 0.85, "JetBrains Mono", 12, True)
        x += w + 10

    # scanline sweep (1 per loop)
    sy = (t * (H + 80)) - 40
    g = cairo.LinearGradient(0, sy - 30, 0, sy + 2)
    g.add_color_stop_rgba(0, *CYAN, 0); g.add_color_stop_rgba(1, *CYAN, 0.12)
    ctx.set_source(g); ctx.rectangle(0, sy - 30, W, 32); ctx.fill()

    img = to_np(s)
    img = glow(img, 0.85)
    frame = cv2.add(bg, img)

    # slice-shift glitch on name band during bursts
    if in_burst(fi):
        r3 = random.Random(fi * 13)
        for _ in range(6):
            y0 = r3.randint(100, 250); hh = r3.randint(3, 14); sh = r3.randint(-28, 28)
            frame[y0:y0 + hh] = np.roll(frame[y0:y0 + hh], sh, axis=1)
    # CRT scanlines
    frame[::3] = (frame[::3].astype(np.uint16) * 82 // 100).astype(np.uint8)
    cv2.imwrite(f"{FR}/{fi:04d}.png", frame)

write_gif(FR, f"{OUT}/hero.gif", FPS, colors=128)
