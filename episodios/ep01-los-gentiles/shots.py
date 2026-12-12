# ---------------- shots ----------------
def sh_hook(t, d_):
    img = night(t, pan=t * 6)
    add_glow(img, 700, 1150, .35 * flick(t, 1), r=110)
    embers(img, t, 700, 1150, 15, n=10, rise=60, k=.5)
    add_fog(img, t)
    return zoom(img, 1 + .22 * ease(t / d_), .62, .58)

def sh_nosubas(t, d_):
    img = night(t, 40, .45)
    add_fog(img, t, .2)
    if t < .1: img = img * .2 + np.array([120, 0, 0], np.float32)
    a = ease(t / .15); jit = (math.sin(t * 70) * 8) if t < .6 else 0
    blit(img, big_text("NO SUBAS.", 190), 800, a, dx=jit)
    return img

def sh_abuelo(t, d_):
    img = night(t, 80 + t * 5, .55)
    add_glow(img, 600, 1520, 1.1 * flick(t, 2), r=520)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    abuelo(d, 380, 1600, 430, talk=abs(math.sin(t * 6)) * (1 if t < d_ - .4 else 0))
    # child listening
    dancer(d, 830, 1600, 210, arms=False)
    # logs
    d.line([(520, 1600), (690, 1560)], fill=(20, 10, 6), width=18); d.line([(520, 1560), (690, 1600)], fill=(20, 10, 6), width=18)
    flame(d, 605, 1570, 70, t, 1)
    img = toarr(pil)
    embers(img, t, 605, 1460, 30, n=35, rise=320, seed=3)
    add_fog(img, t, .12, (110, 90, 80))
    return zoom(img, 1.06 - .05 * ease(t / d_), .5, .7)

def sh_title(t, d_):
    img = night(t, 120, .8); over(img, RUINS, 200)
    lf = 0
    for lt in (.05, .25):
        if lt < t < lt + .12: lf = 1 - (t - lt) / .12
    img += lf * 140 * np.clip((HZ + 100 - yy) / HZ, 0, 1)[..., None]
    add_fog(img, t, .3)
    blit(img, big_text("LOS GENTILES", 170), 760, ease(t / .3))
    return zoom(img, 1.0 + .06 * t / d_, .5, .6)

def sh_village(t, d_):
    img = night(t, 160 + t * 10, .75, near=False); add_fog(img, t, .6, (110, 120, 150), speed=20, mask=BAND); over(img, CHULLPAS, 200 + t * 30)
    pil = toimg(img); d = ImageDraw.Draw(pil); torches = []
    for k in range(6):
        x = -120 + ((t * 75 + k * 170) % 1400); foot = 1460
        dancer(d, x, foot, 190, arms=False, sway=math.sin(t * 5 + k) * .3)
        d.line([(x + 25, foot - 120), (x + 40, foot - 200)], fill=(3, 3, 6), width=5); torches.append((x + 41, foot - 212))
    img = toarr(pil)
    for k, (x, y) in enumerate(torches):
        add_glow(img, x, y, .7 * flick(t, k), r=140); add_glow(img, x, y, 1.2, r=12, col=(255, 200, 120))
    add_fog(img, t, .25)
    return img

CAVE = None
def sh_sunrise(t, d_):
    p = ease(t / (d_ * .8))
    top = np.array((6, 9, 18)) * (1 - p) + np.array((60, 40, 50)) * p; bot = np.array((34, 44, 70)) * (1 - p) + np.array((250, 150, 70)) * p
    img = sky(tuple(top), tuple(bot))
    sy = HZ - 20 - 240 * p
    # rays
    rays = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(rays)
    for k in range(14):
        a = k * math.pi / 7 + t * .15
        dr.polygon([(540, sy), (540 + math.cos(a - .05) * 2200, sy + math.sin(a - .05) * 2200), (540 + math.cos(a + .05) * 2200, sy + math.sin(a + .05) * 2200)], fill=40)
    img += toarr(rays)[..., None] / 255 * p * np.array([255, 190, 110], np.float32)
    add_glow(img, 540, sy, 1.5 * p, r=420, col=(255, 170, 80)); add_glow(img, 540, sy, 2.5 * p, r=90, col=(255, 240, 200))
    over(img, MOUNT_FAR, 300); over(img, MOUNT_MID, 300)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    # cave hill on right
    d.polygon([(560, 1500), (760, 1180), (1080, 1100), (1080, 1920), (0, 1920), (0, 1500)], fill=(6, 6, 10))
    d.ellipse([820, 1300, 980, 1520], fill=(0, 0, 0))
    for k in range(5):
        prog = min(1, max(0, (t - .3 - k * .35) / 2.6)); x = 80 + prog * 800; s = 1 - prog * .55
        if prog < 1: dancer(d, x, 1520 - prog * 40, 220 * s, arms=True, sway=math.sin(t * 14 + k))
    return toarr(pil)

def sh_cave(t, d_):
    img = np.zeros((H, W, 3), np.float32) + np.array([8, 9, 14], np.float32)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    d.ellipse([140, 520, 940, 1700], fill=(0, 0, 0))
    for k in range(40):
        a = k / 40 * math.pi * 2; d.ellipse([540 + math.cos(a) * 420 - 40, 1110 + math.sin(a) * 610 - 40, 540 + math.cos(a) * 420 + 40, 1110 + math.sin(a) * 610 + 40], fill=(14, 14, 20))
    d.ellipse([170, 560, 910, 1660], fill=(0, 0, 0))
    img = toarr(pil)
    for k, (ex, ey, st) in enumerate([(430, 1050, .3), (660, 1180, .6), (520, 1350, .85), (720, 930, 1.1)]):
        o = ease((t - st) / .2)
        bl = (t * 1.3 + k) % 2.5; o *= 0.05 if bl < .12 else 1
        eyes(img, ex, ey, 11 - k, o)
    add_fog(img, t, .15)
    return zoom(img, 1 + .12 * t / d_, .5, .55)

FIRES = [(260, 1318), (560, 1300), (840, 1322)]
def sh_ruinsfire(t, d_):
    img = night(t, 200 + t * 6, .85, near=False); over(img, RUINS, 220)
    pil = toimg(img); d = ImageDraw.Draw(pil); lit = []
    for j, (x, y) in enumerate(FIRES):
        k = ease((t - .4 - j * .6) / .5)
        if k > 0: flame(d, x, y, 22 * k, t, j); lit.append((x, y, k))
    # dancing shadows on walls
    for j, (x, y, k) in enumerate(lit):
        for s in (-1, 1):
            dancer(d, x + s * 90, y + 10, 120 * k, col=(2, 2, 3), sway=math.sin(t * 6 + j + s))
    img = toarr(pil)
    for j, (x, y, k) in enumerate(lit):
        add_glow(img, x, y - 20, .6 * k * flick(t, j), r=230); embers(img, t, x, y - 30, 10, n=14, rise=200, seed=j, k=k)
    add_fog(img, t, .28)
    return zoom(img, 1 + .05 * t / d_, .5, .65)

PATH = ridges_img([(1500, 30, 40, 21, (6, 7, 12))], w=W * 3)
def sh_arriero(t, d_):
    pan = t * 90
    img = night(t, 240 + pan * .6, .9, near=True)
    add_fog(img, t, .75, (120, 130, 160), speed=40, mask=BAND)
    over(img, PATH, pan % (W * 2))
    pil = toimg(img); d = ImageDraw.Draw(pil)
    step = t * 7
    mule(d, 330, 1530, 200, step=step)
    lp = campesino(d, 620, 1535, 300, step=step, lantern=t * 3)
    img = toarr(pil)
    add_glow(img, lp[0], lp[1], .9, r=200, col=(255, 170, 70)); add_glow(img, lp[0], lp[1], 1.4, r=14, col=(255, 230, 160))
    add_fog(img, t, .3, speed=60)
    return img

def sh_listen(t, d_):
    img = night(t, 400, .8)
    pulse = .5 + .5 * abs(math.sin(t * math.pi * 112 / 60))
    add_glow(img, 760, 1180, .55 * pulse, r=150)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    lp = campesino(d, 330, 1900, 900, lantern=t * 1.5, walk=False)
    img = toarr(pil)
    add_glow(img, lp[0], lp[1], 1.0, r=380, col=(255, 160, 60)); add_glow(img, lp[0], lp[1], 1.6, r=26, col=(255, 230, 160))
    add_fog(img, t, .2)
    return zoom(img, 1 + .1 * ease(t / d_), .7, .6)

def dancers(img, t, cx, cy, rx, ry, hmax, n=9, faces=True, inten=1.0, speed=.4):
    add_glow(img, cx, cy - 40, 1.0 * inten * flick(t, 3), r=int(rx * 1.2))
    pil = toimg(img); d = ImageDraw.Draw(pil); figs = []
    for k in range(n):
        ang = t * speed + k * 2 * math.pi / n; dep = math.sin(ang)
        figs.append((dep, cx + rx * math.cos(ang), cy + ry * dep, hmax * (.72 + .28 * (dep + 1) / 2), k))
    back = [f for f in figs if f[0] < 0]; front = [f for f in figs if f[0] >= 0]
    for dep, x, y, h, k in sorted(back): dancer(d, x, y, h, face=None, sway=math.sin(t * 5 + k))
    flame(d, cx, cy + 10, hmax * .22, t, 4)
    for dep, x, y, h, k in sorted(front):
        dancer(d, x, y, h, face=(150, 140, 128) if faces and dep > .25 else None, sway=math.sin(t * 5 + k))
    img2 = toarr(pil)
    embers(img2, t, cx, cy - hmax * .3, rx * .15, n=30, rise=hmax * 1.6, seed=9, k=inten)
    return img2

def sh_dancefar(t, d_):
    img = night(t, 500, .85, near=False); over(img, RUINS, 360)
    img = dancers(img, t, 560, 1335, 170, 26, 80, faces=False, inten=.6)
    add_fog(img, t, .28)
    return zoom(img, 1 + .25 * ease(t / d_), .52, .68)

def sh_dancenear(t, d_):
    img = night(t, 520, .6)
    img = dancers(img, t + 2, 540, 1500, 380, 80, 330, speed=.6)
    add_fog(img, t, .15, (130, 90, 70))
    return zoom(img, 1.08 - .08 * ease(t / d_), .5, .7)

def sh_faces(t, d_):
    img = np.zeros((H, W, 3), np.float32) + 4
    add_glow(img, 540, 1750, 1.2 * flick(t, 6), r=900)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    for k, (x, y, s) in enumerate([(220, 1250, .8), (860, 1230, .85), (540, 1300, 1.0)]):
        dancer(d, x, y + 900 * s, 1500 * s, face=(150 + 15 * k, 140 + 15 * k, 128 + 15 * k), arms=False)
    img = toarr(pil)
    blit(img, big_text("NINGUNO TENÍA ROSTRO.", 120, color=(235, 230, 220), glow=(0, 0, 0)), 330, ease((t - .1) / .3))
    return zoom(img, 1 + .1 * t / d_, .5, .55)

def sh_turn(t, d_):
    img = night(t, 520, .5)
    add_glow(img, 540, 1500, 1.1 * flick(t, 5), r=560)
    g = ease(t / d_); pil = toimg(img); d = ImageDraw.Draw(pil)
    h = 900 + 700 * g; foot = 1700 + 300 * g
    dancer(d, 540, foot, h, arms=True, sway=0)
    # head turning: pale crescent grows into full blank face
    hr = h * .085; hx, hy = 540, foot - h + hr
    turn = ease((t - .3) / (d_ - .4))
    if turn > 0:
        wdt = hr * .85 * turn
        d.ellipse([hx - wdt, hy - hr * .95, hx + wdt, hy + hr * .95], fill=(int(165 * turn), int(155 * turn), int(142 * turn)))
    return toarr(pil)

def sh_stop(t, d_):
    img = night(t, 520, .18)
    k = 1 - ease((t - .1) / 1.4)
    pil = toimg(img); d = ImageDraw.Draw(pil); c = int(150 * k)
    dancer(d, 540, 2000, 1600, col=(0, 0, 0), face=(c, c, c))
    img = toarr(pil)
    if t < .08: img = img * 0 + 235
    blit(img, big_text("…y la música se detuvo.", 96, F_STORY_I, (235, 230, 220), (0, 0, 0)), 1200, ease((t - .35) / .4))
    return img

def dawn_base(pan):
    img = DAWN_SKY.copy(); over(img, DAWN_M, 300 + pan * .3)
    img[1380:] = img[1380:] * 0 + np.array([46, 47, 54], np.float32) * (1 - .45 * np.linspace(0, 1, H - 1380)[:, None, None])
    return img

BONES = [(np.random.default_rng(5).integers(80, 1000), np.random.default_rng(50 + b).integers(1420, 1700), b) for b in range(14)]
def draw_bone(d, x, y, L, ang, col=(200, 194, 180)):
    dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2 * .5
    d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=col, width=int(L * .16))
    for s in (-1, 1): d.ellipse([x + s * dx - L * .14, y + s * dy - L * .11, x + s * dx + L * .14, y + s * dy + L * .11], fill=col)

def sh_bones(t, d_):
    img = dawn_base(t * 20)
    pil = toimg(img); d = ImageDraw.Draw(pil); r = np.random.default_rng(5)
    for b in range(14):
        x = r.integers(60, 1020) - t * 25; y = r.integers(1440, 1760); L = 40 + (y - 1440) * .25
        draw_bone(d, x, y, L, r.random() * math.pi)
    # skull-like stone
    d.ellipse([600 - t * 25, 1600, 700 - t * 25, 1680], fill=(190, 184, 170)); d.ellipse([620 - t * 25, 1625, 640 - t * 25, 1645], fill=(30, 30, 30)); d.ellipse([660 - t * 25, 1625, 680 - t * 25, 1645], fill=(30, 30, 30))
    img = toarr(pil)
    add_fog(img, t, .4, (210, 210, 215), speed=12)
    return zoom(img, 1.05 + .05 * t / d_, .5, .8)

def sh_steps(t, d_):
    # high angle ground
    img = np.zeros((H, W, 3), np.float32) + np.array([58, 58, 64], np.float32)
    n_ = gaussian_filter(np.random.default_rng(3).random((H // 8, W // 8)), 2)
    img *= (0.8 + 0.4 * toarr(toimg(n_ / n_.max() * 255).resize((W, H)))[..., None] / 255)
    pil = toimg(img); d = ImageDraw.Draw(pil)
    nsteps = int(min(1, t / (d_ * .8)) * 44)
    for k in range(nsteps):
        th = k * .27; rad = 450 - k * 4.2
        x = 540 + rad * math.cos(th); y = 1050 + rad * math.sin(th)
        side = 1 if k % 2 else -1; nx, ny = -math.sin(th), math.cos(th)
        x += side * 18 * nx; y += side * 18 * ny
        ang = math.degrees(th) + 90
        fp = Image.new("RGBA", (40, 70), (0, 0, 0, 0)); fd = ImageDraw.Draw(fp)
        fd.ellipse([6, 16, 34, 68], fill=(22, 22, 25, 255)); fd.ellipse([9, 0, 31, 22], fill=(22, 22, 25, 255))
        fp = fp.rotate(-ang, expand=True); pil.paste(fp, (int(x - fp.width / 2), int(y - fp.height / 2)), fp)
    for b in range(5): draw_bone(d, 200 + b * 170, 1600 + (b % 2) * 90, 60, b)
    img = toarr(pil)
    add_fog(img, t, .3, (220, 220, 225), speed=10, mask=np.ones((H, W, 1), np.float32) * .6)
    return zoom(img, 1.15 - .15 * ease(t / d_), .5, .5)

def sh_cta(t, d_):
    img = night(t, 600, .45)
    add_fog(img, t, .22)
    bl = (t % 2.2) < .12
    eyes(img, 540, 620, 12, (0.05 if bl else 1) * ease((t - .3) / .4))
    blit(img, big_text("SÍGUEME PARA LA PARTE 2", 70, F_BIG, (236, 230, 220), (0, 0, 0)), 1500, ease((t - 2.0) / .4))
    return img

SHOTS = {"hook": sh_hook, "nosubas": sh_nosubas, "abuelo": sh_abuelo, "title": sh_title, "village": sh_village, "sunrise": sh_sunrise,
         "cave": sh_cave, "ruinsfire": sh_ruinsfire, "arriero": sh_arriero, "listen": sh_listen, "dancefar": sh_dancefar,
         "dancenear": sh_dancenear, "faces": sh_faces, "turn": sh_turn, "stop": sh_stop, "bones": sh_bones, "steps": sh_steps, "cta": sh_cta}
NOCAP = {"nosubas", "title", "faces", "stop"}
CAPY = {"turn": 1480, "steps": 1620, "cta": 1050, "sunrise": 560, "cave": 1760}
