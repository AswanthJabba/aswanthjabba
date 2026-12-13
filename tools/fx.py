import cairocffi as cairo
import numpy as np
import cv2, math, subprocess, os, shutil

CYAN = (0.0, 0.94, 1.0)
GOBLUE = (0.0, 0.68, 0.85)
MAGENTA = (1.0, 0.17, 0.84)
LIME = (0.55, 1.0, 0.35)
WHITE = (0.92, 0.97, 1.0)
BG = (0.016, 0.024, 0.06)


def surface(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


def to_np(s):
    """cairo ARGB32 -> BGR uint8 numpy"""
    s.flush()
    w, h = s.get_width(), s.get_height()
    a = np.ndarray((h, s.get_stride() // 4, 4), np.uint8, buffer=s.get_data())[:, :w]
    return a[:, :, :3].copy()


def glow(img, strength=0.9, scale=4, k=9):
    h, w = img.shape[:2]
    small = cv2.resize(img, (w // scale, h // scale), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), k / 2)
    big = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(img, 1.0, big, strength, 0)


def font(ctx, fam, size, bold=False):
    ctx.select_font_face(fam, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def text(ctx, x, y, s, rgb, a=1.0, fam="JetBrains Mono", size=14, bold=False, anchor="l", spacing=0):
    font(ctx, fam, size, bold)
    if spacing:
        widths = [ctx.text_extents(c)[4] + spacing for c in s]
        tw = sum(widths) - spacing
    else:
        tw = ctx.text_extents(s)[4]
    if anchor == "c":
        x -= tw / 2
    elif anchor == "r":
        x -= tw
    ctx.set_source_rgba(*rgb, a)
    if spacing:
        cx = x
        for c, wd in zip(s, widths):
            ctx.move_to(cx, y); ctx.show_text(c); cx += wd
    else:
        ctx.move_to(x, y); ctx.show_text(s)
    return tw


def corners(ctx, x, y, w, h, L, rgb, a=1.0, lw=2):
    ctx.set_source_rgba(*rgb, a); ctx.set_line_width(lw)
    for (px, py, dx, dy) in [(x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)]:
        ctx.move_to(px + dx * L, py); ctx.line_to(px, py); ctx.line_to(px, py + dy * L)
    ctx.stroke()


def write_gif(frames_dir, out, fps, colors=96, scale=None):
    vf = f"fps={fps}"
    if scale:
        vf += f",scale={scale}:-1:flags=lanczos"
    pal = out + ".pal.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{frames_dir}/%04d.png",
                    "-vf", f"{vf},palettegen=max_colors={colors}:stats_mode=full", pal], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{frames_dir}/%04d.png", "-i", pal,
                    "-lavfi", f"{vf}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                    "-loop", "0", out], check=True)
    os.remove(pal)
    print(out, round(os.path.getsize(out) / 1e6, 2), "MB")


def fresh(d):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
