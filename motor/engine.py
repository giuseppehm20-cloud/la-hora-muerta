import numpy as np, subprocess, os, sys, math, json
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

W, H, FPS = 1080, 1920, 30
WD = os.path.abspath(sys.argv[1]); OUT = WD + "/scenes"; os.makedirs(OUT, exist_ok=True)
META = json.load(open(WD + "/meta.json"))
GF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + "/"
F_STORY_I = GF + "CrimsonText-SemiBoldItalic.ttf"
F_BIG = GF + "Anton-Regular.ttf"
F_CAP = GF + "ArchivoBlack-Regular.ttf"
rng = np.random.default_rng(7)
HZ = 1240
yy, xx = np.mgrid[0:H, 0:W]

LINES = json.load(open(WD + "/lines.json")); VM = json.load(open(WD + "/vmeta.json"))
PRE = 0.15
PADS = META["pads"]
DURS = [round((PRE + VM[i]["pdur"] + PADS[i]) * FPS) / FPS for i in range(len(LINES))]
STARTS = list(np.cumsum([0] + DURS[:-1]))

# ---------------- utils ----------------
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def toimg(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def toarr(im): return np.asarray(im).astype(np.float32)

def ridge(y0, amp, smooth, seed, n=W + 600):
    r = np.random.default_rng(seed); s = gaussian_filter(r.normal(0, 1, n), smooth)
    return y0 + s / (np.abs(s).max() + 1e-6) * amp

def sky(top, bot, hz=HZ, h=H, w=W):
    y = np.linspace(0, 1, h)[:, None]; t = np.clip(y / (hz / h), 0, 1) ** 1.5
    c = np.array(top)[None, None] * (1 - t[..., None]) + np.array(bot)[None, None] * t[..., None]
    return np.repeat(c, w, axis=1).astype(np.float32)

STARS = [(rng.integers(0, W + 400), rng.integers(0, HZ - 120), rng.random() ** 3 * 220 + 30, rng.random() * 6.28) for _ in range(520)]
def draw_stars(img, t, dx=0, k=1.0):
    for x, y, b, ph in STARS:
        x = int(x - dx) % (W + 400)
        if x >= W: continue
        v = b * (0.75 + 0.25 * math.sin(t * 2.5 + ph)) * k
        img[y, x] += v
        if b > 160 and 0 < x < W - 1:
            img[y, x - 1] += v * .35; img[y, x + 1] += v * .35; img[y - 1, x] += v * .35; img[y + 1, x] += v * .35

def ridges_img(layers, w=W + 600):
    im = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (y0, amp, sm, seed, col) in layers:
        ys = ridge(y0, amp, sm, seed, w)
        d.polygon([(x, ys[x]) for x in range(0, w, 3)] + [(w, ys[-1]), (w, H), (0, H)], fill=col + (255,))
    return toarr(im)

def over(img, layer, dx=0, dy=0):
    """alpha composite RGBA float layer (any width) onto img with horizontal offset"""
    lw = layer.shape[1]; x0 = int(dx)
    sub = layer[:, x0:x0 + W] if 0 <= x0 <= lw - W else np.roll(layer, -x0, axis=1)[:, :W]
    if dy:
        sub = np.roll(sub, int(dy), axis=0)
    a = sub[..., 3:4] / 255
    img[:] = img * (1 - a) + sub[..., :3] * a

# vignette, fog, grain
vig = (1 - 0.72 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2, 0, 1))[..., None].astype(np.float32)
def make_fog(seed, sy, sx):
    r = np.random.default_rng(seed)
    f = gaussian_filter(r.random((H // 4, W // 2)), (sy, sx), mode="wrap"); f = (f - f.min()) / (f.max() - f.min())
    return toarr(Image.fromarray((f * 255).astype(np.uint8)).resize((W * 2, H), Image.BILINEAR)) / 255
FOG1, FOG2 = make_fog(1, 16, 26), make_fog(2, 8, 14)
fogmask = (np.clip((yy - 850) / 650, 0, 1) * np.clip((1920 - yy) / 250, 0, 1))[..., None].astype(np.float32)
def add_fog(img, t, amt=.3, col=(150, 160, 185), speed=28, mask=fogmask):
    o1 = int(t * speed) % W; o2 = int(t * speed * 2.2 + 300) % W
    f = FOG1[:, o1:o1 + W] * .65 + FOG2[:, o2:o2 + W] * .35
    img += (f[..., None] * mask * amt) * np.array(col, np.float32)
BAND = (np.exp(-((yy - 1300) / 220.0) ** 2))[..., None].astype(np.float32)
GRAINS = [rng.normal(0, 8, (H, W, 1)).astype(np.float32) for _ in range(6)]

_glow = {}
def glow_sprite(r):
    if r not in _glow:
        y, x = np.mgrid[-r:r, -r:r]; _glow[r] = (np.clip(1 - np.sqrt(x * x + y * y) / r, 0, 1) ** 2.2).astype(np.float32)
    return _glow[r]
def add_glow(img, cx, cy, inten, r=200, col=(255, 120, 40)):
    s = glow_sprite(int(r)); r = s.shape[0] // 2
    x0, y0 = int(cx - r), int(cy - r); x1, y1 = x0 + 2 * r, y0 + 2 * r
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if cx1 <= cx0 or cy1 <= cy0: return
    img[cy0:cy1, cx0:cx1] += s[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0][..., None] * inten * np.array(col, np.float32)

def flick(t, s): return .78 + .14 * math.sin(t * 13 + s) + .08 * math.sin(t * 31.7 + s * 2.3)

def flame(d, x, y, size, t, seed=0):
    for layer, (col, sc) in enumerate([((200, 60, 15), 1.0), ((255, 140, 30), .7), ((255, 220, 120), .4)]):
        pts = []
        n = 9
        for k in range(n + 1):
            a = math.pi * k / n
            wob = 1 + .25 * math.sin(t * 9 + k * 1.7 + seed + layer)
            r = size * sc * (0.35 + 0.65 * math.sin(a) ** 3) * wob
            px = x + math.cos(a) * size * sc * .45
            py = y - math.sin(a) ** 0.6 * r * 1.8 if 0 < k < n else y
            pts.append((px, py))
        tip = (x + size * sc * .15 * math.sin(t * 7 + seed), y - size * sc * (1.9 + .3 * math.sin(t * 11 + seed + layer)))
        pts.insert(n // 2 + 1, tip)
        d.polygon(pts, fill=col)

def embers(img, t, cx, cy, spread, n=40, rise=260, life=2.2, seed=0, col=(255, 150, 50), k=1.0):
    r = np.random.default_rng(seed)
    offs = r.random(n) * life; xs = r.normal(0, spread, n); sp = .6 + r.random(n) * .8; ph = r.random(n) * 6.28
    for i in range(n):
        age = (t + offs[i]) % life; f = age / life
        x = cx + xs[i] + math.sin(t * 2 + ph[i]) * 25 * f; y = cy - rise * sp[i] * age
        add_glow(img, x, y, (1 - f) * .9 * k, r=7, col=col)

def ground_shadow(d, x, y, w):
    d.ellipse([x - w, y - w * .12, x + w, y + w * .12], fill=(0, 0, 0))

# ---------------- characters ----------------
def dancer(d, cx, foot, h, col=(2, 2, 4), face=None, sway=0.0, arms=True):
    hw = h * .17; hr = h * .085; top = foot - h; sx = sway * h * .05
    d.polygon([(cx - hw * .55 + sx, top + hr * 2.1), (cx + hw * .55 + sx, top + hr * 2.1), (cx + hw, foot), (cx - hw, foot)], fill=col)
    ay = top + hr * 2.6; lw = max(2, int(h * .035))
    if arms:
        d.line([(cx - hw * .5 + sx, ay), (cx - hw * 1.55, ay - h * (.13 + .07 * sway))], fill=col, width=lw)
        d.line([(cx + hw * .5 + sx, ay), (cx + hw * 1.55, ay - h * (.13 - .07 * sway))], fill=col, width=lw)
    hx, hy = cx + sx, top + hr
    d.ellipse([hx - hr * .85, hy - hr, hx + hr * .85, hy + hr], fill=face if face else col)

def campesino(d, cx, foot, h, col=(3, 3, 6), step=0.0, lantern=None, walk=True):
    """man with hat and poncho, side view walking right"""
    hr = h * .075; top = foot - h
    lw = max(3, int(h * .05))
    # legs
    a = math.sin(step) * .35 if walk else 0
    hip = (cx, foot - h * .42)
    for s in (1, -1):
        d.line([hip, (cx + math.sin(a * s) * h * .42, foot)], fill=col, width=lw)
    # poncho (trapezoid)
    d.polygon([(cx - h * .05, top + hr * 2.2), (cx + h * .07, top + hr * 2.2), (cx + h * .2, foot - h * .38), (cx - h * .17, foot - h * .38)], fill=col)
    # head + hat
    hx, hy = cx + h * .01, top + hr * 1.6
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col)
    d.ellipse([hx - hr * 2.1, hy - hr * .95, hx + hr * 2.1, hy - hr * .45], fill=col)
    d.polygon([(hx - hr * .9, hy - hr * .7), (hx + hr * .9, hy - hr * .7), (hx + hr * .7, hy - hr * 2.0), (hx - hr * .7, hy - hr * 2.0)], fill=col)
    if lantern is not None:
        sw = math.sin(lantern) * .25
        hand = (cx + h * .19, foot - h * .48)
        lx, ly = hand[0] + math.sin(sw) * h * .12, hand[1] + math.cos(sw) * h * .12
        d.line([hand, (lx, ly)], fill=col, width=2)
        return (lx, ly + h * .03)

def mule(d, cx, foot, h, col=(3, 3, 6), step=0.0):
    bw = h * 1.1; by = foot - h * .55
    d.ellipse([cx - bw / 2, by - h * .22, cx + bw / 2, by + h * .2], fill=col)
    for k, ox in enumerate((-.38, -.25, .25, .38)):
        a = math.sin(step + k * 1.6) * .25
        d.line([(cx + ox * bw, by + h * .1), (cx + ox * bw + math.sin(a) * h * .3, foot)], fill=col, width=max(3, int(h * .07)))
    # neck/head
    nx = cx + bw * .45
    d.polygon([(nx - h * .1, by - h * .1), (nx + h * .05, by - h * .15), (nx + h * .32, by - h * .55), (nx + h * .2, by - h * .62)], fill=col)
    d.ellipse([nx + h * .15, by - h * .7, nx + h * .48, by - h * .5], fill=col)
    d.polygon([(nx + h * .2, by - h * .66), (nx + h * .24, by - h * .9), (nx + h * .3, by - h * .66)], fill=col)
    # packs
    d.rectangle([cx - bw * .3, by - h * .38, cx + bw * .2, by - h * .12], fill=col)
    d.line([(cx - bw / 2, by - h * .05), (cx - bw / 2 - h * .15, by + h * .25)], fill=col, width=3)

def abuelo(d, cx, base, h, col=(3, 3, 6), talk=0.0):
    hr = h * .085
    # seated poncho mound
    d.polygon([(cx - h * .32, base), (cx + h * .3, base), (cx + h * .12, base - h * .62), (cx - h * .12, base - h * .62)], fill=col)
    hx, hy = cx + h * .02, base - h * .7 + talk * 3
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col)
    d.ellipse([hx - hr * 2.2, hy - hr * .95, hx + hr * 2.2, hy - hr * .5], fill=col)
    d.polygon([(hx - hr * .9, hy - hr * .7), (hx + hr * .9, hy - hr * .7), (hx + hr * .7, hy - hr * 2.1), (hx - hr * .7, hy - hr * 2.1)], fill=col)
    # staff
    d.line([(cx + h * .25, base), (cx + h * .38, base - h * .95)], fill=col, width=max(3, int(h * .025)))

def eyes(img, cx, cy, size, open_, col=(255, 60, 40), k=1.0):
    if open_ <= 0.02: return
    for s in (-1, 1):
        ex = cx + s * size * 1.2
        add_glow(img, ex, cy, .9 * k, r=int(size * 3), col=col)
        sp = glow_sprite(int(size))
        hh = max(1, int(size * open_))
        x0, y0 = int(ex - size), int(cy - hh)
        e = toimg(sp * 255).resize((2 * int(size), 2 * hh)); e = toarr(e)[..., None] / 255
        img[y0:y0 + 2 * hh, x0:x0 + 2 * int(size)] += e * 255 * k * np.array([1, .55, .4])

# ---------------- text ----------------
_tc = {}
def big_text(s, size, font=F_BIG, color=(220, 30, 30), glow=(90, 0, 0), maxw=900):
    key = (s, size, font, color, glow)
    if key in _tc: return _tc[key]
    f = ImageFont.truetype(font, size); words, lines, cur = s.split(), [], ""
    for w_ in words:
        tt = (cur + " " + w_).strip()
        if f.getlength(tt) > maxw and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur); lh = int(size * 1.15); hh = lh * len(lines) + 60
    im = Image.new("RGBA", (W, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines): d.text(((W - f.getlength(ln)) / 2, 30 + i * lh), ln, font=f, fill=color + (255,))
    a = toarr(im); sh = gaussian_filter(a[..., 3], 12)
    ta = a[..., 3:4] / 255
    rgb = a[..., :3] * ta + np.array(glow, np.float32) * (1 - ta)
    res = np.concatenate([rgb, np.maximum(a[..., 3], np.clip(sh * 1.4, 0, 255))[..., None]], -1)
    _tc[key] = res; return res

def blit(img, t_, y, alpha, dx=0):
    if alpha <= 0: return
    h = t_.shape[0]; y = int(y)
    if y >= H or y + h <= 0: return
    src = t_ if not dx else np.roll(t_, int(dx), axis=1)
    y0, y1 = max(0, y), min(H, y + h); s = src[y0 - y:y1 - y]
    a = s[..., 3:4] / 255 * alpha
    img[y0:y1] = img[y0:y1] * (1 - a) + s[..., :3] * a

CAPF = ImageFont.truetype(F_CAP, 74)
def chunks(text):
    words = text.split(); out = []; cur = []
    for w_ in words:
        cur.append(w_)
        if len(cur) >= 3 or w_.endswith((",", ".", "?", "…")) or w_.endswith("..."):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def caption_img(words, active):
    key = ("cap", tuple(words), active)
    if key in _tc: return _tc[key]
    sp = CAPF.getlength(" "); tw = sum(CAPF.getlength(w_.upper()) for w_ in words) + sp * (len(words) - 1)
    lines = [words]
    if tw > 940:
        h_ = (len(words) + 1) // 2
        lines = [words[:h_], words[h_:]]
    hh = 100 * len(lines) + 40
    im = Image.new("RGBA", (W, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); idx = 0
    for li, ln in enumerate(lines):
        lw = sum(CAPF.getlength(w_.upper()) for w_ in ln) + sp * (len(ln) - 1); x = (W - lw) / 2
        for w_ in ln:
            col = (255, 214, 60) if idx == active else (245, 242, 235)
            d.text((x, 20 + li * 100), w_.upper(), font=CAPF, fill=col + (255,), stroke_width=7, stroke_fill=(0, 0, 0, 255))
            x += CAPF.getlength(w_.upper()) + sp; idx += 1
    a = toarr(im); sh = gaussian_filter(a[..., 3], 8) * .6
    ta = a[..., 3:4] / 255
    res = np.concatenate([a[..., :3] * ta, np.maximum(a[..., 3], sh)[..., None]], -1)
    _tc[key] = res; return res

def draw_captions(img, t, i, y=1260):
    if LINES[i].get("nocap"): return
    text = LINES[i]["say"]; vd = VM[i]["pdur"] - .25
    tl = t - PRE
    if tl < 0 or tl > vd + PADS[i] * .7: return
    ch = chunks(text); total = sum(len(" ".join(c)) + 2 for c in ch)
    acc = 0
    for c in ch:
        L = len(" ".join(c)) + 2; st = acc / total * vd; en = (acc + L) / total * vd; acc += L
        if st <= tl < en or (c is ch[-1] and tl >= en):
            # active word
            wl = [len(w_) + 1 for w_ in c]; pos = (tl - st) / max(en - st, .01) * sum(wl)
            a_ = 0; cum = 0
            for k, l_ in enumerate(wl):
                cum += l_
                if pos < cum: a_ = k; break
            else: a_ = len(c) - 1
            pop = ease((tl - st) / .12)
            blit(img, caption_img(c, a_), y + (1 - pop) * 18, pop)
            return

HEADER = big_text(META["header"], 34, F_BIG, (175, 165, 155), (0, 0, 0))

def zoom(img, z, cx=.5, cy=.5):
    if abs(z - 1) < 1e-3: return img
    cw, ch = W / z, H / z; x0 = (W - cw) * cx; y0 = (H - ch) * cy
    return toarr(toimg(img).resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)))

# ---------------- bases ----------------
NIGHT_SKY = sky((6, 9, 18), (34, 44, 70))
MOUNT_FAR = ridges_img([(1060, 130, 45, 1, (24, 31, 50))])
MOUNT_MID = ridges_img([(1170, 95, 32, 2, (15, 20, 34))])
MOUNT_NEAR = ridges_img([(1300, 70, 26, 4, (9, 12, 22))])
GROUND = ridges_img([(1440, 55, 30, 9, (5, 6, 11))])

def night(t, pan=0.0, k=1.0, near=True):
    img = NIGHT_SKY.copy(); draw_stars(img, t, pan * .1)
    over(img, MOUNT_FAR, 300 + pan * .2); over(img, MOUNT_MID, 300 + pan * .45)
    if near: over(img, MOUNT_NEAR, 300 + pan * .8); over(img, GROUND, 300 + pan * 1.2)
    return img * k

def ruins_layer(seed=11, base=1330, col=(4, 5, 9), w=W + 600):
    im = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed); x = 60
    while x < w - 60:
        bw = r.integers(40, 130); bh = r.integers(30, 200) if r.random() > .25 else r.integers(5, 25)
        d.rectangle([x, base - bh, x + bw, base + 40], fill=col + (255,))
        for _ in range(r.integers(1, 4)):
            sx = x + r.integers(0, max(1, bw - 25)); d.rectangle([sx, base - bh - r.integers(8, 24), sx + r.integers(14, 30), base - bh], fill=col + (255,))
        if r.random() < .25:  # doorway
            dx_ = x + bw // 2; d.rectangle([dx_ - 10, base - min(bh, 60), dx_ + 10, base + 40], fill=(0, 0, 0, 0))
        x += bw + r.integers(-10, 45)
    d.rectangle([0, base + 20, w, H], fill=col + (255,))
    return toarr(im)
RUINS = ruins_layer()

def chullpas_layer(w=W + 800):
    im = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(4)
    base = 1360
    for x in range(40, w, 150):
        x += r.integers(-30, 30); hw = r.integers(40, 70); hh = r.integers(110, 190)
        d.rectangle([x - hw, base - hh, x + hw, base], fill=(5, 6, 11, 255))
        d.polygon([(x - hw - 12, base - hh), (x + hw + 12, base - hh), (x, base - hh - 70)], fill=(5, 6, 11, 255))
        d.rectangle([x - 12, base - 55, x + 12, base], fill=(0, 0, 0, 255))
    d.rectangle([0, base, w, H], fill=(4, 5, 9, 255))
    return toarr(im)
CHULLPAS = chullpas_layer()

DAWN_SKY = sky((40, 48, 66), (140, 134, 136))
DAWN_M = ridges_img([(1100, 110, 40, 1, (70, 76, 92)), (1190, 80, 30, 2, (54, 58, 72)), (1300, 60, 25, 4, (40, 43, 54))])

# ---- shots del episodio (episodios/<ep>/shots.py) ----
exec(open(WD + "/shots.py").read())

def frame(i, t):
    name = LINES[i]["shot"]; d_ = DURS[i]
    img = SHOTS[name](t, d_)
    if name not in NOCAP: draw_captions(img, t, i, CAPY.get(name, 640))
    return img

def render(i):
    name = LINES[i]["shot"]; d_ = DURS[i]; n = int(round(d_ * FPS))
    tmp = f"{OUT}/{i:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    fi = 0 if name in META.get("no_fade_in", []) else .25
    fo = 0 if name in META.get("no_fade_out", []) else .25
    for k in range(n):
        t = k / FPS
        img = frame(i, t) * vig + GRAINS[k % 6]
        f = (ease(t / fi) if fi else 1) * (ease((d_ - t) / fo) if fo else 1)
        img *= f; blit(img, HEADER, 140, .5 * f)
        p.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    os.replace(tmp, f"{OUT}/{i:02d}.mp4"); print("ok", i, name, n, flush=True)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        ims = []
        for i in range(len(LINES)):
            for fr in (.35, .8):
                t = DURS[i] * fr; img = frame(i, t) * vig; blit(img, HEADER, 140, .5)
                ims.append(toimg(img).resize((270, 480)))
        cols = 12; sheet = Image.new("RGB", (270 * cols, 480 * math.ceil(len(ims) / cols)))
        for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 270, (k // cols) * 480))
        sheet.save(WD + "/sheet.jpg", quality=85); print("total", sum(DURS))
    else:
        idx = [int(a) for a in sys.argv[3:]] or range(len(LINES))
        for i in idx: render(i)
