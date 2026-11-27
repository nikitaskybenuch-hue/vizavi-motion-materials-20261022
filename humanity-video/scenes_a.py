"""Scenes 1-3: Hook, Origins & Fire, Language/Myth/Memory."""
import math
import numpy as np
import skia
from engine import *

# ======================================================================
# shared helpers
# ======================================================================
def vgrad(c, y0, y1, stops, x0=-200, x1=W + 200):
    cols = [col(s[1], s[2] if len(s) > 2 else 1) for s in stops]
    pos = [s[0] for s in stops]
    sh = skia.GradientShader.MakeLinear([(0, y0), (0, y1)], cols, pos)
    c.drawRect(skia.Rect(x0, y0, x1, y1), skia.Paint(Shader=sh))

def fill_path(c, pts, color, a=1.0, add=False, closed=True):
    path = skia.Path()
    path.moveTo(*pts[0])
    for q in pts[1:]:
        path.lineTo(*q)
    if closed:
        path.close()
    c.drawPath(path, paint(color, a, add=add))

def points(c, pts, color, a, size, add=True):
    if not pts:
        return
    p = paint(color, a, w=size, add=add)
    c.drawPoints(skia.Canvas.kPoints_PointMode, [skia.Point(x, y) for x, y in pts], p)

def blur_paint(color, a, w, sigma, add=True):
    p = paint(color, a, w=w, add=add)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sigma))
    return p

# ======================================================================
# SCENE 1  -  HOOK  (0-2 s)
# ======================================================================
_COS = None
def _cosmos():
    global _COS
    if _COS:
        return _COS
    g = rng(11)
    layers = []
    for k in range(5):
        R = 1500 * 6 ** k
        n = 84
        pts = []
        for _ in range(n):
            r = R * (0.17 + 0.83 * math.sqrt(g.uniform()))
            th = g.uniform(0, 2 * math.pi)
            pts.append((r * math.cos(th), r * math.sin(th), g.uniform(.5, 1.5), int(g.choice(3, p=[.62, .26, .12]))))
        edges = set()
        for i, a in enumerate(pts):
            d = sorted(range(n), key=lambda j: (pts[j][0] - a[0]) ** 2 + (pts[j][1] - a[1]) ** 2)[1:4]
            for j in d[:2 + (i % 2)]:
                edges.add((min(i, j), max(i, j)))
        layers.append((R, pts, sorted(edges)))
    st = rng(5)
    stars = [(st.uniform(0, W), st.uniform(0, H), st.uniform(.5, 1.7), st.uniform(0, 6.28)) for _ in range(160)]
    streak = [(st.uniform(0, 6.283), st.uniform(.12, 1.0)) for _ in range(80)]
    _COS = (layers, stars, streak)
    return _COS

def hook_zoom(t):
    z = math.exp(-math.log(240) * ease_out_expo(t / 1.7))
    if t > 1.7:
        z *= math.exp(-0.10 * (t - 1.7))
    return z

def draw_eye(c, z=1.0, build=1.0, a=1.0, t=0.0, spin=0.0):
    """The recurring motif: an eye / spark. Pupil is a hot glow; iris ring made of ticks."""
    if a <= 0.003:
        return
    sw = clamp(2.6 * z ** 0.38, 1.0, 2.6)     # on-screen stroke width
    wl = sw / z
    c.save()
    c.translate(CX, CY)
    c.scale(z, z)
    # almond outline (grows outward from the centre)
    n = 60
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        x = lerp(-300, 300, u)
        y = -4 * (u - u * u) * 190 * .5 * 2 * .5   # quadratic: peak ~ -95
        top.append((x, -(1 - (2 * u - 1) ** 2) * 98))
        bot.append((x, (1 - (2 * u - 1) ** 2) * 98))
    lo, hi = int((.5 - .5 * build) * n), int((.5 + .5 * build) * n)
    for pts in (top, bot):
        seg = pts[lo:hi + 1]
        poly(c, seg, WARM, a * .8, wl)
        poly(c, seg, AMBER, a * .35, wl * 3.2)
    # iris
    if build > 0.25:
        ib = smooth(.25, .85, build)
        c.drawCircle(0, 0, 82, paint(AMBER, a * .85 * ib, w=wl * 1.1, add=True))
        c.drawCircle(0, 0, 40, paint(GOLD, a * .5 * ib, w=wl * .9, add=True))
        for i in range(64):
            ang = spin + i * math.tau / 64
            r0, r1 = (46, 78) if i % 2 == 0 else (60, 78)
            r1 = lerp(r0, r1, ib)
            line(c, math.cos(ang) * r0, math.sin(ang) * r0, math.cos(ang) * r1, math.sin(ang) * r1,
                 GOLD, a * .55 * ib, wl * .8)
    c.restore()
    # pupil spark (screen-space so it never vanishes)
    pr = max(150 * z, 34)
    pb = lerp(0.6, 1.0, smooth(0, .6, build))
    glow(c, CX, CY, pr * 1.6, AMBER, a * .65 * pb, core=.25)
    glow(c, CX, CY, pr * .75, GOLD, a * .9, core=.7)
    glow(c, CX, CY, max(pr * .28, 9), (255, 255, 255), a, core=1)

def scene1(c, t, title=True):
    layers, stars, streaks = _cosmos()
    z = hook_zoom(t)
    zn = hook_zoom(t + 0.02)
    vel = (math.log(z) - math.log(zn)) / 0.02       # ln-zoom per second
    # background stars (come alive as we pull back)
    sa = smooth(.05, 1.0, t)
    for (x, y, s, ph) in stars:
        dot(c, x, y, s, ICE, sa * (.25 + .3 * math.sin(t * 3 + ph)))
    # radial speed streaks
    sk = clamp(vel / 5.0, 0, 1) * smooth(0, .1, t)
    if sk > 0.01:
        for (ang, r0) in streaks:
            rr = 140 + r0 * 900
            ln = rr * clamp(vel * 0.05, 0.05, 1.5)
            ca, sa_ = math.cos(ang), math.sin(ang)
            line(c, CX + ca * rr, CY + sa_ * rr, CX + ca * (rr + ln), CY + sa_ * (rr + ln),
                 mix(AMBER, ICE, r0), sk * .5 * r0, 1.6)
    # constellation layers
    for k, (R, pts, edges) in enumerate(layers):
        zr = z * R
        la = smooth(1500, 900, zr) * smooth(40, 220, zr)
        if la < 0.01:
            continue
        sc = [(CX + p[0] * z, CY + p[1] * z) for p in pts]
        for i, j in edges:
            (x1, y1), (x2, y2) = sc[i], sc[j]
            if max(x1, x2) < -50 or min(x1, x2) > W + 50 or max(y1, y2) < -50 or min(y1, y2) > H + 50:
                continue
            line(c, x1, y1, x2, y2, ICE, la * .22, 1.3)
        for (x, y), p in zip(sc, pts):
            if -60 < x < W + 60 and -60 < y < H + 60:
                rs = (1.8 + 0.0042 * zr) * p[2]
                cc = (CYAN, AMBER, VIOLET)[p[3]]
                glow(c, x, y, rs * 6, cc, la * .45)
                dot(c, x, y, rs * .8, WARM, la)
    draw_eye(c, z, 1.0, 1.0, t, spin=t * 0.0)
    # title slam
    if title and t > 0.8:
        kinetic(c, [("HUMANITY", WARM)], CX, 1250, 118, t, .85, 1.75, "InterDisplay-ExtraLight",
                tracking=26, stagger=.045, rise=40, fade_out=.3, add=False)
        a2 = smooth(1.15, 1.35, t) * (1 - smooth(1.75, 2.05, t))
        text(c, "THE STORY OF US", CX, 1318, 24, AMBER, a2, "mono", 12)

# ======================================================================
# SCENE 2  -  ORIGINS & FIRE  (local 0-12 s)
# ======================================================================
FIRE_X, FIRE_Y = 540, 1310

def _ridge(seed, base, amp, step=24, freq=.009):
    return [(x, base - amp * (.5 + .5 * vnoise(x * freq, seed)) - amp * .3 * vnoise(x * freq * 3.1, seed + 3))
            for x in range(-120, W + 140, step)]

_RIDGES = None
_STARS2 = None
_EMB = None
_ART = None

def _init2():
    global _RIDGES, _STARS2, _EMB, _ART
    if _RIDGES:
        return
    _RIDGES = [(_ridge(1, 1150, 120), (13, 14, 26), .55), (_ridge(4, 1215, 90), (9, 9, 17), .75),
               (_ridge(8, 1275, 60, freq=.014), (5, 5, 9), .95)]
    g = rng(21)
    _STARS2 = [(g.uniform(-100, W + 100), g.uniform(-2600, 1050), g.uniform(.6, 1.9), g.uniform(0, 6.28)) for _ in range(380)]
    n = 240
    e = np.sort(g.uniform(.6, 11.4, n)) ** 1.0
    _EMB = dict(
        e=e, life=g.uniform(4.0, 8.0, n), vy=g.uniform(150, 330, n), x0=g.normal(FIRE_X, 34, n),
        amp=g.uniform(18, 95, n), w=g.uniform(.5, 1.6, n), ph=g.uniform(0, 6.28, n), sz=g.uniform(1.3, 3.8, n),
        drift=g.normal(0, 14, n))
    _ART = _build_art()

# ---------------- cave art
def _bison():
    P = [(4, 38), (8, 33), (14, 29), (20, 26), (24, 18), (32, 10), (44, 8), (56, 11), (68, 16), (80, 20), (88, 24),
         (92, 30), (91, 38), (88, 44), (86, 56), (84, 60), (80, 60), (79, 48), (76, 44), (70, 45), (62, 46), (56, 47),
         (52, 58), (48, 60), (44, 60), (44, 48), (40, 45), (36, 44), (32, 50), (30, 58), (26, 60), (22, 60), (23, 48),
         (20, 42), (15, 44), (10, 44), (5, 42), (4, 38)]
    return catmull(P, 5)

def _hand_segments(scale=1.0):
    # (x1,y1,x2,y2,radius) skeleton of a stencil hand, palm at origin, fingers up
    s = scale
    segs = [(0, 20, 0, 55, 34), (0, 0, 0, 30, 36)]
    for ang, ln, r in [(-1.05, 52, 11), (-.5, 78, 10), (0, 88, 10), (.42, 80, 10), (.78, 58, 9)]:
        pass
    fingers = [(-30, -10, -62, -52, 11), (-18, -26, -28, -90, 10), (0, -30, 2, -100, 10), (18, -26, 30, -88, 10),
               (30, -8, 62, -50, 9)]
    thumb = [(-34, 18, -78, 4, 12)]
    out = []
    for a in segs + fingers + thumb:
        out.append(tuple(v * s for v in a))
    return out

def _dist_seg(px, py, s):
    x1, y1, x2, y2, r = s
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    u = clamp(((px - x1) * dx + (py - y1) * dy) / L) if L else 0
    return math.hypot(px - (x1 + u * dx), py - (y1 + u * dy)) - r

def _hand_spray(cx, cy, scale, mirror, g, n=520):
    segs = _hand_segments(scale)
    pts = []
    tries = 0
    while len(pts) < n and tries < 20000:
        tries += 1
        px, py = g.uniform(-170, 170) * scale, g.uniform(-190, 140) * scale
        d = min(_dist_seg(px, py, s) for s in segs)
        if 3 < d < 30 * scale and g.uniform() < math.exp(-d / (14 * scale)):
            pts.append((cx + (-px if mirror else px), cy + py))
    return pts

def _spiral(cx, cy, r, turns=3.2, n=140):
    return [(cx + r * (i / n) * math.cos(turns * math.tau * i / n), cy + r * (i / n) * math.sin(turns * math.tau * i / n))
            for i in range(n + 1)]

def _zigzag(x, y, w, h, n):
    return [(x + w * i / n, y + (h if i % 2 else 0)) for i in range(n + 1)]

def _build_art():
    g = rng(33)
    art = {"strokes": [], "sprays": [], "dots": []}
    # bison (world coords)
    bis = [(540 - 300 + p[0] * 6.0, -820 + p[1] * 6.0 - 180) for p in _bison()]
    art["strokes"].append((bis, 8.6, 3.2, 6.0))
    hump = [(540 - 300 + (44 + k) * 6, -820 - 180 + (8 + 4 * math.sin(k * .25)) * 6 + 40) for k in range(0, 36, 3)]
    art["strokes"].append((catmull([(540 - 300 + x * 6, -820 - 180 + y * 6) for x, y in [(30, 30), (45, 24), (60, 26), (74, 32)]], 6), 10.2, 1.6, 4.0))
    horn = [(540 - 300 + x * 6, -820 - 180 + y * 6) for x, y in [(18, 28), (14, 20), (17, 15), (22, 14)]]
    art["strokes"].append((catmull(horn, 6), 10.2, 1.2, 5.0))
    art["strokes"].append((_spiral(210, -1330, 78), 9.2, 2.4, 4.0))
    art["strokes"].append((_spiral(880, -440, 62, 2.6), 10.0, 2.0, 4.0))
    art["strokes"].append((_zigzag(110, -480, 360, 36, 11), 9.9, 1.8, 4.0))
    art["strokes"].append((_zigzag(620, -1400, 360, 36, 11), 9.5, 1.8, 4.0))
    # sun with rays
    sun = [(540 + 62 * math.cos(a), -1300 + 62 * math.sin(a)) for a in np.linspace(0, math.tau, 40)]
    art["strokes"].append((sun, 8.8, 1.6, 4.0))
    for i in range(14):
        a = i * math.tau / 14
        art["strokes"].append(([(540 + 84 * math.cos(a), -1300 + 84 * math.sin(a)),
                                (540 + 132 * math.cos(a), -1300 + 132 * math.sin(a))], 9.2 + i * .03, .5, 3.4))
    art["sprays"].append((_hand_spray(190, -1000, 1.0, False, g), 8.4, 2.2))
    art["sprays"].append((_hand_spray(880, -1020, .9, True, g), 9.4, 2.2))
    art["sprays"].append((_hand_spray(210, -690, .75, False, g), 10.3, 2.0))
    art["sprays"].append((_hand_spray(850, -740, .7, True, g), 10.6, 2.0))
    # rows of dots
    for (x, y, n) in [(160, -1190, 9), (520, -1560, 9), (140, -330, 8)]:
        art["dots"].append(([(x + i * 44, y + 8 * math.sin(i)) for i in range(n)], 8.6 + (x % 7) * .1, 2.0))
    return art

def _draw_art(c, t):
    art = _ART
    ochre = (255, 150, 60)
    for pts, t0, dur, w in art["strokes"]:
        p = smooth(t0, t0 + dur, t)
        if p <= 0:
            continue
        seg = trim_poly(pts, p)
        poly(c, seg, ochre, .85, w)
        poly(c, seg, EMBER, .25, w * 3.4)
        if p < 1 and len(seg) > 1:
            glow(c, seg[-1][0], seg[-1][1], 46, GOLD, .9, core=.5)
    for pts, t0, dur in art["sprays"]:
        p = smooth(t0, t0 + dur, t)
        k = int(len(pts) * p)
        points(c, pts[:k], ochre, .75, 4.6)
        points(c, pts[:k], EMBER, .16, 12)
    for pts, t0, dur in art["dots"]:
        p = smooth(t0, t0 + dur, t)
        k = int(len(pts) * p + .001)
        points(c, pts[:k], ochre, .9, 10)
        points(c, pts[:k], EMBER, .18, 26)

# ---------------- people
def limb(c, x, y, a1, l1, a2, l2, w, color, a=1.0, add=False):
    """Two-segment limb; angles measured from straight down, positive = forward (screen +x)."""
    kx, ky = x + math.sin(a1) * l1, y + math.cos(a1) * l1
    ex, ey = kx + math.sin(a2) * l2, ky + math.cos(a2) * l2
    path = skia.Path()
    path.moveTo(x, y); path.lineTo(kx, ky); path.lineTo(ex, ey)
    c.drawPath(path, paint(color, a, w=w, add=add))
    return ex, ey

def figure(c, x, y, h, facing=1, walk=0.0, sit=0.0, raise_=0.0, ph=0.0, color=(3, 3, 6), a=1.0, add=False,
           extra_w=0.0, hold=0.0):
    """Stylised silhouette. (x, y) = ground contact. facing=+1 -> looks right."""
    f = facing
    sw = math.sin(ph) * walk
    bob = abs(math.cos(ph)) * h * .018 * walk
    hip_y = y - h * (.52 - .31 * sit) - bob
    lean = (.07 + .05 * walk) * f
    sh_x = x + math.sin(lean) * h * .30
    sh_y = hip_y - math.cos(lean) * h * .30
    lw = h * .085 + extra_w
    # legs
    for s_ in (1, -1):
        th = lerp(s_ * .55 * sw * f, 1.35 * f, sit)
        sh2 = lerp(-max(0, s_ * sw) * .75 * f * -1 + (-.3 * f * max(0, -s_ * sw)), 0.0, sit)
        limb(c, x, hip_y, th, h * .25, sh2, h * .26, lw, color, a, add)
    # torso
    c.drawLine(x, hip_y, sh_x, sh_y, paint(color, a, w=h * .17 + extra_w, add=add))
    # head
    hx, hy = sh_x + math.sin(lean) * h * .075, sh_y - h * .105
    c.drawCircle(hx, hy, h * .068 + extra_w * .5, paint(color, a, add=add))
    # arms
    aw = h * .05 + extra_w * .6
    for s_ in (1, -1):
        swing = -s_ * sw * .6 * f
        base = lerp(swing, 1.0 * f, sit * .85)
        up = raise_ * (2.7 + .35 * math.sin(ph * 2 + s_)) * f
        ang = lerp(base, up, raise_)
        fore = lerp(base * .6 + .25 * f, up * 1.02, raise_)
        if hold > 0 and s_ == 1:
            ang, fore = 2.2 * f * hold + base * (1 - hold), 1.6 * f * hold + fore * (1 - hold)
        limb(c, sh_x, sh_y + h * .01, ang, h * .17, fore, h * .16, aw, color, a, add)

_FIG = [
    # x_target, ground y, height, facing, start_x, arrive_t, sit_t, raise?
    dict(x=330, y=1385, h=330, f=1, sx=-140, ta=3.0, ts=4.6, r=0),
    dict(x=760, y=1392, h=335, f=-1, sx=1230, ta=3.4, ts=5.0, r=0),
    dict(x=190, y=1470, h=400, f=1, sx=-200, ta=4.2, ts=99, r=1),
    dict(x=905, y=1465, h=395, f=-1, sx=1300, ta=4.6, ts=99, r=1),
    dict(x=430, y=1338, h=250, f=1, sx=-120, ta=5.2, ts=6.2, r=0),
    dict(x=655, y=1340, h=255, f=-1, sx=1200, ta=5.5, ts=99, r=1),
    dict(x=620, y=1500, h=205, f=-1, sx=1250, ta=6.0, ts=6.9, r=0),
]

def _fig_state(F, t, i):
    d = max(.001, F["ta"] - (F["ta"] - 2.6) )
    t0 = F["ta"] - 2.4
    u = clamp((t - t0) / 2.4)
    uu = ease_out_cubic(u)
    x = lerp(F["sx"], F["x"], uu)
    walking = 1.0 if 0 < u < 1 else 0.0
    walk = walking * (1 - smooth(.86, 1.0, u))
    sit = smooth(F["ts"], F["ts"] + 1.0, t) if F["ts"] < 90 else 0.0
    if u < 1 and u > 0:
        walk = 1 - smooth(.8, 1.0, u)
    ph = t * 7.0 + i
    rs = 0.0
    if F["r"]:
        # cheer / reach to the sky in waves once settled and again at the climax
        rs = smooth(6.8, 7.6, t) * (.5 + .5 * math.sin(t * 1.4 + i)) * (1 - smooth(10.6, 11.6, t)) + 0
        rs = clamp(rs * 1.25)
    return x, walk, sit, rs, ph

def scene2(c, t):
    _init2()
    fl = .86 + .10 * vnoise(t * 8.0) + .06 * math.sin(t * 21.0 + 1.0)
    grow = ease_out_cubic((t - 0.1) / 2.6)
    fl *= (.35 + .65 * grow)
    zoom = lerp(1.55, 1.0, ease_io(t / 5.6))
    zoom = lerp(zoom, .84, ease_io((t - 7.4) / 4.4))
    py = 1500 * ease_io((t - 7.2) / 4.6)
    py_star = py * .55

    # ---- sky + stars (parallax)
    with cam(c, zoom, 0, 0, py_star, CX, 1250):
        vgrad(c, -2800, 1260, [(0, (4, 5, 12)), (.62, (8, 9, 20)), (.86, (20, 14, 22)), (1, (46, 22, 20))])
        for (x, y, s, ph) in _STARS2:
            al = .35 + .35 * math.sin(t * 2.2 + ph)
            dot(c, x, y, s, ICE if s < 1.4 else GOLD, al * (1 - .35 * (fl > 1)))
    # ---- world
    with cam(c, zoom, 0, 0, py, CX, 1250):
        for pts, colr, dark in _RIDGES:
            fill_path(c, [(-200, 1600)] + pts + [(W + 200, 1600)], colr, 1)
            # warm rim from the fire
            poly(c, pts, (255, 120, 50), (1 - dark) * .25 * fl * grow, 2.0, add=True)
        vgrad(c, 1290, 2500, [(0, (11, 8, 8)), (.15, (6, 5, 6)), (1, (2, 2, 3))])
        # fire light on the ground and the air
        c.save(); c.translate(FIRE_X, 1345); c.scale(1, .32)
        glow(c, 0, 0, 760 * grow + 40, AMBER, .55 * fl, core=.1)
        c.restore()
        glow(c, FIRE_X, 1210, 880 * (.3 + .7 * grow), EMBER, .42 * fl)
        # figures behind the fire
        order = sorted(range(len(_FIG)), key=lambda i: _FIG[i]["y"])
        def draw_fig(i):
            F = _FIG[i]
            x, walk, sit, rs, ph = _fig_state(F, t, i)
            if x < -300 or x > W + 300:
                return
            d = (FIRE_X - x)
            # lit rim (warm copy nudged toward the fire), then the dark silhouette
            nudge = (3.5 if d > 0 else -3.5)
            figure(c, x + nudge, F["y"], F["h"], F["f"], walk, sit, rs, ph, color=(255, 140, 55),
                   a=.8 * fl * grow, add=True, hold=0)
            figure(c, x, F["y"], F["h"], F["f"], walk, sit, rs, ph, color=(4, 3, 6), a=1.0, hold=0)
        for i in order:
            if _FIG[i]["y"] < 1345:
                draw_fig(i)
        # logs
        for sgn in (-1, 1):
            c.drawLine(FIRE_X - 88 * sgn, 1336, FIRE_X + 78 * sgn, 1306, paint((18, 10, 8), 1, w=26))
            c.drawLine(FIRE_X - 88 * sgn, 1336, FIRE_X + 78 * sgn, 1306, paint(EMBER, .35 * fl * grow, w=5, add=True))
        # flames
        g = rng(77)
        for i in range(17):
            u = (i / 16) * 2 - 1
            hbase = 330 * grow * (.45 + .55 * (1 - abs(u) ** 1.6))
            ph = i * 1.7
            hh = hbase * (.78 + .26 * vnoise(t * 7.0 + ph, i))
            sway = 30 * vnoise(t * 3.3 + ph * .7, i + 5) * (hh / 330)
            xx = FIRE_X + u * 78 * grow
            for lay, (colr, al, sc_) in enumerate([(EMBER, .20, 1.0), (AMBER, .24, .72), (GOLD, .26, .46), (WARM, .16, .24)]):
                h2 = hh * sc_ * (1 + .1 * math.sin(t * 17 + ph + lay))
                wb = (42 - lay * 7) * (.4 + .6 * grow)
                path = skia.Path()
                y0 = 1322
                path.moveTo(xx - wb, y0)
                path.quadTo(xx - wb * .55 + sway * .4, y0 - h2 * .55, xx + sway * 1.3, y0 - h2)
                path.quadTo(xx + wb * .55 + sway * .4, y0 - h2 * .55, xx + wb, y0)
                path.close()
                c.drawPath(path, paint(colr, al * fl, add=True))
        glow(c, FIRE_X, 1290, 170 * grow + 20, GOLD, .45 * fl, core=.2)
        for i in order:
            if _FIG[i]["y"] >= 1345:
                draw_fig(i)
        # cave-art strokes (drawn on the night sky as embers pass)
        _draw_art(c, t)
        # embers + trails
        E = _EMB
        trail = lerp(.10, 2.0, smooth(6.4, 10.6, t))
        for k in range(len(E["e"])):
            age = t - E["e"][k]
            if age < 0 or age > E["life"][k]:
                continue
            life = E["life"][k]
            fade = smooth(0, .25, age) * (1 - smooth(life * .55, life, age))
            nseg = 10
            prev = None
            for j in range(nseg + 1):
                ag = age - j * trail / nseg
                if ag < 0:
                    break
                spread = 1 + ag * .22
                x = E["x0"][k] + E["drift"][k] * ag + E["amp"][k] * math.sin(E["w"][k] * ag + E["ph"][k]) * smooth(0, 1.5, ag) * spread
                y = 1280 - E["vy"][k] * ag - 9 * ag * ag
                if prev is not None:
                    col_ = mix(WARM, EMBER, clamp(ag / life * 1.4))
                    line(c, prev[0], prev[1], x, y, col_, fade * (1 - j / nseg) * .75, E["sz"][k] * (1 - .6 * j / nseg) + .4)
                else:
                    glow(c, x, y, E["sz"][k] * 5, AMBER, fade * .6)
                    dot(c, x, y, E["sz"][k] * .9, WARM, fade)
                prev = (x, y)
    # ---- typography
    label(c, "01", "ORIGINS", t, 1.0, 11.2)
    kinetic(c, [("We gathered around the ", WARM), ("fire", AMBER), (".", WARM)], CX, 1790, 60, t, 2.9, 6.4)
    kinetic(c, [("It became ", WARM), ("our first memory", AMBER), (".", WARM)], CX, 1790, 60, t, 7.7, 11.5)

# ======================================================================
# SCENE 3  -  LANGUAGE, MYTH & MEMORY (local 0-14 s)
# ======================================================================
def _glyphs():
    G = []
    def circ(r, n=28, cx=0, cy=0, a0=0, a1=math.tau):
        return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    # 0 sun
    G.append([circ(.32)] + [[(.42 * math.cos(a), .42 * math.sin(a)), (.78 * math.cos(a), .78 * math.sin(a))] for a in np.linspace(0, math.tau, 9)[:-1]])
    # 1 wave
    G.append([[(x, .22 * math.sin(x * 4.2) + dy) for x in np.linspace(-.8, .8, 30)] for dy in (-.4, 0, .4)])
    # 2 person
    G.append([circ(.16, 16, 0, -.62), [(0, -.46), (0, .22)], [(-.5, -.22), (0, -.3), (.5, -.22)], [(0, .22), (-.3, .8)], [(0, .22), (.3, .8)]])
    # 3 spiral
    G.append([[(.8 * i / 90 * math.cos(3.4 * math.tau * i / 90), .8 * i / 90 * math.sin(3.4 * math.tau * i / 90)) for i in range(91)]])
    # 4 moon
    G.append([circ(.62, 30, 0, 0, .9, 2 * math.pi - .9 + .0), circ(.46, 24, .18, 0, 1.0, math.tau - 1.0)])
    # 5 mountains
    G.append([[(-.85, .55), (-.45, -.35), (-.15, .15), (.2, -.6), (.85, .55)], [(-.85, .55), (.85, .55)]])
    # 6 eye
    G.append([[(-.8 + 1.6 * u, -(1 - (2 * u - 1) ** 2) * .38) for u in np.linspace(0, 1, 24)],
              [(-.8 + 1.6 * u, (1 - (2 * u - 1) ** 2) * .38) for u in np.linspace(0, 1, 24)], circ(.17, 14)])
    # 7 hand
    G.append([[(-.28, .7), (-.3, .1), (-.5, -.25)], [(-.1, .1), (-.14, -.6)], [(.06, .1), (.06, -.7)], [(.22, .1), (.26, -.6)], [(.32, .15), (.55, -.2)], [(-.28, .7), (.32, .7), (.32, .15)]])
    # 8 star
    G.append([[(.8 * math.cos(a), .8 * math.sin(a)), (-.8 * math.cos(a), -.8 * math.sin(a))] for a in np.linspace(0, math.pi, 5)[:-1]] + [circ(.2, 12)])
    # 9 animal
    G.append([[(-.7, -.05), (-.4, -.3), (.25, -.3), (.55, -.1), (.7, -.35), (.78, -.1), (.55, .05), (.4, .1), (.4, .6), (.25, .6), (.2, .15), (-.25, .15), (-.3, .6), (-.45, .6), (-.5, .05), (-.7, -.05)]])
    # 10 tree
    G.append([[(0, .8), (0, -.5)], [(0, .2), (-.5, -.2)], [(0, -.05), (.5, -.4)], [(0, -.3), (-.3, -.7)], [(0, -.5), (.2, -.8)]])
    # 11 river/zigzag
    G.append([[(-.85 + i * .34, (-.3 if i % 2 else .3) + dy) for i in range(6)] for dy in (-.35, .35)])
    return G
_GLYPHS = _glyphs()
_GORDER = [0, 2, 1, 6, 3, 9, 7, 4, 10, 5, 8, 11, 6, 0, 3, 9, 2, 8]

def vox(c, t):
    e = clamp(.30 + .70 * abs(math.sin(t * 2.3)) * (.55 + .45 * math.sin(t * .9 + 1.0)) ** 2 + .12 * vnoise(t * 6))
    e = clamp(e * smooth(0, .3, t))
    cy = 960
    # ripples
    for n in range(7):
        age = ((t * .7 + n / 7) % 1.0)
        r = 40 + age * 840
        c.drawCircle(540, cy, r, paint(AMBER, (1 - age) ** 1.6 * .32 * smooth(0, .5, t), w=2.0, add=True))
    # waveforms
    for j in range(6):
        pts = []
        for i in range(0, 91):
            x = 60 + i * (W - 120) / 90
            u = i / 90
            wn = math.sin(math.pi * u) ** 2
            y = cy + (150 - j * 18) * e * wn * math.sin(u * math.tau * (2.0 + j * .55) + t * (3.0 + j * 1.3) + j * 1.1)
            pts.append((x, y))
        colr = mix(GOLD, AMBER, j / 5)
        poly(c, pts, colr, .85 - j * .1, 3.4 - j * .4)
        if j < 2:
            poly(c, pts, colr, .22, 12)
    # bars
    nb = 41
    for i in range(nb):
        x = 90 + i * (W - 180) / (nb - 1)
        prof = math.exp(-((i - 20) / 10.0) ** 2) + .25
        hgt = 14 + 330 * e * prof * (.45 + .55 * abs(vnoise(t * 5.5 + i * .55, i)))
        colr = mix(AMBER, GOLD, clamp(hgt / 300))
        c.drawLine(x, cy - hgt, x, cy + hgt, paint(colr, .8, w=8, add=True))
        c.drawLine(x, cy - hgt, x, cy + hgt, paint(EMBER, .12, w=22, add=True))
    glow(c, 540, cy, 160, GOLD, .55 * e, core=.5)

def stone(c, t):
    # t relative to beat start
    p = ease_out_cubic(t / 1.1)
    sy = (1 - p) * 520
    rot = (1 - p) * 5
    zoom = lerp(.92, 1.22, ease_io(t / 4.2))
    with cam(c, zoom, 0, 0, -120 * smooth(1, 4.2, t), CX, 900):
        c.save(); c.translate(540, 990 + sy); c.rotate(rot)
        x0, y0, w, h = -390, -600, 780, 1200
        rr = skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), 36, 36)
        # slab body
        sh = skia.GradientShader.MakeLinear([(0, y0), (0, y0 + h)], [col((52, 44, 40)), col((26, 22, 22))], [0, 1])
        c.drawRRect(rr, skia.Paint(AntiAlias=True, Shader=sh))
        c.drawRRect(rr, blur_paint(AMBER, .45, 16, 16))
        c.drawRRect(rr, paint(GOLD, .55, w=2.5, add=True))
        # speckle texture
        g = rng(3)
        sp = [(g.uniform(x0 + 20, x0 + w - 20), g.uniform(y0 + 20, y0 + h - 20)) for _ in range(160)]
        points(c, sp, (120, 105, 95), .22, 3.0, add=False)
        # glyphs
        cols_, rows_ = 3, 6
        cw, ch = 220, 170
        for i, gi in enumerate(_GORDER):
            r, k = divmod(i, cols_)
            gx = x0 + w / 2 + (k - 1) * cw
            gy = y0 + 130 + r * (ch + 22) + 60
            ts = .9 + i * .20
            pr = smooth(ts, ts + .55, t)
            if pr <= 0:
                continue
            for pl in _GLYPHS[gi]:
                pts = [(gx + q[0] * 70, gy + q[1] * 70) for q in pl]
                seg = trim_poly(pts, pr)
                poly(c, seg, (6, 4, 4), .55, 7, add=False)
                poly(c, seg, GOLD, .9, 3.6)
                poly(c, seg, AMBER, .22, 12)
            if 0 < pr < 1:
                # chisel spark
                q = trim_poly([(gx + v[0] * 70, gy + v[1] * 70) for v in _GLYPHS[gi][0]], pr)[-1]
                glow(c, q[0], q[1], 60, WARM, .9, core=.6)
        c.restore()

_SC = None
def scroll(c, t):
    global _SC
    if _SC is None:
        g = rng(41)
        rows = []
        for r in range(17):
            segs = []
            x = -250
            while x < 230:
                ln = g.uniform(40, 120)
                segs.append((x, min(x + ln, 250)))
                x += ln + g.uniform(18, 30)
            rows.append(segs)
        _SC = rows
    rows = _SC
    p = ease_io(t / 1.8)
    zoom = lerp(.95, 1.1, ease_io(t / 3.4))
    top = 430
    hh = 1050 * p
    with cam(c, zoom, 0, 0, 0, CX, 960):
        # drifting side scrolls (depth)
        for sx, sy_, rot, sc_ in [(-80, 760, -9, .5), (1130, 1180, 8, .5)]:
            c.save(); c.translate(sx + (math.sin(t * .6) * 14), sy_); c.rotate(rot); c.scale(sc_, sc_)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-200, -330, 200, 330), 14, 14), paint((44, 32, 24), .55))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-200, -330, 200, 330), 14, 14), paint(AMBER, .2, w=2, add=True))
            c.restore()
        # parchment
        bx0, bx1 = 540 - 320, 540 + 320
        sh = skia.GradientShader.MakeLinear([(bx0, 0), (bx1, 0)], [col((70, 50, 34)), col((104, 76, 50)), col((70, 50, 34))], [0, .5, 1])
        body = skia.Rect(bx0, top, bx1, top + hh)
        c.drawRect(body, skia.Paint(Shader=sh, Alpha=235))
        c.drawRect(body, blur_paint(AMBER, .25, 10, 10))
        c.drawRect(body, paint(GOLD, .5, w=2, add=True))
        # border ornament
        if hh > 120:
            c.drawRect(skia.Rect(bx0 + 26, top + 40, bx1 - 26, top + hh - 40), paint(GOLD, .28, w=1.5, add=True))
        # writing
        for r, segs in enumerate(rows):
            yy = top + 100 + r * 54
            if yy > top + hh - 70:
                break
            tr = smooth(.9 + r * .1, 1.3 + r * .1, t)
            for (a, b) in segs:
                pts = [(540 + a + (b - a) * u, yy + 7 * math.sin(u * 9 + a)) for u in np.linspace(0, 1, 9)]
                seg = trim_poly(pts, tr)
                poly(c, seg, (22, 12, 8), .95, 5.0, add=False)
                poly(c, seg, GOLD, .55, 2.2)
        # rolls
        for yy in (top, top + hh):
            rs = skia.GradientShader.MakeLinear([(0, yy - 30), (0, yy + 30)], [col((150, 112, 72)), col((255, 214, 150)), col((90, 62, 40))], [0, .4, 1])
            rr = skia.RRect.MakeRectXY(skia.Rect(bx0 - 36, yy - 28, bx1 + 36, yy + 28), 28, 28)
            c.drawRRect(rr, skia.Paint(AntiAlias=True, Shader=rs))
            c.drawRRect(rr, paint(AMBER, .45, w=2, add=True))
            for ex in (bx0 - 36, bx1 + 36):
                c.drawCircle(ex, yy, 22, paint((190, 140, 90), 1))
                c.drawCircle(ex, yy, 22, paint(GOLD, .5, w=2, add=True))
                c.drawCircle(ex, yy, 9, paint((60, 40, 26), 1))
        if p > .98:
            glow(c, 540, top + hh - 90, 90, EMBER, .5 * smooth(2.3, 3.0, t))
            c.drawCircle(540, top + hh - 90, 26, paint((200, 60, 30), .9 * smooth(2.3, 3.0, t)))

_TOWER_G = 1380
def _tier_t(i, t0):
    return t0 + .35 + .30 * i - .0075 * i * i

def _tier(c, i, a, glowk):
    w = 900 - 48 * i
    hgt = 120
    yb = _TOWER_G - i * hgt
    colr = mix(AMBER, ICE, i / 13)
    x0 = 540 - w / 2
    body = skia.Rect(x0, yb - hgt + 6, x0 + w, yb)
    c.drawRect(body, paint(mix((14, 10, 8), (10, 18, 30), i / 13), a))
    c.drawRect(body, paint(colr, .9 * a, w=2.4, add=True))
    c.drawRect(body, blur_paint(colr, .30 * a + glowk * .5, 14, 12))
    kind = i % 3
    if kind == 0:
        n = max(2, int(w // 110))
        sp = w / n
        for k in range(n):
            ax = x0 + sp * (k + .5)
            ar = sp * .27
            path = skia.Path()
            path.moveTo(ax - ar, yb); path.lineTo(ax - ar, yb - 50)
            path.arcTo(skia.Rect(ax - ar, yb - 50 - ar, ax + ar, yb - 50 + ar), 180, 180, False)
            path.lineTo(ax + ar, yb)
            c.drawPath(path, paint(colr, .75 * a, w=2.2, add=True))
    elif kind == 1:
        n = int(w // 36)
        for k in range(n + 1):
            xx = x0 + 18 + k * (w - 36) / n
            line(c, xx, yb - hgt + 18, xx, yb - 8, colr, .6 * a, 3.0)
    else:
        for r in range(3):
            yy = yb - 26 - r * 30
            line(c, x0, yy, x0 + w, yy, colr, .35 * a, 1.5)
            for k in range(int(w // 70)):
                xx = x0 + ((k * 70 + (35 if r % 2 else 0)) % w)
                line(c, xx, yy, xx, yy - 30, colr, .3 * a, 1.5)
    line(c, x0 - 8, yb - hgt + 6, x0 + w + 8, yb - hgt + 6, mix(colr, WARM, .5), .95 * a, 3.2)

def tower(c, t):
    t0 = 0.0
    n_arr = sum(1 for i in range(14) if t >= _tier_t(i, t0))
    prog = clamp(sum(smooth(_tier_t(i, t0), _tier_t(i, t0) + .5, t) for i in range(14)) / 14)
    zoom = lerp(1.0, .63, ease_io(prog))
    py = lerp(0, 405, ease_io(prog))
    with cam(c, zoom, 0, 0, py, CX, 960):
        # ground line + dust
        line(c, -300, _TOWER_G, W + 300, _TOWER_G, AMBER, .5, 3)
        glow(c, 540, _TOWER_G, 700, AMBER, .15)
        for i in range(14):
            ti = _tier_t(i, t0)
            if t < ti - .05:
                continue
            u = (t - ti) / .5
            off = -(1 - ease_out_cubic(u)) * 420
            a = clamp(u * 3)
            glowk = math.exp(-max(0, t - ti - .35) * 3.5) * (1 if t > ti + .35 else 0)
            c.save(); c.translate(0, off)
            _tier(c, i, a, glowk)
            c.restore()
            if 0 < t - ti - .48 < .5:
                w = 900 - 48 * i
                gy = _TOWER_G - i * 120
                k = 1 - (t - ti - .48) / .5
                glow(c, 540 - w / 2, gy, 120, GOLD, .5 * k)
                glow(c, 540 + w / 2, gy, 120, GOLD, .5 * k)
        # the person who stands on all of it
        end = _tier_t(13, t0) + .6
        top_y = _TOWER_G - 14 * 120 + 6
        pa = smooth(end, end + .8, t)
        if pa > 0:
            figure(c, 540, top_y, 150, 1, a=pa, color=(240, 240, 255), add=True)
            figure(c, 540, top_y, 150, 1, a=pa, color=(6, 6, 10))
            figure(c, 540 + 2, top_y, 150, 1, a=pa * .5, color=ICE, add=True)
            bm = skia.GradientShader.MakeLinear([(0, top_y - 160), (0, top_y - 2400)], [col(ICE, .5 * pa), col(ICE, 0)], [0, 1])
            c.drawRect(skia.Rect(540 - 70, top_y - 2400, 540 + 70, top_y - 160), skia.Paint(Shader=bm, BlendMode=skia.BlendMode.kPlus))
            glow(c, 540, top_y - 90, 260, ICE, .55 * pa, core=.4)

def scene3(c, t):
    # background: warm -> cool wash that tracks the era
    bgc = mix((18, 11, 8), (8, 12, 22), smooth(10, 13.5, t))
    vgrad(c, 0, H, [(0, bgc), (1, (3, 3, 7))])
    glow(c, 540, 1000, 1300, mix((60, 30, 12), (20, 40, 70), smooth(10, 13.5, t)), .35)
    a_v = win(t, -1, 3.9, 0, .6)
    a_s = win(t, 3.3, 8.1, .6, .6)
    a_c = win(t, 7.5, 11.0, .6, .8)
    a_t = win(t, 10.2, 16, .8, 0)
    if a_v > .01:
        with layer(c, a_v):
            cam_z = lerp(1.0, 1.15, clamp(t / 3.9))
            with cam(c, cam_z):
                vox(c, t)
    if a_s > .01:
        with layer(c, a_s):
            stone(c, t - 3.3)
    if a_c > .01:
        with layer(c, a_c):
            scroll(c, t - 7.5)
    if a_t > .01:
        with layer(c, a_t):
            tower(c, t - 10.2)
    label(c, "02", "MEMORY", t, .8, 13.5, GOLD)
    kinetic(c, [("We found our ", WARM), ("voice", AMBER), (".", WARM)], CX, 1700, 62, t, .6, 3.4)
    kinetic(c, [("We carved our ", WARM), ("stories", AMBER), (" in stone.", WARM)], CX, 1700, 62, t, 3.9, 7.4)
    kinetic(c, [("We wrote them ", WARM), ("down", AMBER), (".", WARM)], CX, 1700, 62, t, 7.8, 10.5)
    kinetic(c, [("Each generation stands", WARM)], CX, 1688, 54, t, 11.0, 14.3)
    kinetic(c, [("on the ", WARM), ("shoulders", GOLD), (" of the last.", WARM)], CX, 1760, 54, t, 11.5, 14.3)
