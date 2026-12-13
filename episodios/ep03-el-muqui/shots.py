# ---------------- shots (ep3: El Muqui) ----------------
VPX, VPY = 540, 930
ROCKTEX = gaussian_filter(np.random.default_rng(31).random((H // 3, W // 3)), 1.6)
ROCKTEX = (ROCKTEX - ROCKTEX.min()) / (ROCKTEX.max() - ROCKTEX.min())
ROCKTEX = (toarr(Image.fromarray((ROCKTEX * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)) / 255 * .7 + .55)[..., None]

def tunnel(t, pos=0.0, light=1.0, beams=True, dark=0.0):
    """mine gallery in perspective; pos = distance travelled; light = lamp strength"""
    img = np.zeros((H, W, 3), np.float32) + 3
    pil = toimg(img); d = ImageDraw.Draw(pil)
    sp = 1.0; off = pos % sp
    zs = [0.32 + k * sp - off for k in range(13, -1, -1)]
    zs = [z for z in zs if z > 0.18]
    def box(z):
        s = 1 / z
        return (VPX - 560 * s, VPY - 520 * s, VPX + 560 * s, VPY + 760 * s)
    def shade(z, base):
        b = light * min(1.0, 0.9 / z) ** 1.6
        return tuple(int(c * b) for c in base)
    for a, b in zip(zs[:-1], zs[1:]):  # far -> near
        x0, y0, x1, y1 = box(a); X0, Y0, X1, Y1 = box(b)
        d.polygon([(x0, y1), (x1, y1), (X1, Y1), (X0, Y1)], fill=shade(a, (70, 58, 48)))   # floor
        d.polygon([(x0, y0), (x1, y0), (X1, Y0), (X0, Y0)], fill=shade(a, (40, 34, 32)))   # ceiling
        d.polygon([(x0, y0), (x0, y1), (X0, Y1), (X0, Y0)], fill=shade(a, (56, 46, 40)))   # left wall
        d.polygon([(x1, y0), (x1, y1), (X1, Y1), (X1, Y0)], fill=shade(a, (52, 43, 38)))   # right wall
    # rails
    for rx in (-170, 170):
        d.line([(VPX + rx / zs[0], VPY + 760 / zs[0]), (VPX + rx / zs[-1], VPY + 760 / zs[-1])], fill=shade(1.2, (90, 86, 84)), width=6)
    for z in zs:
        s = 1 / z; x0, y0, x1, y1 = box(z)
        d.line([(VPX - 230 * s, y1 - 4 * s), (VPX + 230 * s, y1 - 4 * s)], fill=shade(z, (40, 26, 16)), width=max(1, int(18 * s)))
        if beams:
            bw = max(2, int(44 * s)); col = shade(z, (110, 74, 42))
            d.rectangle([x0 + 20 * s, y0, x0 + 20 * s + bw, y1], fill=col)
            d.rectangle([x1 - 20 * s - bw, y0, x1 - 20 * s, y1], fill=col)
            d.rectangle([x0, y0 + 10 * s, x1, y0 + 10 * s + bw], fill=col)
    img = toarr(pil) * ROCKTEX
    # far darkness
    add_glow(img, VPX, VPY + 120, -0.15, r=200, col=(255, 255, 255))
    if dark: img *= (1 - dark)
    return img

def muqui(d, cx, foot, h, col=(2, 2, 4), sway=0.0, hammer=None):
    """small stocky mine spirit: helmet, broad shoulders, short legs, long arms"""
    top = foot - h; hr = h * .16; sx = sway * h * .04
    d.rectangle([cx - h * .14, foot - h * .3, cx - h * .04, foot], fill=col)
    d.rectangle([cx + h * .04, foot - h * .3, cx + h * .14, foot], fill=col)
    d.polygon([(cx - h * .3 + sx, top + hr * 2.0), (cx + h * .3 + sx, top + hr * 2.0), (cx + h * .22, foot - h * .25), (cx - h * .22, foot - h * .25)], fill=col)
    d.line([(cx - h * .28 + sx, top + hr * 2.3), (cx - h * .36, foot - h * .2)], fill=col, width=max(3, int(h * .07)))
    ax = (cx + h * .36, foot - h * .2)
    if hammer is not None:
        ax = (cx + h * .3 + sx + math.cos(hammer) * h * .25, top + hr * 2.3 + math.sin(hammer) * h * .25)
        d.line([ax, (ax[0] + h * .05, ax[1] - h * .2)], fill=col, width=max(2, int(h * .03)))
        d.rectangle([ax[0] - h * .02, ax[1] - h * .27, ax[0] + h * .14, ax[1] - h * .19], fill=col)
    d.line([(cx + h * .28 + sx, top + hr * 2.3), ax], fill=col, width=max(3, int(h * .07)))
    hx, hy = cx + sx, top + hr * 1.25
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col)
    d.chord([hx - hr * 1.15, hy - hr * 1.5, hx + hr * 1.15, hy + hr * .4], 180, 360, fill=col)   # helmet
    d.rectangle([hx - hr * 1.45, hy - hr * .58, hx + hr * 1.45, hy - hr * .42], fill=col)          # brim
    # beard
    d.polygon([(hx - hr * .8, hy + hr * .4), (hx + hr * .8, hy + hr * .4), (hx, hy + hr * 2.0)], fill=col)
    return hx, hy

def miner(d, cx, foot, h, col=(3, 3, 6), sway=0.0, back=False):
    dancer(d, cx, foot, h, col=col, sway=sway, arms=not back)
    hr = h * .085; hx, hy = cx + sway * h * .05, foot - h + hr
    d.chord([hx - hr * 1.05, hy - hr * 1.5, hx + hr * 1.05, hy + hr * .3], 180, 360, fill=col)
    d.rectangle([hx - hr * 1.35, hy - hr * .65, hx + hr * 1.35, hy - hr * .5], fill=col)
    return hx, hy - hr * .9

MT_SKY = sky((5, 7, 15), (30, 34, 56), hz=1250)
MT = ridges_img([(900, 160, 40, 13, (20, 22, 34)), (1150, 110, 30, 5, (12, 13, 22))])
def mine_mouth(t, k=1.0, sky_=None, inside=(0, 0, 0)):
    img = (sky_ if sky_ is not None else MT_SKY).copy(); draw_stars(img, t, 0, .6)
    over(img, MT, 300)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    d.polygon([(0, 1250), (W, 1180), (W, H), (0, H)], fill=(14, 13, 18))
    # adit with timber frame
    d.rectangle([300, 980, 780, 1560], fill=(46, 34, 24)); d.rectangle([340, 1030, 740, 1560], fill=inside)
    d.rectangle([270, 960, 810, 1020], fill=(56, 40, 26))
    for x in (300, 740): d.rectangle([x, 1000, x + 40, 1560], fill=(52, 38, 25))
    for rx in (-90, 90): d.line([(540 + rx * .4, 1560), (540 + rx * 2.6, H)], fill=(60, 58, 60), width=8)
    img = toarr(pil)
    return img * k

def sh_hook(t, d_):
    img = tunnel(t, pos=t * .45, light=.8)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    a = ease((t - 1.0) / 1.2)
    if a > 0: muqui(d, VPX + 40, VPY + 190, 120, col=(int(4 + 0 * a),) * 3)
    img = toarr(pil)
    add_glow(img, VPX, VPY + 200, .25, r=600, col=(255, 200, 130))
    if a > .6: eyes(img, VPX + 40, VPY + 105, 3, 1, k=a)
    add_fog(img, t, .12, (120, 110, 100))
    return zoom(img, 1 + .12 * ease(t / d_), .5, .5)

def sh_title(t, d_):
    img = mine_mouth(t, .9)
    lf = 0
    for lt in (.05, .28):
        if lt < t < lt + .12: lf = 1 - (t - lt) / .12
    img += lf * 120 * np.clip((1250 - yy) / 1250, 0, 1)[..., None]
    eyes(img, 560, 1330, 7, 1 if (t % 1.8) > .12 else .05, k=ease((t - .5) / .4))
    add_fog(img, t, .25)
    blit(img, big_text("EL MUQUI", 190), 380, ease((t - .25) / .3))
    return zoom(img, 1.0 + .05 * t / d_, .5, .55)

def sh_tunnel(t, d_):
    img = tunnel(t, pos=1.3 + t * .6, light=.95)
    add_glow(img, VPX, VPY + 300, .3, r=700, col=(255, 200, 130))
    add_fog(img, t, .1, (120, 110, 100))
    return img

def sh_reveal(t, d_):
    img = tunnel(t, pos=4.0, light=.75)
    add_glow(img, VPX, VPY + 380, 1.0, r=560, col=(255, 190, 120))
    pil = toimg(img); d = ImageDraw.Draw(pil)
    a = ease(t / 1.2)
    muqui(d, VPX, VPY + 760, 640, sway=math.sin(t * 1.5) * .3, hammer=-1.2)
    img = toarr(pil)
    eyes(img, VPX, VPY + 760 - 640 + 640 * .2, 12, 1 if (t % 2.1) > .12 else .05, col=(255, 190, 60), k=a)
    return zoom(img, 1.0 + .15 * ease(t / d_), .5, .55)

def ledge(t, offer=True, candle=1.0, many=False):
    img = tunnel(t, pos=4.4, light=.35, beams=True)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    d.polygon([(60, 1350), (1020, 1320), (1080, 1440), (0, 1470)], fill=(52, 44, 40))
    d.rectangle([0, 1440, W, H], fill=(18, 15, 14))
    lights = []
    xs = (300, 540, 780) if many else (760,)
    for x in xs:
        d.rectangle([x - 12, 1250, x + 12, 1350], fill=(220, 210, 190)); lights.append((x, 1238))
    if offer:
        r = np.random.default_rng(3)
        for k in range(22):
            lx, ly = 300 + r.normal(0, 70), 1350 + r.normal(0, 10)
            d.ellipse([lx - 26, ly - 9, lx + 26, ly + 9], fill=(40 + r.integers(0, 30), 90 + r.integers(0, 40), 30))
        d.rectangle([480, 1160, 560, 1350], fill=(70, 50, 30)); d.rectangle([505, 1110, 535, 1160], fill=(70, 50, 30))
        d.rectangle([490, 1230, 550, 1290], fill=(200, 190, 150))
    if many:
        for x in (180, 900):
            d.chord([x - 80, 1240, x + 80, 1400], 180, 360, fill=(170, 140, 40)); d.rectangle([x - 100, 1312, x + 100, 1326], fill=(150, 120, 34))
    img = toarr(pil)
    for j, (x, y) in enumerate(lights):
        f = flick(t, j) * candle
        add_glow(img, x, y, .9 * f, r=360); add_glow(img, x, y, 1.4 * f, r=14, col=(255, 220, 150))
    return img

def sh_offering(t, d_):
    img = ledge(t)
    return zoom(img, 1.15 + .1 * ease(t / d_), .5, .7)

def sh_forget(t, d_):
    c = 1 - ease((t - 1.0) / .25)
    img = ledge(t, offer=False, candle=c)
    if c < .5:
        s = np.exp(-((xx - 760) ** 2 + (yy - (1150 - (t - 1.25) * 120)) ** 2) / 1500.)[..., None]
        img += s * 60 * max(0, 1 - (t - 1.25) / 1.5)
    return zoom(img, 1.3, .7, .7)

def sh_mock(t, d_):
    img = mine_mouth(t, .8, inside=(50, 30, 16))
    add_glow(img, 540, 1300, 1.0, r=480, col=(255, 170, 90))
    pil = toimg(img); d = ImageDraw.Draw(pil)
    for k, x in enumerate((400, 690)): miner(d, x, 1560, 360, col=(6, 6, 9), sway=math.sin(t * 9 + k) * .2)
    hx, hy = miner(d, 540, 1900, 820, sway=math.sin(t * 14) * .25)
    img = toarr(pil)
    add_fog(img, t, .15)
    return zoom(img, 1.05, .5, .6)

def sh_descend(t, d_):
    img = tunnel(t, pos=6 + t * .5, light=.7)
    add_glow(img, VPX, VPY + 250, .55, r=500, col=(255, 220, 160))
    pil = toimg(img); d = ImageDraw.Draw(pil)
    bob = math.sin(t * 7) * 10
    miner(d, 540, H + 220 + bob, 1100, back=True)
    img = toarr(pil)
    add_glow(img, 540, 830 + bob, .8, r=90, col=(255, 230, 180))
    return img

def sh_lamp(t, d_):
    on = 1.0 if (math.sin(t * 9) + math.sin(t * 23.3) * .7) > -.3 else .12
    if t > d_ - .6: on *= .4
    img = tunnel(t, pos=7.2, light=.75 * on)
    add_glow(img, VPX, VPY + 260, .6 * on, r=500, col=(255, 220, 160))
    return zoom(img, 1.1, .5, .5)

def sh_hammer(t, d_):
    beat = (t * 2.2) % 1
    sh = math.exp(-beat * 9) * (6 + 14 * t / d_)
    img = tunnel(t, pos=7.4, light=.5)
    add_glow(img, VPX, VPY + 300, .3, r=600, col=(255, 200, 130))
    r = np.random.default_rng(int(t * 6))
    for k in range(40):  # dust falling
        x = r.uniform(100, 980); y = (r.uniform(300, 1700) + t * 300) % 1700
        add_glow(img, x, y, .25 * math.exp(-beat * 3), r=5, col=(200, 190, 170))
    img = np.roll(img, int(sh * math.sin(t * 60)), axis=1)
    return zoom(img, 1.1 + .1 * ease(t / d_), .5, .5)

def sh_toc(t, d_):
    img = tunnel(t, pos=7.4, light=.12)
    parts = ["TOC...", "TOC...", "TOC."]
    n = len(parts)
    for k, p in enumerate(parts):
        st = (.27, 1.27, 2.19)[k]
        a = ease((t - st) / .1)
        if a <= 0: continue
        jit = math.sin(t * 70) * 10 * math.exp(-(t - st) * 6)
        blit(img, big_text(p, 170 + 20 * k), 520 + k * 300, a, dx=jit)
        if t - st < .08: img = img * .7 + 30
    return img

def sh_silence(t, d_):
    img = np.zeros((H, W, 3), np.float32) + 2
    op = 1 if (t % 2.4) > .12 else .05
    eyes(img, 540, 1060, 8, op, col=(255, 190, 60), k=ease((t - .6) / .5) * .9)
    return img

DAWN_MT = sky((60, 66, 86), (170, 150, 140), hz=1250)
def sh_found(t, d_):
    img = mine_mouth(t, 1.0, sky_=DAWN_MT, inside=(6, 6, 8))
    img = img * .9 + 12
    pil = toimg(img); d = ImageDraw.Draw(pil)
    # helmet lying on the ground
    d.chord([440, 1640, 640, 1780], 180, 360, fill=(150, 130, 40)); d.rectangle([410, 1706, 670, 1722], fill=(120, 100, 30))
    d.ellipse([520, 1655, 560, 1690], fill=(70, 70, 66))
    img = toarr(pil)
    add_fog(img, t, .3, (200, 200, 205))
    return zoom(img, 1.25 + .1 * ease(t / d_), .5, .9)

def sh_prints(t, d_):
    img = mine_mouth(t, 1.0, sky_=DAWN_MT, inside=(6, 6, 8)) * .85 + 10
    pil = toimg(img); d = ImageDraw.Draw(pil)
    d.polygon([(340, 1560), (740, 1560), (1080, H), (0, H)], fill=(110, 98, 86))
    p = ease(t / (d_ * .8)); n = int(14 * p) + 1
    for k in range(n):
        f = k / 14; y = 1580 + f * 320; x = 540 + (24 if k % 2 else -24) * (1 + f) + math.sin(f * 3) * 60
        s = 16 + 26 * f
        d.ellipse([x - s * .6, y - s, x + s * .6, y + s], fill=(30, 24, 20))
        for q in (-1, 0, 1): d.ellipse([x + q * s * .4 - s * .18, y - s * 1.45, x + q * s * .4 + s * .18, y - s * 1.1], fill=(30, 24, 20))
    img = toarr(pil)
    return zoom(img, 1.5, .5, 1.0 - .25 * ease(t / d_))

def sh_altar(t, d_):
    img = ledge(t, offer=True, many=True)
    return zoom(img, 1.05 + .08 * ease(t / d_), .5, .68)

def sh_cta(t, d_):
    img = tunnel(t, pos=3.2, light=.45)
    add_glow(img, VPX, VPY + 300, .25, r=700, col=(255, 200, 130))
    pil = toimg(img); d = ImageDraw.Draw(pil)
    muqui(d, VPX, VPY + 260, 150, col=(3, 3, 5))
    img = toarr(pil)
    eyes(img, VPX, VPY + 150, 4, 1 if (t % 2.2) > .12 else .05, col=(255, 190, 60), k=ease((t - 1.0) / .4))
    blit(img, big_text("SÍGUEME PARA MÁS HISTORIAS", 66, F_BIG, (236, 230, 220), (0, 0, 0)), 1720, ease((t - 2.0) / .4))
    return img

SHOTS = {"hook": sh_hook, "title": sh_title, "tunnel": sh_tunnel, "reveal": sh_reveal, "offering": sh_offering, "forget": sh_forget,
         "mock": sh_mock, "descend": sh_descend, "lamp": sh_lamp, "hammer": sh_hammer, "toc": sh_toc, "silence": sh_silence,
         "found": sh_found, "prints": sh_prints, "altar": sh_altar, "cta": sh_cta}
NOCAP = {"title", "toc"}
CAPY = {"hook": 1480, "tunnel": 1480, "reveal": 380, "offering": 560, "forget": 560, "mock": 560, "descend": 380,
        "lamp": 1480, "hammer": 1480, "silence": 1480, "found": 560, "prints": 560, "altar": 560, "cta": 1300}
