# ---------------- shots (ep2: Casa Matusita) ----------------
CITY_SKY = sky((5, 7, 14), (38, 30, 46), hz=1300)

def city_layer(seed, base, hmin, hmax, col, wincol, wmin=60, wmax=170, w=W + 600, lit=.18):
    im = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed); x = -20
    while x < w:
        bw = int(r.integers(wmin, wmax)); bh = int(r.integers(hmin, hmax))
        d.rectangle([x, base - bh, x + bw, H], fill=col + (255,))
        for wy in range(base - bh + 20, base - 10, 34):
            for wx in range(x + 12, x + bw - 14, 26):
                if r.random() < lit: d.rectangle([wx, wy, wx + 10, wy + 16], fill=wincol + (255,))
        x += bw + int(r.integers(0, 18))
    return toarr(im)
CITY_FAR = city_layer(3, 1320, 120, 420, (16, 15, 24), (120, 100, 70), lit=.12)
CITY_NEAR = city_layer(7, 1420, 80, 300, (8, 8, 13), (200, 160, 90), lit=.2)

_casona = {}
def casona(mode="dark"):
    """facade of a two-storey Lima house with enclosed wooden balcony. modes: dark, lit, boarded, shops"""
    if mode in _casona: return _casona[mode]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    wall = (34, 30, 34) if mode != "shops" else (40, 36, 40)
    x0, x1, top, base = 70, 1010, 640, 1640
    d.rectangle([x0, top, x1, base], fill=wall + (255,))
    d.rectangle([x0 - 20, top - 30, x1 + 20, top + 10], fill=(22, 20, 24, 255))          # cornice
    d.rectangle([x0, 1120, x1, 1150], fill=(22, 20, 24, 255))                             # floor band
    # balcón limeño (enclosed wooden balcony) upper floor
    bx0, bx1, by0, by1 = 250, 830, 760, 1100
    d.rectangle([bx0, by0, bx1, by1], fill=(26, 16, 12, 255))
    d.polygon([(bx0 - 20, by0), (bx1 + 20, by0), (bx1, by0 - 40), (bx0, by0 - 40)], fill=(20, 12, 9, 255))
    d.rectangle([bx0 - 25, by1, bx1 + 25, by1 + 25], fill=(20, 12, 9, 255))
    for k in range(4):
        wx0 = bx0 + 25 + k * 140; wx1 = wx0 + 110
        if mode == "lit": fill = (230, 170, 90)
        elif mode == "boarded": fill = (8, 6, 6)
        else: fill = (10, 9, 12)
        d.rectangle([wx0, by0 + 40, wx1, by0 + 230], fill=fill + (255,))
        # lattice (celosía)
        for gx in range(wx0, wx1, 18): d.line([(gx, by0 + 40), (gx, by0 + 230)], fill=(26, 16, 12, 255), width=3)
        for gy in range(by0 + 40, by0 + 230, 18): d.line([(wx0, gy), (wx1, gy)], fill=(26, 16, 12, 255), width=3)
        if mode == "boarded":
            d.line([(wx0, by0 + 40), (wx1, by0 + 230)], fill=(70, 50, 34, 255), width=16)
            d.line([(wx1, by0 + 40), (wx0, by0 + 230)], fill=(70, 50, 34, 255), width=16)
        d.rectangle([wx0, by0 + 250, wx1, by1 - 20], fill=(20, 12, 9, 255))
    # side windows upper
    for sx in (110, 870):
        fill = (230, 170, 90) if mode == "lit" else (10, 9, 12)
        d.rectangle([sx, 800, sx + 100, 1040], fill=fill + (255,))
        if mode == "boarded":
            d.line([(sx, 800), (sx + 100, 1040)], fill=(70, 50, 34, 255), width=14); d.line([(sx + 100, 800), (sx, 1040)], fill=(70, 50, 34, 255), width=14)
    # ground floor
    if mode == "shops":
        for k, (sx, col) in enumerate([(100, (210, 60, 50)), (420, (60, 150, 210)), (740, (220, 180, 60))]):
            d.rectangle([sx, 1250, sx + 240, 1620], fill=(12, 12, 14, 255))
            d.rectangle([sx + 10, 1260, sx + 230, 1610], fill=(150, 140, 110, 255))
            for gy in range(1270, 1610, 22): d.line([(sx + 10, gy), (sx + 230, gy)], fill=(110, 100, 80, 255), width=4)  # shutter
            d.rectangle([sx - 10, 1180, sx + 250, 1240], fill=col + (255,))
    else:
        d.rectangle([450, 1300, 630, 1640], fill=(14, 10, 10, 255))
        d.pieslice([450, 1210, 630, 1390], 180, 360, fill=(14, 10, 10, 255))
        for sx in (130, 760):
            fill = (220, 160, 80) if mode == "lit" else (12, 11, 14)
            d.rectangle([sx, 1260, sx + 190, 1520], fill=fill + (255,))
            for gx in range(sx, sx + 190, 24): d.line([(gx, 1260), (gx, 1520)], fill=(18, 16, 18, 255), width=6)
    d.rectangle([0, 1640, W, H], fill=(12, 11, 13, 255))  # street
    _casona[mode] = toarr(im); return _casona[mode]

def street_lamp(img, x, y, k=1.0):
    pil = toimg(img); d = ImageDraw.Draw(pil)
    d.line([(x, y), (x, 1700)], fill=(6, 6, 8), width=10); d.line([(x, y), (x + 60, y)], fill=(6, 6, 8), width=8)
    img2 = toarr(pil); add_glow(img2, x + 60, y + 10, .7 * k, r=260, col=(255, 190, 110)); add_glow(img2, x + 60, y + 10, 1.5 * k, r=16, col=(255, 230, 180))
    return img2

def night_city(t, pan=0):
    img = CITY_SKY.copy(); draw_stars(img, t, pan * .1, k=.5)
    over(img, CITY_FAR, 300 + pan * .3); over(img, CITY_NEAR, 300 + pan * .6)
    return img

def house_scene(t, mode, k_sky=1.0, pan=0):
    img = night_city(t, pan) * k_sky
    over(img, casona(mode), 0)
    return img

def sh_city(t, d_):
    img = night_city(t, t * 25)
    # casona emerging in center
    c = casona("dark"); small = toarr(toimg(c).resize((W // 2, H // 2)))
    lay = np.zeros((H, W, 4), np.float32); lay[H // 2 - 180: H - 180, W // 4: W // 4 + W // 2] = small[:H // 2]
    over(img, lay)
    add_fog(img, t, .25)
    return zoom(img, 1 + .7 * ease(t / d_), .5, .62)

def sh_title(t, d_):
    img = house_scene(t, "dark")
    lf = 0
    for lt in (.05, .3):
        if lt < t < lt + .12: lf = 1 - (t - lt) / .12
    img += lf * 150 * np.clip((1400 - yy) / 1400, 0, 1)[..., None]
    add_fog(img, t, .3)
    blit(img, big_text("LA CASA MATUSITA", 150), 300, ease((t - .5) / .3))
    return zoom(img, 1.0 + .05 * t / d_, .5, .5)

def sh_family(t, d_):
    img = house_scene(t, "lit", .9)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    for k, x in enumerate((330, 470, 610)):  # silhouettes in balcony windows
        dancer(d, x + 30 + math.sin(t * .8 + k) * 10, 990, 200, col=(60, 36, 20), arms=False)
    img = toarr(pil)
    add_glow(img, 540, 900, .35, r=500, col=(255, 170, 80))
    add_fog(img, t, .2)
    return zoom(img, 1.08 - .08 * ease(t / d_), .5, .45)

def dining(t, chaos=0.0, k=1.0):
    img = np.zeros((H, W, 3), np.float32) + np.array([16, 10, 10], np.float32)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    # wall panels
    for x in range(0, W, 180): d.rectangle([x + 10, 300, x + 170, 1150], outline=(30, 20, 18), width=6)
    # table
    jit = lambda s: (math.sin(t * 40 + s) * 14 * chaos)
    d.polygon([(80, 1380), (1000, 1380), (1080, 1560), (0, 1560)], fill=(30, 18, 12))
    d.rectangle([0, 1560, W, 1600], fill=(20, 12, 8))
    for k_, x in enumerate((160, 360, 720, 920)):
        dancer(d, x + jit(k_), 1420 + jit(k_ + 3), 420, arms=chaos > .3, sway=math.sin(t * 9 + k_) * chaos * 2)
    for x in (300, 540, 780):
        d.rectangle([x - 8, 1290, x + 8, 1380], fill=(220, 210, 190))
    img = toarr(pil)
    for j, x in enumerate((300, 540, 780)):
        f = flick(t, j) * k
        if chaos > .5 and (t * 7 + j) % 2 < .7: f *= .15
        add_glow(img, x, 1280, .9 * f, r=280); add_glow(img, x, 1280, 1.4 * f, r=14, col=(255, 220, 150))
    return img

def sh_dinner(t, d_):
    img = dining(t)
    return zoom(img, 1 + .08 * t / d_, .5, .7)

def sh_madness(t, d_):
    c = ease((t - .3) / 1.2)
    img = dining(t, chaos=c, k=1 - .5 * c)
    if 1.2 < t < 1.3 or 2.4 < t < 2.47: img = img * .3 + np.array([150, 0, 0], np.float32)
    shake = int(math.sin(t * 50) * 12 * c)
    img = np.roll(img, shake, axis=1)
    return zoom(img, 1.05 + .1 * c, .5, .7)

def sh_boarded(t, d_):
    img = house_scene(t, "boarded", .85)
    add_fog(img, t, .25)
    p = ease(t / d_)
    return zoom(img, 1.35, .5, .75 - .5 * p)   # tilt up to the boarded floor

def crt(img, x0, y0, w, h, content=None, t=0, static=0.0, off=0.0):
    pil = toimg(img); d = ImageDraw.Draw(pil)
    d.rounded_rectangle([x0 - 40, y0 - 40, x0 + w + 40, y0 + h + 90], 40, fill=(40, 34, 30))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 30, fill=(10, 12, 14))
    for k in range(2): d.ellipse([x0 + w - 120 + k * 60, y0 + h + 30, x0 + w - 80 + k * 60, y0 + h + 70], fill=(20, 18, 16))
    img = toarr(pil)
    sub = img[y0:y0 + h, x0:x0 + w]
    if content is not None: sub[:] = content
    if static > 0:
        n = np.random.default_rng(int(t * 30)).random((h // 4, w // 4))
        n = np.kron(n, np.ones((4, 4)))[:h, :w, None] * 200
        sub[:] = sub * (1 - static) + n * static
    sub *= (0.85 + 0.15 * (np.arange(h) % 6 < 3))[:, None, None]
    if off > 0:
        lh = max(2, int(h * (1 - off)))
        m = np.zeros((h, 1, 1), np.float32); c0 = h // 2 - lh // 2; m[c0:c0 + lh] = 1
        sub *= m
        if off > .9: sub[h // 2 - 2:h // 2 + 2, w // 2 - 40:w // 2 + 40] = 255
    img[y0:y0 + h, x0:x0 + w] = sub
    return img

def presenter_frame(t, w, h):
    f = np.zeros((h, w, 3), np.float32) + np.array([30, 40, 70], np.float32)
    pil = toimg(f); d = ImageDraw.Draw(pil)
    for k in range(6): d.ellipse([60 + k * 120, 40, 120 + k * 120, 100], fill=(200, 180, 120))
    d.ellipse([w / 2 - 70, 170, w / 2 + 70, 330], fill=(10, 10, 14))
    d.polygon([(w / 2 - 170, h), (w / 2 + 170, h), (w / 2 + 120, 330), (w / 2 - 120, 330)], fill=(10, 10, 14))
    d.line([(w / 2 + 60, 380), (w / 2 + 120, 300)], fill=(10, 10, 14), width=14); d.ellipse([w / 2 + 105, 270, w / 2 + 145, 310], fill=(60, 60, 64))
    f = toarr(pil)
    return f

def sh_tv(t, d_):
    img = np.zeros((H, W, 3), np.float32) + 10
    add_glow(img, 540, 1000, .5, r=700, col=(80, 110, 180))
    img = crt(img, 140, 700, 800, 600, presenter_frame(t, 800, 600), t, static=.15 + .1 * abs(math.sin(t * 3)))
    return zoom(img, 1.0 + .08 * t / d_, .5, .55)

def sh_enter(t, d_):
    img = house_scene(t, "dark", .8)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    op = ease((t - .3) / 1.5)
    d.rectangle([450, 1300, 450 + 180 * op, 1640], fill=(0, 0, 0))
    x = 760 - 230 * ease((t - .2) / (d_ - .2))
    campesino(d, x, 1700, 360, step=t * 6, walk=True)
    d.rectangle([x - 60, 1440, x - 10, 1475], fill=(3, 3, 6))
    img = toarr(pil)
    add_glow(img, x - 75, 1455, .5, r=120, col=(255, 60, 60))  # REC light glow
    add_fog(img, t, .22)
    return zoom(img, 1.25, .5, .9)

DAWN_CITY = sky((60, 66, 86), (170, 150, 140), hz=1300)
def sh_run(t, d_):
    img = DAWN_CITY.copy(); over(img, CITY_FAR, 300); over(img, casona("dark"), 0)
    img = img * .85 + 20
    pil = toimg(img); d = ImageDraw.Draw(pil)
    d.rectangle([450, 1300, 630, 1640], fill=(0, 0, 0))
    x = 540 - 700 * ease(t / (d_ * .9))
    campesino(d, x, 1720, 380, step=t * 16, walk=True)
    img = toarr(pil)
    add_fog(img, t, .35, (200, 200, 205))
    return zoom(img, 1.15, .5, .85)

def sh_pale(t, d_):
    img = np.zeros((H, W, 3), np.float32) + np.array([18, 18, 22], np.float32)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    jx = math.sin(t * 35) * 6
    d.ellipse([290 + jx, 520, 790 + jx, 1180], fill=(200, 200, 196))       # pale head
    d.ellipse([400 + jx, 760, 470 + jx, 820], fill=(20, 20, 24)); d.ellipse([610 + jx, 760, 680 + jx, 820], fill=(20, 20, 24))  # wide eyes
    d.ellipse([500 + jx, 960, 580 + jx, 1040], fill=(30, 20, 20))          # open mouth
    d.polygon([(180, H), (900, H), (760, 1200), (320, 1200)], fill=(12, 12, 16))
    img = toarr(pil)
    img = crt(np.zeros_like(img) + 8, 60, 400, 960, 1000, img[400:1400, 60:1020], t, static=.12)
    return zoom(img, 1 + .12 * ease(t / d_), .5, .45)

def sh_tvoff(t, d_):
    img = np.zeros((H, W, 3), np.float32) + 8
    img = crt(img, 140, 700, 800, 600, None, t, static=1.0, off=ease((t - .6) / .6))
    return img

DAY_DUSK = sky((14, 16, 30), (70, 50, 60), hz=1300)
def sh_today(t, d_):
    img = DAY_DUSK.copy(); over(img, CITY_FAR, 300 + t * 10); over(img, casona("shops"), 0)
    img = street_lamp(img, 40, 1150)
    for k in range(2):  # car lights passing
        x = ((t * 500 + k * 700) % 1800) - 400
        add_glow(img, x, 1760, .8, r=160, col=(255, 230, 180))
    return zoom(img, 1.15, .5, .85)

def sh_upstairs(t, d_):
    img = DAY_DUSK.copy(); over(img, CITY_FAR, 300); over(img, casona("boarded"), 0)
    img = img * .85
    p = ease(t / d_)
    return zoom(img, 1.5, .5, .85 - .6 * p)

def sh_neighbor(t, d_):
    img = house_scene(t, "dark", .6)
    lk = 1.0 if (t * 3) % 2.3 > .15 else .2
    img = street_lamp(img, 980, 1250, lk)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    dancer(d, 880, 1940, 700, arms=False)   # neighbor from behind, foreground
    img = toarr(pil)
    add_fog(img, t, .2)
    return zoom(img, 1.05 + .06 * t / d_, .55, .6)

def sh_peek(t, d_):
    img = house_scene(t, "dark", .5)
    img = zoom(img, 2.3, .5, .2)
    # one balcony window: curtain slides, pale face appears
    p = ease((t - .2) / 1.0)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    wx0, wy0, wx1, wy1 = 380, 760, 700, 1300
    d.rectangle([wx0, wy0, wx1, wy1], fill=(6, 5, 7))
    if p > 0:
        d.ellipse([480, 900, 600, 1050], fill=(int(170 * p), int(165 * p), int(158 * p)))
        d.polygon([(450, 1300), (630, 1300), (590, 1060), (490, 1060)], fill=(4, 4, 6))
    d.rectangle([wx0, wy0, wx0 + (wx1 - wx0) * (1 - .55 * p), wy1], fill=(70, 22, 22))  # curtain
    for gx in range(wx0, wx1, 22): d.line([(gx, wy0), (gx, wy1)], fill=(26, 16, 12), width=5)
    img = toarr(pil)
    if p > .6: eyes(img, 540, 960, 6, 1, col=(255, 40, 30), k=.8)
    return img

def sh_cta(t, d_):
    img = house_scene(t, "dark", .5)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    op = ease(t / 2.5); d.rectangle([450, 1300, 450 + 180 * op, 1640], fill=(0, 0, 0))
    img = toarr(pil)
    if op > .5: eyes(img, 540, 1450, 8, 1 if (t % 2.2) > .12 else .05, k=ease((t - 1.3) / .4))
    add_fog(img, t, .25)
    blit(img, big_text("SÍGUEME PARA MÁS HISTORIAS", 66, F_BIG, (236, 230, 220), (0, 0, 0)), 1720, ease((t - 2.0) / .4))
    return img

SHOTS = {"city": sh_city, "title": sh_title, "family": sh_family, "dinner": sh_dinner, "madness": sh_madness, "boarded": sh_boarded,
         "tv": sh_tv, "enter": sh_enter, "run": sh_run, "pale": sh_pale, "tvoff": sh_tvoff, "today": sh_today, "upstairs": sh_upstairs,
         "neighbor": sh_neighbor, "peek": sh_peek, "cta": sh_cta}
NOCAP = {"title"}
CAPY = {"title": 640, "dinner": 560, "madness": 560, "tv": 380, "pale": 1520, "tvoff": 1520, "peek": 1560, "cta": 1050, "neighbor": 560}

