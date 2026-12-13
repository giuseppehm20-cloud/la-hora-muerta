# ---------------- shots (ep4: El Tunche) ----------------
JSKY = sky((12, 26, 40), (70, 110, 118), hz=1250)
RIVER_Y = 1330

def jungle_layer(seed, base, col, hmin=300, hmax=800, w=W + 900, palms=.35, lianas=True, gap=(70, 190)):
    im = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    c = col + (255,); x = -60
    while x < w + 60:
        h = r.integers(hmin, hmax); top = base - h
        if r.random() < palms:   # palm
            d.line([(x, base), (x + r.integers(-30, 30), top)], fill=c, width=int(10 + h * .015))
            px = x + r.integers(-30, 30)
            for a in np.linspace(-2.8, -.3, 7):
                L = h * .32
                pts = [(px + math.cos(a) * L * s_, top + math.sin(a) * L * s_ * .55 + (L * s_) ** 2 / (L * 2.2)) for s_ in np.linspace(0, 1, 8)]
                d.line(pts, fill=c, width=9)
        else:                    # broadleaf tree with canopy blobs
            tw = int(14 + h * .03)
            d.rectangle([x - tw // 2, top + h * .25, x + tw // 2, base], fill=c)
            for _ in range(r.integers(5, 9)):
                rx = r.integers(60, 160); ry = int(rx * r.uniform(.55, .8))
                cx_ = x + r.normal(0, 90); cy_ = top + r.uniform(0, h * .35)
                d.ellipse([cx_ - rx, cy_ - ry, cx_ + rx, cy_ + ry], fill=c)
            if lianas and r.random() < .6:
                x2 = x + r.integers(80, 220); yb = top + h * r.uniform(.4, .7)
                d.line([(x, top + 60), ((x + x2) / 2, yb), (x2, top + 80)], fill=c, width=4, joint="curve")
        x += int(r.integers(*gap))
    if base - 10 < H: d.rectangle([0, base - 10, w, H], fill=c)
    return toarr(im)

J_FAR = jungle_layer(5, RIVER_Y - 40, (26, 48, 52), 250, 520, palms=.4)
J_MID = jungle_layer(9, RIVER_Y + 10, (9, 18, 20), 300, 600, palms=.35)
J_NEAR = jungle_layer(17, H + 40, (1, 3, 3), 1300, 1800, palms=1.0, lianas=False, gap=(520, 760))

def water(img, t, y0=RIVER_Y, moonx=760):
    rows = H - y0
    g = np.linspace(0, 1, rows)[:, None, None]
    img[y0:] = np.array((40, 66, 72), np.float32) * (1 - g) + np.array((8, 16, 20), np.float32) * g
    # reflection of the moon: broken streak
    for k in range(26):
        y = y0 + 12 + k * k * 1.0 + 4
        if y >= H: break
        wdt = 60 + k * 9 + 30 * math.sin(t * 2 + k * 1.7)
        x = moonx + 25 * math.sin(t * 1.3 + k)
        add_glow(img, x, y, .35 * (1 - k / 28), r=int(max(8, wdt / 2)), col=(170, 200, 210))
    return img

def jungle(t, pan=0.0, k=1.0, river=True, near=True, moon=True):
    img = JSKY.copy(); draw_stars(img, t, pan * .05, .4)
    if moon:
        add_glow(img, 760, 380, .7, r=320, col=(140, 170, 180)); add_glow(img, 760, 380, 2.5, r=55, col=(220, 230, 225))
    over(img, J_FAR, 300 + pan * .3); over(img, J_MID, 300 + pan * .6)
    if river: water(img, t)
    if near: over(img, J_NEAR, 300 + pan * 1.4)
    return img * k

def fireflies(img, t, n=24, k=1.0, seed=2, area=(0, 600, W, 1500)):
    r = np.random.default_rng(seed)
    for i in range(n):
        x = area[0] + r.random() * (area[2] - area[0]) + 40 * math.sin(t * .7 + i)
        y = area[1] + r.random() * (area[3] - area[1]) + 30 * math.sin(t * .9 + i * 2)
        b = max(0, math.sin(t * (1.5 + r.random()) + i * 3)) ** 2
        add_glow(img, x, y, .9 * b * k, r=10, col=(200, 255, 120))

def canoe(d, cx, y, L, t, col=(2, 3, 4), paddle=0.0, h=300):
    lant = campesino(d, cx, y + h * .25, h, col=col, walk=False)
    a = paddle
    hx, hy = cx + h * .12, y - h * .38
    d.line([(hx - math.cos(a) * h * .25, hy - h * .25), (hx + math.cos(a) * h * .45, y + h * .25)], fill=col, width=max(3, int(h * .025)))
    d.polygon([(cx - L / 2, y - 10), (cx + L / 2, y - 20), (cx + L * .42, y + 22), (cx - L * .44, y + 24)], fill=col)

def stilt_house(d, x, base, w, col=(3, 5, 6), window=None):
    fl = base - 180
    for px in np.linspace(x + 10, x + w - 10, 5): d.rectangle([px - 7, fl, px + 7, base + 30], fill=col)
    d.rectangle([x, fl - 200, x + w, fl], fill=col)
    d.polygon([(x - 70, fl - 190), (x + w + 70, fl - 190), (x + w / 2, fl - 380)], fill=col)
    if window: d.rectangle([x + w * .3, fl - 150, x + w * .6, fl - 60], fill=window)
    return (x + w * .45, fl - 105)

def sh_hook(t, d_):
    img = jungle(t, pan=t * 18)
    fireflies(img, t)
    a = ease((t - 2.5) / 1.0)
    eyes(img, 300, 1180, 5, 1 if (t % 2.0) > .12 else .05, col=(220, 240, 255), k=a * .8)
    add_fog(img, t, .3, (120, 150, 150))
    return zoom(img, 1 + .2 * ease(t / d_), .4, .58)

def sh_title(t, d_):
    img = jungle(t, 220, .85)
    lf = 0
    for lt in (.05, .28):
        if lt < t < lt + .12: lf = 1 - (t - lt) / .12
    img += lf * 120 * np.clip((1250 - yy) / 1250, 0, 1)[..., None]
    add_fog(img, t, .35, (120, 150, 150))
    blit(img, big_text("EL TUNCHE", 190), 760, ease((t - .25) / .3))
    return zoom(img, 1.0 + .05 * t / d_, .5, .55)

def sh_jungle(t, d_):
    img = jungle(t, pan=300 + t * 40, river=False)
    fireflies(img, t, 30, seed=5)
    add_fog(img, t, .45, (110, 140, 140), mask=BAND)
    return zoom(img, 1.08, .5, .6)

def sh_village(t, d_):
    img = jungle(t, 500, .8, near=False)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    win = stilt_house(d, 120, RIVER_Y + 40, 360, window=(230, 160, 80))
    stilt_house(d, 640, RIVER_Y + 20, 300)
    img = toarr(pil)
    add_glow(img, win[0], win[1], .6 * flick(t, 1), r=200, col=(255, 160, 80))
    add_glow(img, win[0], RIVER_Y + 140, .15, r=160, col=(255, 160, 80))
    add_fog(img, t, .3, (120, 150, 150))
    return zoom(img, 1.1 - .08 * ease(t / d_), .4, .6)

def sh_canoe(t, d_):
    img = jungle(t, pan=700 + t * 12, near=False)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    x = 200 + 500 * ease(t / d_)
    canoe(d, x, RIVER_Y + 170, 620, t, paddle=math.sin(t * 2.5), h=380)
    img = toarr(pil)
    add_glow(img, x + 280, RIVER_Y + 120, .6 * flick(t, 2), r=130, col=(255, 170, 80))
    add_glow(img, x + 280, RIVER_Y + 120, 1.2, r=10, col=(255, 220, 160))
    add_fog(img, t, .35, (120, 150, 150))
    return zoom(img, 1.05, .5, .65)

def sh_listen(t, d_):
    img = jungle(t, 760, .9, near=False)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    canoe(d, 540, RIVER_Y + 260, 900, t, paddle=.2, h=560)
    img = toarr(pil)
    add_glow(img, 900, RIVER_Y + 200, .6 * flick(t, 2), r=160, col=(255, 170, 80))
    fireflies(img, t, 12, .6)
    return zoom(img, 1.0 + .15 * ease(t / d_), .55, .6)

def sh_trees(t, d_):
    img = jungle(t, 900 + t * 8, .9)
    # a pale wisp drifting between trunks
    x = 180 + 700 * ease(t / d_); y = 1150 + 40 * math.sin(t * 2)
    add_glow(img, x, y, .35, r=140, col=(170, 190, 200)); add_glow(img, x - 60, y + 10, .2, r=90, col=(170, 190, 200))
    add_fog(img, t, .35, (120, 150, 150))
    return zoom(img, 1.3, .5, .6)

def sh_whistle(t, d_):
    img = jungle(t, 760, .85, near=False)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    canoe(d, 420, RIVER_Y + 520, 1200, t, paddle=.2, h=1000)
    img = toarr(pil)
    # whistle rings from his mouth toward the trees
    mx, my = 520, RIVER_Y + 520 - 1000 + 150
    for k in range(4):
        ph = (t * .9 + k * .25) % 1
        r_ = 30 + ph * 500
        ring = np.exp(-((np.sqrt((xx - mx) ** 2 + (yy - my) ** 2) - r_) / 6) ** 2) * (xx > mx)
        img += ring[..., None] * (1 - ph) * 50 * (t > .9)
    return img

def sh_quiet(t, d_):
    img = jungle(t, 900, .8)
    fireflies(img, t, 30, k=max(0, 1 - t / .8))
    add_fog(img, t * .2, .3, (120, 150, 150))
    return zoom(img, 1.3 + .05 * t / d_, .5, .6)

def sh_branches(t, d_):
    img = jungle(t, 1000, .9, river=False, near=False)
    img[RIVER_Y:] *= .3
    pil = toimg(img); d = ImageDraw.Draw(pil)
    r = np.random.default_rng(8)
    sh_ = ease((t - .5) / 1.0)
    for k in range(9):  # foreground branches shaking
        bx = r.uniform(-100, 1180); by = r.uniform(900, 1700)
        jx = math.sin(t * 30 + k) * 18 * sh_ * (1 if k % 2 else -1)
        for j in range(6):
            ang = r.uniform(0, 6.28); L = r.uniform(80, 200)
            d.ellipse([bx + jx + math.cos(ang) * L - 70, by + math.sin(ang) * L * .5 - 35, bx + jx + math.cos(ang) * L + 70, by + math.sin(ang) * L * .5 + 35], fill=(1, 2, 2))
    # tall shape behind the leaves
    sx = 600 + 30 * math.sin(t * 1.3)
    d.ellipse([sx - 70, 820, sx + 70, 980], fill=(0, 0, 0)); d.polygon([(sx - 120, 1300), (sx + 120, 1300), (sx + 80, 960), (sx - 80, 960)], fill=(0, 0, 0))
    img = toarr(pil)
    eyes(img, sx, 900, 7, 1 if (t % 1.9) > .12 else .05, col=(220, 240, 255), k=ease((t - 1.4) / .4))
    return zoom(img, 1.05 + .08 * ease(t / d_), .55, .5)

def sh_row(t, d_):
    img = jungle(t, pan=1200 + t * 140, near=True)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    canoe(d, 540, RIVER_Y + 230, 700, t, paddle=math.sin(t * 9) * 1.2, h=420)
    img = toarr(pil)
    for k in range(6):
        x = ((t * 900 + k * 260) % 1400) - 200
        add_glow(img, 1080 - x, RIVER_Y + 280 + k * 20, .12, r=70, col=(150, 180, 190))
    return zoom(img, 1.05, .5, .62)

def sh_shore(t, d_):
    img = jungle(t, pan=1600 + t * 120, near=False)
    # pale figure keeping pace on the bank
    x = 300 + 40 * math.sin(t * 3); y = RIVER_Y - 60
    pil = toimg(img); d = ImageDraw.Draw(pil)
    dancer(d, x, y + 20, 230, col=(60, 70, 74), arms=False)
    img = toarr(pil)
    add_glow(img, x, y - 120, .25, r=150, col=(160, 180, 190))
    over(img, J_NEAR, 300 + (1600 + t * 120) * 1.4)
    add_fog(img, t, .45, (120, 150, 150))
    return zoom(img, 1.2, .3, .62)

def hut_interior(t, k=1.0):
    img = np.zeros((H, W, 3), np.float32) + np.array((22, 14, 10), np.float32)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    for x in range(0, W, 48): d.line([(x, 0), (x, H)], fill=(30, 20, 13), width=30)
    # window opening to the night jungle
    wx0, wy0, wx1, wy1 = 260, 560, 820, 1220
    d.rectangle([wx0 - 30, wy0 - 30, wx1 + 30, wy1 + 30], fill=(14, 9, 6))
    img = toarr(pil)
    night = zoom(jungle(t, 300, 1.3, river=False, near=False), 1.6, .5, .4)
    img[wy0:wy1, wx0:wx1] = night[wy0:wy1, wx0:wx1]
    return img, (wx0, wy0, wx1, wy1)

def sh_window(t, d_):
    img, (wx0, wy0, wx1, wy1) = hut_interior(t)
    sub = img[wy0:wy1, wx0:wx1]
    # silhouette crossing the window, close to the glass
    p = ease((t - .8) / 1.6); x = wx1 + 150 - (wx1 - wx0 + 300) * p
    pil = toimg(img); d = ImageDraw.Draw(pil)
    d.ellipse([x - 90, wy0 + 120, x + 90, wy0 + 330], fill=(0, 0, 0)); d.rectangle([x - 150, wy0 + 320, x + 150, wy1], fill=(0, 0, 0))
    img2 = toarr(pil); img[wy0:wy1, wx0:wx1] = img2[wy0:wy1, wx0:wx1]
    add_glow(img, 900, 1500, .7 * flick(t, 3), r=500, col=(255, 150, 70))
    pil = toimg(img); d = ImageDraw.Draw(pil)
    d.rectangle([wx0 - 30, wy0 - 30, wx1 + 30, wy0], fill=(26, 17, 11)); d.rectangle([wx0 - 30, wy1, wx1 + 30, wy1 + 30], fill=(26, 17, 11))
    d.rectangle([wx0 - 30, wy0, wx0, wy1], fill=(26, 17, 11)); d.rectangle([wx1, wy0, wx1 + 30, wy1], fill=(26, 17, 11))
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(26, 17, 11), width=14)
    dancer(d, 880, H + 60, 760, col=(4, 3, 3), arms=False)   # fisherman in bed/room, back to us
    return zoom(toarr(pil), 1.0 + .08 * ease(t / d_), .5, .45)

def sh_eyes(t, d_):
    img = jungle(t, 400, .55)
    add_fog(img, t, .35, (120, 150, 150))
    for k, (x, y, s) in enumerate([(540, 1050, 9), (220, 1250, 4), (860, 1180, 5)]):
        op = 1 if ((t + k * .7) % 2.3) > .12 else .05
        eyes(img, x, y, s, op, col=(220, 240, 255), k=ease((t - .3 - k * .6) / .5))
    return zoom(img, 1.0 + .1 * ease(t / d_), .5, .55)

def sh_cta(t, d_):
    img = jungle(t, 200, .65)
    fireflies(img, t, 20, .7)
    eyes(img, 540, 1250, 6, 1 if (t % 2.2) > .12 else .05, col=(220, 240, 255), k=ease((t - 1.0) / .4))
    add_fog(img, t, .3, (120, 150, 150))
    blit(img, big_text("SÍGUEME PARA MÁS HISTORIAS", 66, F_BIG, (236, 230, 220), (0, 0, 0)), 1720, ease((t - 2.0) / .4))
    return img

SHOTS = {"hook": sh_hook, "title": sh_title, "jungle": sh_jungle, "village": sh_village, "canoe": sh_canoe, "listen": sh_listen,
         "trees": sh_trees, "whistle": sh_whistle, "quiet": sh_quiet, "branches": sh_branches, "row": sh_row, "shore": sh_shore,
         "window": sh_window, "eyes": sh_eyes, "cta": sh_cta}
NOCAP = {"title"}
CAPY = {"hook": 560, "jungle": 560, "village": 380, "canoe": 560, "listen": 380, "trees": 560, "whistle": 380, "quiet": 560,
        "branches": 380, "row": 380, "shore": 560, "window": 1380, "eyes": 560, "cta": 380}
