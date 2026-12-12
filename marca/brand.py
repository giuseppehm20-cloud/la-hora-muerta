import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
GF = "/usr/share/fonts/truetype/google-fonts/ofl/"
ANTON = GF + "anton/Anton-Regular.ttf"; CRIM = GF + "crimsontext/CrimsonText-SemiBoldItalic.ttf"
RED = (200, 28, 28); OUT = "/home/claude/out/"

def glow(im, radius, strength=1.0):
    g = im.filter(ImageFilter.GaussianBlur(radius))
    a = np.asarray(im).astype(np.float32) + np.asarray(g).astype(np.float32) * strength
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def clock(d, cx, cy, r, w):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED, width=w)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        r1 = r * (0.80 if k % 3 == 0 else 0.87)
        d.line([(cx + math.sin(a) * r1, cy - math.cos(a) * r1), (cx + math.sin(a) * r * .94, cy - math.cos(a) * r * .94)],
               fill=RED, width=max(2, w // (1 if k % 3 == 0 else 2)))
    # 3:00 -> hour hand right, minute hand up
    d.line([(cx, cy), (cx + r * .52, cy)], fill=RED, width=int(w * 1.3))
    d.line([(cx, cy), (cx, cy - r * .74)], fill=RED, width=w)
    d.ellipse([cx - w * 1.2, cy - w * 1.2, cx + w * 1.2, cy + w * 1.2], fill=RED)

def bg(w, h, seed=1):
    y = np.linspace(0, 1, h)[:, None, None]
    c = np.array([8, 6, 10]) * (1 - y) + np.array([22, 8, 10]) * y
    a = np.repeat(c, w, 1)
    r = np.random.default_rng(seed); a += r.normal(0, 4, (h, w, 1))
    yy, xx = np.mgrid[0:h, 0:w]
    v = 1 - .6 * np.clip(((xx - w / 2) / (w * .7)) ** 2 + ((yy - h / 2) / (h * .7)) ** 2, 0, 1)
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))

def figure(d, cx, foot, h, col=(0, 0, 0), face=None):
    hw = h * .17; hr = h * .085; top = foot - h
    d.polygon([(cx - hw * .55, top + hr * 2.1), (cx + hw * .55, top + hr * 2.1), (cx + hw, foot), (cx - hw, foot)], fill=col)
    d.ellipse([cx - hr * .85, top, cx + hr * .85, top + 2 * hr], fill=face or col)

# ---------- profile picture 1080x1080 ----------
S = 1080
im = bg(S, S); d = ImageDraw.Draw(im)
clock(d, S / 2, S / 2, 360, 24)
im = glow(im, 28, 1.4); d = ImageDraw.Draw(im)
# faceless figure inside, lower half
figure(d, S / 2 - 120, S / 2 + 290, 230, col=(4, 3, 5), face=(170, 160, 150))
im.save(OUT + "La Hora Muerta - foto de perfil.png")

# ---------- YouTube banner 2560x1440 (safe area 1546x423 centered) ----------
W, H = 2560, 1440
b = bg(W, H, 2); d = ImageDraw.Draw(b)
r = np.random.default_rng(4)
# horizon hills
for (y0, amp, col, sm) in [(1080, 70, (18, 10, 14), 60), (1150, 45, (10, 6, 9), 40)]:
    n = np.convolve(r.normal(0, 1, W + 400), np.ones(sm) / sm, mode="same")[200:200 + W]
    n = n / np.abs(n).max() * amp + y0
    d.polygon([(x, n[x]) for x in range(0, W, 4)] + [(W, H), (0, H)], fill=col)
# figures in a row, faceless
for k, x in enumerate(range(560, 2001, 160)):
    if abs(x - W / 2) < 120: continue
    figure(d, x, 1200, 170 + (k % 3) * 18, col=(3, 2, 4), face=(150, 140, 130) if k % 2 == 0 else None)
clock(d, W / 2, 592, 52, 6)
b = glow(b, 22, 1.2); d = ImageDraw.Draw(b)
f1 = ImageFont.truetype(ANTON, 150); f2 = ImageFont.truetype(CRIM, 58)
t1 = "LA HORA MUERTA"; d.text(((W - f1.getlength(t1)) / 2, 652), t1, font=f1, fill=(236, 230, 220))
t2 = "Historias de terror, leyendas y relatos · Nueva historia cada semana"
d.text(((W - f2.getlength(t2)) / 2, 852), t2, font=f2, fill=(205, 60, 50))
b.save(OUT + "La Hora Muerta - banner YouTube.png")

# safe-area preview
p = b.copy(); dp = ImageDraw.Draw(p); dp.rectangle([(W - 1546) / 2, (H - 423) / 2, (W + 1546) / 2, (H + 423) / 2], outline=(0, 255, 0), width=4)
p.resize((1280, 720)).save("/home/claude/brand/banner_check.jpg")
im.resize((540, 540)).save("/home/claude/brand/pfp_check.jpg")
print("ok")
