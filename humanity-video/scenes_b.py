"""Scenes 4-7: Acceleration, Hyper-connectivity, Paradox, Choice + loop."""
import math
import numpy as np
import skia
from engine import *
from scenes_a import vgrad, fill_path, points, blur_paint, figure, draw_eye

STEEL = (120, 165, 220)

# ======================================================================
# SCENE 4  -  INDUSTRIAL & SPACE ACCELERATION (local 0-18 s)
# ======================================================================
def gear(c, x, y, r, n, ang, color, a=1.0, depth=13, w=3.0, spokes=6):
    p = math.tau / n
    pts = []
    for i in range(n):
        a0 = ang + i * p
        for (f, rr) in [(0.0, r - depth), (.12, r + depth), (.42, r + depth), (.56, r - depth)]:
            th = a0 + f * p
            pts.append((x + rr * math.cos(th), y + rr * math.sin(th)))
    fill_path(c, pts, (10, 12, 18), .92 * a)
    poly(c, pts, color, .95 * a, w, closed=True)
    poly(c, pts, color, .22 * a, w * 4.5, closed=True)
    c.drawCircle(x, y, r * .72, paint(color, .45 * a, w=1.6, add=True))
    c.drawCircle(x, y, r * .20, paint(color, .9 * a, w=w, add=True))
    for k in range(spokes):
        th = ang + k * math.tau / spokes
        line(c, x + math.cos(th) * r * .2, y + math.sin(th) * r * .2, x + math.cos(th) * r * .72, y + math.sin(th) * r * .72, color, .6 * a, w * .8)

def gears(c, t):
    w_ = 0.4 * t + 0.55 * t * t         # accelerating angle
    chain = [dict(r=250, n=20, pos=(280, 600), phi=None),
             dict(r=187.5, n=15, phi=math.radians(38)),
             dict(r=125, n=10, phi=math.radians(-30)),
             dict(r=250, n=20, phi=math.radians(52)),
             dict(r=162.5, n=13, phi=math.radians(-48))]
    g = chain[0]
    g["ang"] = w_
    cols_ = [GOLD, STEEL, AMBER, GOLD, CYAN]
    for i in range(1, len(chain)):
        pr, cu = chain[i - 1], chain[i]
        phi = cu["phi"]
        d = pr["r"] + cu["r"]
        cu["pos"] = (pr["pos"][0] + d * math.cos(phi), pr["pos"][1] + d * math.sin(phi))
        pB = math.tau / cu["n"]
        cu["ang"] = phi + math.pi - .5 * pB + (phi - pr["ang"]) * pr["n"] / cu["n"]
    zoom = lerp(.95, 1.35, ease_io(t / 4.2))
    rot = lerp(0, -10, ease_in_cubic(t / 4.2))
    with cam(c, zoom, rot, -60 * t, -40 * t, 640, 760):
        for i, g in enumerate(chain):
            gear(c, g["pos"][0], g["pos"][1], g["r"], g["n"], g["ang"], cols_[i], 1.0)
        # sparks at the mesh points
        for i in range(1, len(chain)):
            pr, cu = chain[i - 1], chain[i]
            mx = pr["pos"][0] + pr["r"] * math.cos(cu["phi"])
            my = pr["pos"][1] + pr["r"] * math.sin(cu["phi"])
            glow(c, mx, my, 40 + 18 * math.sin(t * 30 + i), WARM, .6, core=.7)

_PY = None
def grid(c, t):
    vgrad(c, 0, 1500, [(0, (5, 8, 20)), (.7, (14, 20, 42)), (1, (40, 30, 40))])
    glow(c, 540, 1400, 900, AMBER, .22)
    sp_base = 120 + 380 * ease_in_cubic(t / 4.0)
    off = 0.0
    off = 60 * t + 160 * t * t * .5 + 60 * t ** 3 * .25
    for l, (s, base, colr, al) in enumerate([(.42, 1330, STEEL, .35), (.7, 1420, GOLD, .6), (1.25, 1600, GOLD, 1.0)]):
        sp = 560 * s
        o = off * s * 1.2
        k0 = int((o - 600) // sp) - 1
        xs = [kk * sp - o for kk in range(k0, k0 + int((W + 1400) / sp) + 3)]
        H_ = 800 * s
        arms = [(.78, 140 * s), (.52, 100 * s)]
        for x in xs:
            if x < -400 or x > W + 400:
                continue
            tx = x
            # tower legs and lattice
            legs = [(tx - 90 * s, base), (tx + 90 * s, base)]
            top = (tx, base - H_)
            for lx, ly in legs:
                line(c, lx, ly, top[0] + (lx - tx) * .18, top[1], colr, al * .8, 3 * s + 1)
            lv = [(base - H_ * u, 90 * s * (1 - u * .82)) for u in np.linspace(0, 1, 7)]
            for (y1, h1), (y2, h2) in zip(lv[:-1], lv[1:]):
                line(c, tx - h1, y1, tx + h2, y2, colr, al * .35, 1.6 * s + .6)
                line(c, tx + h1, y1, tx - h2, y2, colr, al * .35, 1.6 * s + .6)
            for (fy, fa) in arms:
                yy = base - H_ * fy
                line(c, tx - fa, yy, tx + fa, yy, colr, al * .9, 3 * s + 1)
        # wires
        for (fy, fa) in arms:
            for side in (-1, 1):
                for x in xs:
                    x1 = x + side * fa
                    x2 = x + sp + side * fa
                    yy = base - H_ * fy
                    sag = 70 * s
                    pts = [(lerp(x1, x2, u), yy + sag * 4 * u * (1 - u)) for u in np.linspace(0, 1, 14)]
                    poly(c, pts, colr, al * .55, 1.6 * s + .7)
                    # travelling pulses
                    for q in range(2):
                        u = (t * (.7 + t * .12) * (1 + .3 * side) + q * .5 + (x * .0013)) % 1
                        px, py = lerp(x1, x2, u), yy + sag * 4 * u * (1 - u)
                        glow(c, px, py, 26 * s + 8, WARM, al * .9, core=.6)
    # town lights on the ground
    g = rng(9)
    for i in range(90):
        x = (g.uniform(0, W + 600) - off * .5) % (W + 600) - 300
        yy = 1350 + g.uniform(0, 500)
        on = smooth(g.uniform(.2, 3.5), g.uniform(.2, 3.5) + .5, t) if False else smooth(.3, 1.8 + g.uniform(0, 2.2), t)
        dot(c, x, yy, g.uniform(1.5, 3.5), GOLD, on * .85)

def rails(c, t):
    sp = 1.3 * t + .22 * t * t
    horizon = 1010
    # sky: flight arcs
    vgrad(c, 0, horizon, [(0, (3, 4, 10)), (1, (18, 26, 48))])
    arcs = [((-80, 920), (500, 100), (1160, 640)), ((1160, 960), (500, 300), (-80, 520)), ((-80, 600), (600, -80), (1160, 300)),
            ((1160, 760), (460, 150), (-80, 250)), ((-80, 840), (540, 520), (1160, 880))]
    for i, (a, b, d) in enumerate(arcs):
        pts = []
        for u in np.linspace(0, 1, 40):
            pts.append(((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * b[0] + u * u * d[0],
                        (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * b[1] + u * u * d[1]))
        poly(c, pts, STEEL, .22, 1.5)
        for q in range(2):
            u = (t * (.20 + .04 * t) + i * .21 + q * .5) % 1
            tail = [pts[max(0, int(39 * (u - k * .012)))] for k in range(0, 14)]
            for k in range(len(tail) - 1):
                line(c, tail[k][0], tail[k][1], tail[k + 1][0], tail[k + 1][1], ICE, (1 - k / 14) * .8, 3.0 * (1 - k / 14) + .6)
            hx, hy = pts[int(39 * u)]
            glow(c, hx, hy, 34, ICE, .9, core=.7)
    # ground + perspective
    vgrad(c, horizon, H, [(0, (22, 20, 28)), (1, (4, 4, 8))])
    glow(c, 540, horizon, 640, AMBER, .55, core=.3)
    vp = (540, horizon)
    def P(xw, d):       # world x offset, depth -> screen
        k = 1.0 / d
        return vp[0] + xw * k, vp[1] + 560 * k
    for side in (-1, 1):
        pts = [P(side * 340, d) for d in np.linspace(.25, 9, 30)]
        poly(c, pts, GOLD, .95, 5)
        poly(c, pts, AMBER, .3, 18)
    N, spacing = 26, .36
    for j in range(N):
        d = ((j * spacing) - (sp % spacing) + 0.25)
        if d < .22:
            continue
        x1, y1 = P(-460, d); x2, y2 = P(460, d)
        k = 1 / d
        line(c, x1, y1, x2, y2, (190, 140, 90), clamp(k * .6) * .8, max(1.5, 7 * k))
    # speed streaks beside the track
    g = rng(5)
    for i in range(40):
        side = -1 if i % 2 else 1
        xw = side * g.uniform(520, 2600)
        d = (g.uniform(.3, 9) - sp * 1.6) % 9 + .25
        xa, ya = P(xw, d); xb, yb = P(xw, d + .35 * (.5 + sp * .1))
        line(c, xa, ya, xb, yb, ICE, clamp(1.0 / d * .5) * .7, max(1.2, 6 / d))
    # train headlight
    glow(c, 540, horizon + 40, 220 + 30 * t, WARM, .5 + .1 * math.sin(t * 20), core=.7)

def rocket(c, t):
    liftoff = 1.1
    tt = max(0, t - liftoff)
    a_ = 760
    yr = 1450 - .5 * a_ * tt * tt - 160 * tt
    py = max(0, 960 - yr)
    shake = 7 * (smooth(.2, 1.0, t)) * (1 - smooth(2.8, 3.8, t)) + 14 * (1 - smooth(liftoff, liftoff + .8, t)) * smooth(.3, 1, t)
    sx = shake * math.sin(t * 90); sy = shake * math.cos(t * 77)
    with cam(c, 1.0, 0, sx, py + sy):
        vgrad(c, -7000, 1500, [(0, (0, 0, 4)), (.55, (3, 5, 14)), (.8, (24, 26, 54)), (.93, (70, 50, 64)), (1, (130, 80, 60))])
        g = rng(17)
        for i in range(420):
            x, y = g.uniform(0, W), g.uniform(-6500, 1300)
            dot(c, x, y, g.uniform(.6, 1.9), ICE, .7 * smooth(1300, -800, y))
        # ground + pad
        c.drawRect(skia.Rect(-200, 1450, W + 200, 2600), paint((6, 6, 10), 1))
        c.drawRect(skia.Rect(340, 1440, 740, 1470), paint((30, 30, 40), 1))
        for sgn in (-1, 1):
            line(c, 540 + sgn * 190, 1450, 540 + sgn * 150, 1180 + 0, STEEL, .5, 5)
        # clouds of speed (parallax streaks)
        for i in range(36):
            x = g.uniform(0, W)
            y0 = g.uniform(-3000, 1500)
            line(c, x, y0, x, y0 + 100 + 200 * smooth(liftoff, 3.5, t), WARM, .12 + .08 * (i % 3), 2 + i % 3)
        # exhaust
        base_y = yr + 20
        if t > .3:
            ign = smooth(.3, 1.1, t)
            for k in range(130):
                age = k * .016
                e = t - age
                if e < .3:
                    continue
                ye = 1450 - (.5 * a_ * max(0, e - liftoff) ** 2 + 160 * max(0, e - liftoff)) + 20
                spread = (14 + age * 260) * (1 if e > liftoff else 3)
                xo = math.sin(k * 7.3) * spread * .5
                yo = ye + age * (700 if e > liftoff else 60) + abs(math.cos(k * 3.1)) * 30
                if e < liftoff:  # pre-launch billow along the ground
                    xo = math.sin(k * 5.1) * (age * 520 + 40)
                    yo = 1440 - abs(math.sin(k * 2.3)) * (30 + age * 200)
                rr = 24 + age * 160
                f = (1 - k / 130)
                smoke = skia.Paint(AntiAlias=True, Color=col((60, 56, 64), .32 * f * ign))
                c.drawCircle(540 + xo, yo + 20, rr * 1.15, smoke)
                glow(c, 540 + xo * .5, yo, rr * 1.4, mix(EMBER, AMBER, f), .22 * f * ign)
            fl_ = .85 + .15 * math.sin(t * 60)
            for lay, (colr, ln, wd) in enumerate([(EMBER, 360, 66), (AMBER, 270, 48), (GOLD, 190, 30), (WARM, 110, 16)]):
                h2 = ln * (1 + .14 * math.sin(t * 50 + lay)) * ign * (1 if t > liftoff else .45)
                path = skia.Path()
                path.moveTo(540 - wd, base_y); path.quadTo(540 - wd * .4, base_y + h2 * .5, 540, base_y + h2)
                path.quadTo(540 + wd * .4, base_y + h2 * .5, 540 + wd, base_y); path.close()
                c.drawPath(path, paint(colr, .34 * fl_, add=True))
            glow(c, 540, base_y + 20, 260, AMBER, .35 * ign * fl_, core=.15)
        # the rocket
        x0, yt, hw = 540, yr - 400, 46
        bodyp = skia.Path()
        bodyp.moveTo(x0 - hw, yr)
        bodyp.lineTo(x0 - hw, yt + 150)
        bodyp.quadTo(x0 - hw, yt + 30, x0, yt)
        bodyp.quadTo(x0 + hw, yt + 30, x0 + hw, yt + 120)
        bodyp.lineTo(x0 + hw, yr)
        bodyp.close()
        sh = skia.GradientShader.MakeLinear([(x0 - hw, 0), (x0 + hw, 0)], [col((130, 140, 160)), col((240, 244, 255)), col((70, 78, 100))], [0, .45, 1])
        c.drawPath(bodyp, skia.Paint(AntiAlias=True, Shader=sh))
        c.drawPath(bodyp, paint(WARM, .6, w=2, add=True))
        for sgn in (-1, 1):
            fin = skia.Path()
            fin.moveTo(x0 + sgn * hw, yr - 120); fin.lineTo(x0 + sgn * (hw + 52), yr + 14); fin.lineTo(x0 + sgn * hw, yr - 10); fin.close()
            c.drawPath(fin, paint((60, 66, 86), 1))
            c.drawPath(fin, paint(AMBER, .6, w=2, add=True))
        c.drawCircle(x0, yt + 130, 17, paint((20, 30, 50), 1))
        c.drawCircle(x0, yt + 130, 17, paint(CYAN, .9, w=3, add=True))
        glow(c, x0, yt + 130, 40, CYAN, .5)
        c.drawRect(skia.Rect(x0 - hw, yt + 200, x0 + hw, yt + 218), paint(EMBER, .85))
        glow(c, x0, yr - 6, 120, AMBER, .3 * smooth(.4, 1.2, t), core=.1)

_CITY = None
def city(c, t):
    global _CITY
    if _CITY is None:
        g = rng(61)
        n = 70
        gx, gy = np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1))
        X = (gx.flatten() * 56 + g.normal(0, 7, gx.size))
        Y = (gy.flatten() * 56 + g.normal(0, 7, gx.size))
        keep = g.uniform(size=X.size) < .72
        X, Y = X[keep], Y[keep]
        D = np.hypot(X, Y)
        S = g.uniform(1.2, 3.6, X.size)
        PH = g.uniform(0, 6.28, X.size)
        K = g.integers(0, 3, X.size)
        _CITY = (X, Y, D, S, PH, K)
    X, Y, D, S, PH, K = _CITY
    R = 90 * math.exp(1.15 * t)                      # city radius (world px)
    z = lerp(1.7, .6, ease_io(t / 4.2))
    R = min(R, 3600)
    mask = D < R
    edge = np.clip((R - D[mask]) / (R * .18), 0, 1)
    tw = .72 + .28 * np.sin(t * 3 + PH[mask])
    al = edge * tw
    sx, sy = CX + X[mask] * z, CY + Y[mask] * z
    inb = (sx > -20) & (sx < W + 20) & (sy > -20) & (sy < H + 20)
    sx, sy, al, S_, K_ = sx[inb], sy[inb], al[inb], S[mask][inb], K[mask][inb]
    # street grid
    gstep = 112
    for i in range(-14, 15):
        v = i * gstep
        if abs(v) < R:
            hl = math.sqrt(R * R - v * v)
            hl = min(hl, 1500)
            a_ = .18 + .1 * (i % 3 == 0)
            line(c, CX - hl * z, CY + v * z, CX + hl * z, CY + v * z, STEEL, a_, 1.3)
            line(c, CX + v * z, CY - hl * z, CX + v * z, CY + hl * z, STEEL, a_, 1.3)
    for r_ in (R * .35, R * .62, R * .9):
        c.drawCircle(CX, CY, r_ * z, paint(GOLD, .28, w=2.2, add=True))
    for k in range(3):
        for bucket in range(3):
            sel = (K_ == k) & (np.digitize(al, [.33, .66]) == bucket)
            if sel.any():
                pts = list(zip(sx[sel], sy[sel]))
                colr = (GOLD, AMBER, ICE)[k]
                points(c, pts, colr, (.6, .85, 1.0)[bucket], 4.2 + k * .6)
    # avenue pulses
    for i in range(14):
        ang = i * math.tau / 14 + .2
        u = (t * .6 + i * .37) % 1
        rr = u * R * 1.0
        glow(c, CX + math.cos(ang) * rr * z, CY + math.sin(ang) * rr * z, 30, WARM, .8 * (1 - u), core=.7)
    glow(c, CX, CY, 260 * z + 40, AMBER, .4)

def scene4(c, t):
    bg = mix((6, 8, 16), (4, 6, 14), smooth(8, 12, t))
    vgrad(c, 0, H, [(0, bg), (1, (3, 4, 8))])
    ga = win(t, -1, 4.0, 0, .5)
    gr = win(t, 3.5, 7.8, .5, .5)
    rl = win(t, 7.3, 11.4, .5, .5)
    rk = win(t, 10.9, 14.9, .45, .5)
    ct = win(t, 14.3, 20, .6, 0)
    if ga > .01:
        with layer(c, ga): gears(c, t)
    if gr > .01:
        with layer(c, gr): grid(c, t - 3.5)
    if rl > .01:
        with layer(c, rl): rails(c, t - 7.3)
    if rk > .01:
        with layer(c, rk): rocket(c, t - 10.9)
    if ct > .01:
        with layer(c, ct): city(c, t - 14.3)
    label(c, "03", "ACCELERATION", t, .7, 17.2, GOLD)
    kinetic(c, [("We built ", WARM), ("machines", GOLD), (".", WARM)], CX, 1740, 64, t, .5, 3.8, "InterDisplay-Medium")
    kinetic(c, [("We lit the ", WARM), ("dark", GOLD), (".", WARM)], CX, 1740, 64, t, 3.9, 7.4, "InterDisplay-Medium")
    kinetic(c, [("We crossed ", WARM), ("land and sky", GOLD), (".", WARM)], CX, 1740, 64, t, 7.8, 10.9, "InterDisplay-Medium")
    kinetic(c, [("We left the ", WARM), ("ground", GOLD), (".", WARM)], CX, 1740, 64, t, 11.2, 14.4, "InterDisplay-Medium")
    kinetic(c, [("Faster, ", WARM), ("everywhere", GOLD), (".", WARM)], CX, 1740, 64, t, 14.7, 18.0, "InterDisplay-Medium")

# ======================================================================
# SCENE 5  -  DIGITAL HYPER-CONNECTIVITY (local 0-18 s)
# ======================================================================
_TAU = None
def tau(t):
    """Warped clock: runs slow during the stillness moment (t ~ 8.2-10.6)."""
    global _TAU
    if _TAU is None:
        ts = np.arange(0, 22, 1 / 120)
        sp = np.array([1 - .96 * win(x, 8.1, 10.7, .55, .55) for x in ts])
        _TAU = (ts, np.cumsum(sp) / 120)
    return float(np.interp(t, _TAU[0], _TAU[1]))

_NET = None
def _net():
    global _NET
    if _NET:
        return _NET
    g = rng(71)
    n = 150
    i = np.arange(n) + .5
    phi = np.arccos(1 - 2 * i / n)
    th = math.pi * (1 + 5 ** .5) * i
    P = np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1) * (1 + g.uniform(-.05, .12, (n, 1)))
    ed = set()
    for a in range(n):
        d = np.linalg.norm(P - P[a], axis=1)
        for b in np.argsort(d)[1:4]:
            ed.add((min(a, int(b)), max(a, int(b))))
    arcs = [(int(g.integers(n)), int(g.integers(n)), g.uniform(0, 1), g.uniform(.15, .5)) for _ in range(34)]
    lanes = []
    for l in range(26):
        lanes.append(dict(x=40 + l * 40 + g.uniform(-8, 8), n=int(g.integers(6, 15)), sp=g.uniform(180, 900) * (1 if l % 2 else -1),
                          off=g.uniform(0, 2400), ln=g.uniform(40, 220), hue=int(g.integers(0, 3))))
    tun = dict(x=g.uniform(-900, 900, 300), y=g.uniform(-1500, 1500, 300), z=g.uniform(0, 3200, 300), k=g.integers(0, 3, 300))
    # lane-adjacent edges in the tunnel
    te = []
    for a in range(300):
        d = np.hypot(tun["x"] - tun["x"][a], tun["y"] - tun["y"][a]) + np.abs((tun["z"] - tun["z"][a] + 1600) % 3200 - 1600) * .5
        for b in np.argsort(d)[1:3]:
            te.append((a, int(b)))
    _NET = (P, sorted(ed), arcs, lanes, tun, te)
    return _NET

def _hexline(g, n):
    return "".join("0123456789ABCDEF"[int(v)] for v in g.integers(0, 16, n))

def streams(c, t, T):
    P, ed, arcs, lanes, tun, te = _net()
    zoom = lerp(1.35, 1.0, ease_out_cubic(t / 4.2))
    with cam(c, zoom, lerp(-7, 0, ease_out_cubic(t / 4.2))):
        for L in lanes:
            colr = (CYAN, BLUE, VIOLET)[L["hue"]]
            line(c, L["x"], -200, L["x"], H + 200, colr, .07, 1.2)
            for k in range(L["n"]):
                y = (L["off"] + k * 311 + L["sp"] * T * (1 + .5 * t)) % (H + 400) - 200
                a = .45 + .5 * ((k * 7 + int(L["x"])) % 5) / 5
                line(c, L["x"], y, L["x"], y + L["ln"] * (1 if L["sp"] > 0 else -1) * (.5 + (k % 3) * .5), colr, a, 3)
                glow(c, L["x"], y, 22, colr, .5)
        # horizontal scan bands
        for b in range(3):
            y = (T * (520 + b * 260) + b * 700) % (H + 300) - 150
            vg = skia.GradientShader.MakeLinear([(0, y - 90), (0, y + 90)], [col(CYAN, 0), col(CYAN, .18), col(CYAN, 0)], [0, .5, 1])
            c.drawRect(skia.Rect(0, y - 90, W, y + 90), skia.Paint(Shader=vg, BlendMode=skia.BlendMode.kPlus))
    # mono data columns
    g = rng(int(T * 9))
    for i in range(14):
        x = 36 if i % 2 == 0 else W - 36
        al_ = "l" if i % 2 == 0 else "r"
        y = 220 + (i // 2) * 232
        for j in range(4):
            text(c, _hexline(g, 8), x, y + j * 30, 18, CYAN, .4, "mono", 3, al_)

def network(c, t, T, still):
    P, ed, arcs, lanes, tun, te = _net()
    ang = T * .34 + .6
    tilt = .35
    cy_, sy_ = math.cos(ang), math.sin(ang)
    ct, st = math.cos(tilt), math.sin(tilt)
    cx0, cy0, R = 540, 700, 420 * lerp(.85, 1.0, ease_out_cubic(t / 2.0))
    pr = []
    for p in P:
        x = p[0] * cy_ + p[2] * sy_
        z = -p[0] * sy_ + p[2] * cy_
        y = p[1] * ct - z * st
        z2 = p[1] * st + z * ct
        f = 1.0 / (1 - .35 * z2)
        pr.append((cx0 + x * R * f, cy0 + y * R * f, z2))
    breathe = 1 + .35 * still * math.sin(t * 2.4)
    for a, b in ed:
        (x1, y1, z1), (x2, y2, z2) = pr[a], pr[b]
        d = (z1 + z2) / 2
        line(c, x1, y1, x2, y2, CYAN, clamp(.16 + .22 * (d + 1) / 2), 1.4)
    for (a, b, ph, sp) in arcs:
        (x1, y1, z1), (x2, y2, z2) = pr[a], pr[b]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = mx - cx0, my - cy0
        ln = math.hypot(dx, dy) + 1e-6
        cxp, cyp = mx + dx / ln * 170, my + dy / ln * 170
        pts = [((1 - u) ** 2 * x1 + 2 * u * (1 - u) * cxp + u * u * x2, (1 - u) ** 2 * y1 + 2 * u * (1 - u) * cyp + u * u * y2)
               for u in np.linspace(0, 1, 18)]
        poly(c, pts, VIOLET, .32, 1.6)
        u = (T * sp + ph) % 1
        qx = (1 - u) ** 2 * x1 + 2 * u * (1 - u) * cxp + u * u * x2
        qy = (1 - u) ** 2 * y1 + 2 * u * (1 - u) * cyp + u * u * y2
        glow(c, qx, qy, 34, WARM, .95, core=.8)
    for i, (x, y, z) in enumerate(pr):
        a = clamp(.35 + .65 * (z + 1) / 2)
        pul = .6 + .4 * math.sin(T * 3 + i)
        glow(c, x, y, (11 + 7 * pul) * breathe, CYAN if i % 5 else AMBER, a * .7)
        dot(c, x, y, 2.4 * (.6 + .4 * a), WARM, a)
    # people and their links
    g = rng(81)
    for k in range(7):
        sp = g.uniform(55, 110) * (1 if k % 2 else -1)
        hgt = g.uniform(250, 360)
        gy = 1540 + (k % 3) * 70
        g.uniform(); x = ((k * 190 + 60 + sp * T) % (W + 400)) - 200
        walk = 1 - still
        ph = T * (5.5 + k * .3) + k
        fx = 1 if sp > 0 else -1
        # rim light then silhouette
        figure(c, x, gy, hgt, fx, walk, 0, 0, ph, color=CYAN, a=.55, add=True, extra_w=2.5)
        figure(c, x, gy, hgt, fx, walk, 0, 0, ph, color=(3, 4, 8))
        hx, hy = x + 12 * fx, gy - hgt * 1.12
        nodes = [pr[i2] for i2 in range(len(pr)) if pr[i2][1] > 900 and pr[i2][2] > 0]
        tgt = min(nodes, key=lambda q: (q[0] - hx) ** 2 + (q[1] - hy) ** 2) if nodes else (540, 1000, 0)
        mxp, myp = (hx + tgt[0]) / 2, (hy + tgt[1]) / 2 - 30
        pts = [((1 - u) ** 2 * hx + 2 * u * (1 - u) * mxp + u * u * tgt[0], (1 - u) ** 2 * hy + 2 * u * (1 - u) * myp + u * u * tgt[1]) for u in np.linspace(0, 1, 16)]
        poly(c, pts, CYAN, .5, 1.6)
        u = (T * .5 + k * .23) % 1
        j = int(u * 15)
        glow(c, pts[j][0], pts[j][1], 26, WARM, .9, core=.7)
        glow(c, hx, hy, 26 * breathe, CYAN, .8)
        dot(c, hx, hy, 4, WARM, 1)
        if k % 2 == 0:   # glowing screen in hand
            c.drawRect(skia.Rect(x + 28 * fx - 6, gy - hgt * .55, x + 28 * fx + 6, gy - hgt * .55 + 14), paint(ICE, .95, add=True))

def fly(c, t, T):
    P, ed, arcs, lanes, tun, te = _net()
    v = 700 + 5200 * smooth(0, 4.2, t) * (1 - smooth(4.4, 6.9, t))
    zc = 700 * t + 2600 * (smooth(0, 4.2, t) * t) * .55
    zc = 700 * t + 1900 * t * t * .42 if t < 4.4 else 700 * 4.4 + 1900 * 4.4 ** 2 * .42 + (t - 4.4) * 2400 * (1 - smooth(4.4, 6.9, t) * .9)
    roll = 14 * math.sin(t * .9) + 22 * smooth(1, 4.4, t)
    f = 760
    L = 3200
    prj = []
    for i in range(300):
        zz = (tun["z"][i] - zc) % L + 40
        sc = f / zz
        x = tun["x"][i] * sc
        y = tun["y"][i] * sc
        prj.append((x, y, zz, sc))
    with cam(c, 1.0, roll):
        for a, b in te:
            (x1, y1, z1, s1), (x2, y2, z2, s2) = prj[a], prj[b]
            if abs(z1 - z2) > L / 2:
                continue
            al = clamp(1 - (z1 + z2) / 2 / L) ** 1.5 * .55
            line(c, CX + x1, CY + y1, CX + x2, CY + y2, CYAN if tun["k"][a] else VIOLET, al, 1.4)
        for i, (x, y, zz, sc) in enumerate(prj):
            al = clamp(1 - zz / L) ** 1.3
            colr = (CYAN, VIOLET, WARM)[int(tun["k"][i])]
            streak = clamp(v / 2600) * 1.0
            if streak > .05:
                sc2 = f / (zz + v * .045)
                line(c, CX + x, CY + y, CX + tun["x"][i] * sc2, CY + tun["y"][i] * sc2, colr, al * .9, 2.5 + 3 * sc)
            glow(c, CX + x, CY + y, 10 + 90 * sc * .5, colr, al * .85, core=.4)
        glow(c, CX, CY, 120 + 260 * smooth(3, 4.6, t) * (1 - smooth(4.8, 6.5, t)), WARM, .25 + .2 * smooth(3, 4.4, t) * (1 - smooth(4.6, 6.2, t)), core=.3)

def scene5(c, t):
    T = tau(t)
    vgrad(c, 0, H, [(0, (4, 5, 16)), (1, (3, 3, 10))])
    still = win(t, 8.1, 10.7, .55, .55)
    a1 = win(t, -1, 4.6, 0, .6)
    a2 = win(t, 4.0, 10.9, .6, .7)
    a3 = win(t, 10.3, 18.8, .5, 0)
    if a1 > .01:
        with layer(c, a1): streams(c, t, T)
    if a2 > .01:
        with layer(c, a2):
            with cam(c, lerp(1.0, 1.12, ease_io((t - 4) / 6.5)) , 0, 0, 0, 540, 1000):
                network(c, t - 4.0, T, still)
    if a3 > .01:
        with layer(c, a3): fly(c, t - 10.3, T)
    label(c, "04", "CONNECTION", t, .7, 17.3, CYAN)
    kinetic(c, [("We ", WARM), ("connected", CYAN), (".", WARM)], CX, 1740, 64, t, .5, 3.9, "InterDisplay-Medium")
    kinetic(c, [("Every voice. ", WARM), ("Every place", CYAN), (".", WARM)], CX, 1790, 64, t, 4.5, 8.0, "InterDisplay-Medium")
    kinetic(c, [("Pause", WARM)], CX, 1790, 64, t, 8.5, 10.6, "InterDisplay-ExtraLight", tracking=18)
    kinetic(c, [("All at ", WARM), ("once", CYAN), (".", WARM)], CX, 1740, 64, t, 10.9, 14.6, "InterDisplay-Medium")
    kinetic(c, [("Faster than we can ", WARM), ("feel", CYAN), (".", WARM)], CX, 1740, 58, t, 15.0, 18.0, "InterDisplay-Medium")
    # focus flash into stillness
    if 8.0 < t < 8.6:
        glow(c, 540, 760, 900, ICE, .25 * (1 - abs((t - 8.3) / .3)))

# ======================================================================
# SCENE 6  -  THE HUMAN PARADOX (local 0-14 s)
# ======================================================================
_PL = None
def _planet():
    global _PL
    if _PL is None:
        g = rng(91)
        n = 900
        lon = g.uniform(0, math.tau, n)
        lat = np.arcsin(g.uniform(-1, 1, n))
        cl = g.uniform(size=n) < .55
        # cluster cities
        _PL = (lon, lat, g.uniform(.4, 1, n), cl)
    return _PL

def planet(c, t, cx, cy, R, band):
    lon, lat, br, cl = _planet()
    # atmosphere
    glow(c, cx, cy, R * 1.55, BLUE, .38)
    c.drawCircle(cx, cy, R, paint((5, 8, 18), 1))
    c.drawCircle(cx, cy, R, paint(CYAN, .7, w=3, add=True))
    c.drawCircle(cx, cy, R * 1.015, paint(CYAN, .25, w=14, add=True))
    rot = t * .08
    x = np.cos(lat) * np.sin(lon + rot)
    z = np.cos(lat) * np.cos(lon + rot)
    y = np.sin(lat)
    vis = z > 0
    pts = [(cx + x[i] * R, cy - y[i] * R) for i in np.where(vis & cl)[0]]
    pts2 = [(cx + x[i] * R, cy - y[i] * R) for i in np.where(vis & ~cl)[0]]
    points(c, pts, GOLD, .9, 3.2)
    points(c, pts2, CYAN, .5, 2.2)
    # orbit rings + satellites
    for k, (rx, ry, tl) in enumerate([(1.35, .34, -18), (1.6, .45, 24), (1.95, .55, 4)]):
        c.save(); c.translate(cx, cy); c.rotate(tl)
        c.drawOval(skia.Rect(-R * rx, -R * ry, R * rx, R * ry), paint(ICE, .22, w=1.6, add=True))
        for q in range(3):
            u = (t * (.06 + k * .02) + q / 3 + k * .2) * math.tau
            sx_, sy_ = math.cos(u) * R * rx, math.sin(u) * R * ry
            glow(c, sx_, sy_, 22, WARM, .9, core=.7)
        c.restore()
    # heartbeat pulses entering from below
    beat = (t % 1.1) / 1.1
    c.drawCircle(cx, cy, R * (.1 + beat * 2.2), paint(AMBER, (1 - beat) ** 2 * .45 * band, w=3, add=True))

def organic(c, t, cx, cy, S, band):
    # ancient pulse: breathing cells + beat rings
    beat_t = t % 1.1
    pulse = math.exp(-beat_t * 6) + .45 * math.exp(-max(0, beat_t - .22) * 7) * (beat_t > .22)
    for k in range(7):
        age = ((t / 1.1 - k * .0) - math.floor(t / 1.1) + k) % 7
        a_ = ((t * .9 + k / 7) % 1)
        c.drawCircle(cx, cy, S * (60 + a_ * 700), paint(AMBER, (1 - a_) ** 2 * .42, w=2.5, add=True))
    g = rng(97)
    for i in range(22):
        ang = g.uniform(0, math.tau); r = g.uniform(110, 420) * S
        rr = g.uniform(30, 90) * S * (1 + .1 * math.sin(t * 1.7 + i) + .18 * pulse)
        x, y = cx + math.cos(ang + t * .03 * (1 + i % 3)) * r, cy + math.sin(ang + t * .03 * (1 + i % 3)) * r
        pts = [(x + math.cos(u) * rr * (1 + .12 * math.sin(u * 3 + t + i)), y + math.sin(u) * rr * (1 + .12 * math.cos(u * 2 - t + i))) for u in np.linspace(0, math.tau, 26)]
        poly(c, pts, (255, 140, 70), .42, 1.8, closed=True)
        glow(c, x, y, rr * .55, EMBER, .22)
        dot(c, x, y, 3 * S, GOLD, .8)
    glow(c, cx, cy, (210 + 90 * pulse) * S, AMBER, .75 * band, core=.4)
    glow(c, cx, cy, 70 * S * (1 + .4 * pulse), WARM, .9, core=.9)
    # ECG
    yb = cy + 360 * S
    pts = []
    for i in range(0, 121):
        x = i * W / 120
        tt = (t * 1.0 - x / W * 3.0) % 1.1 / 1.1
        yv = 0.0
        if .10 < tt < .16: yv = -34 * math.sin((tt - .10) / .06 * math.pi)
        elif .20 < tt < .24: yv = 130 * (tt - .20) / .04 - 0
        elif .24 <= tt < .28: yv = 130 - 210 * (tt - .24) / .04
        elif .28 <= tt < .32: yv = -80 + 80 * (tt - .28) / .04
        elif .45 < tt < .60: yv = -26 * math.sin((tt - .45) / .15 * math.pi)
        pts.append((x, yb - yv))
    poly(c, pts, AMBER, .9, 3.2); poly(c, pts, EMBER, .22, 12)

def scene6(c, t):
    vgrad(c, 0, H, [(0, (3, 5, 14)), (.5, (4, 5, 10)), (1, (9, 5, 4))])
    merge = smooth(8.4, 11.6, t)
    band = 1.0 - .0 * merge
    # TOP: planetary system, zoom out
    zt = lerp(1.7, .78, ease_io(t / 12))
    pa = 1 - smooth(10.2, 12.8, t)
    c.save(); c.clipRect(skia.Rect(0, 0, W, 960 + 480 * merge * 0))
    with layer(c, pa):
        planet(c, t, 540, 900 - 40 * merge, 430 * zt * (1 - .35 * merge), band)
    c.restore()
    # BOTTOM: human pulse, zoom in
    zb = lerp(.8, 1.55, ease_io(t / 12))
    c.save(); c.clipRect(skia.Rect(0, 960, W, H))
    organic(c, t, 540, 1440 - 60 * merge, zb, band)
    c.restore()
    # seam + ruler
    sa = smooth(.2, 1.0, t) * (1 - smooth(8.4, 10.4, t))
    line(c, 40, 960, W - 40, 960, WARM, .75 * sa, 2.0)
    for i in range(-24, 25):
        x = 540 + i * 20 + (t * 14) % 20
        hgt = 14 if i % 5 == 0 else 7
        line(c, x, 960 - hgt, x, 960 - 1, ICE, .5 * sa * (1 - abs(i) / 28), 1.5)
        x = 540 + i * 20 - (t * 14) % 20
        line(c, x, 962, x, 962 + hgt, AMBER, .5 * sa * (1 - abs(i) / 28), 1.5)
    for k in range(9):
        beat = (t % 1.1) / 1.1
    pb = math.exp(-(t % 1.1) * 5)
    glow(c, 540, 960, 520, WARM, .22 * pb * sa, core=.2)
    # readouts
    ex_t = 7 + 2 * ease_io(t / 12)
    ex_b = 0 - 3 * ease_io(t / 12)
    text(c, f"PLANETARY  10^{ex_t:4.1f} m", 60, 925, 20, CYAN, .8 * sa, "mono", 4, "l")
    text(c, f"HUMAN  10^{ex_b:+4.1f} m", 60, 1000, 20, AMBER, .8 * sa, "mono", 4, "l")
    label(c, "05", "PARADOX", t, .6, 13.0, WARM)
    kinetic(c, [("So ", WARM), ("far-reaching", CYAN), (".", WARM)], CX, 830, 62, t, 2.0, 6.6, "InterDisplay-Light")
    kinetic(c, [("So ", WARM), ("fragile", AMBER), (".", WARM)], CX, 1100, 62, t, 3.0, 6.6, "InterDisplay-Light")
    kinetic(c, [("Same ", WARM), ("species", GOLD), (".", WARM)], CX, 790, 70, t, 7.0, 9.4, "InterDisplay-Light", tracking=2)
    kinetic(c, [("What do we do", WARM)], CX, 920, 70, t, 9.9, 13.3, "InterDisplay-Light")
    kinetic(c, [("with ", WARM), ("what we've built", GOLD), ("?", WARM)], CX, 1010, 70, t, 10.5, 13.3, "InterDisplay-Light")

# ======================================================================
# SCENE 7  -  CHOICE & SEAMLESS LOOP (local 0-12 s)
# ======================================================================
_TH = None
def _threads():
    global _TH
    if _TH:
        return _TH
    g = rng(101)
    TH = []
    palette = [AMBER, CYAN, VIOLET, GOLD, ICE, (255, 120, 150), WARM]
    for i in range(56):
        side = int(g.integers(4))
        if side == 0: s = (-80, g.uniform(0, H))
        elif side == 1: s = (W + 80, g.uniform(0, H))
        elif side == 2: s = (g.uniform(0, W), -80)
        else: s = (g.uniform(0, W), H + 80)
        TH.append(dict(s=s, col=palette[i % len(palette)], y=g.uniform(150, 1770), amp=g.uniform(40, 220), f=g.uniform(.6, 1.8),
                       ph=g.uniform(0, 6.28), sw=g.uniform(.2, .9) * (1 if i % 2 else -1), w=g.uniform(1.2, 2.8), sp=g.uniform(.05, .14)))
    _TH = TH
    return TH

def scene7(c, t):
    TH = _threads()
    conv = smooth(2.8, 7.4, t)
    retract = smooth(7.2, 9.7, t)
    # background warmth as the threads gather
    warm = smooth(3.5, 8.0, t) * (1 - smooth(8.6, 10.4, t))
    n = 44
    for th in TH:
        pts = []
        for j in range(n + 1):
            u = j / n
            # calm drifting ribbon
            x1 = -60 + u * (W + 120)
            y1 = th["y"] + th["amp"] * math.sin(u * math.tau * th["f"] + th["ph"] + t * .4) * math.sin(math.pi * u) + 40 * math.sin(t * .3 + th["ph"])
            # converging curve: start point -> centre with a spiral bend
            sx, sy = th["s"]
            bend = th["sw"] * (1 - u) * 260
            ang = math.atan2(960 - sy, 540 - sx) + math.pi / 2
            x2 = lerp(sx, 540, u ** .9) + math.cos(ang) * bend * math.sin(math.pi * u)
            y2 = lerp(sy, 960, u ** .9) + math.sin(ang) * bend * math.sin(math.pi * u)
            pts.append((lerp(x1, x2, conv), lerp(y1, y2, conv)))
        # retraction: tail runs toward the centre (curve end)
        k0 = int(retract * n)
        seg = pts[k0:]
        if len(seg) < 2:
            continue
        colr = mix(th["col"], WARM if conv > .5 else th["col"], conv * .75)
        al = (.55 + .25 * math.sin(t + th["ph"])) * (1 - smooth(9.4, 10.2, t))
        poly(c, seg, colr, al, th["w"])
        poly(c, seg, colr, al * .25, th["w"] * 5)
        u = (t * th["sp"] * (1 + conv * 3) + th["ph"]) % 1
        q = pts[min(n, max(k0, int(u * n)))]
        glow(c, q[0], q[1], 20 + 10 * conv, colr, al * .9, core=.5)
    # central glow: grows as the threads arrive, then condenses into the opening spark
    gR = 90 + 520 * conv
    shrink = smooth(8.2, 10.2, t)
    fade_c = 1 - smooth(9.6, 11.3, t)
    glow(c, CX, CY, lerp(gR, 80, shrink), AMBER, (.15 + .55 * conv) * (1 - .3 * shrink) * fade_c, core=.3)
    glow(c, CX, CY, lerp(gR * .4, 40, shrink), GOLD, (.25 + .7 * conv * (1 - shrink * .4)) * fade_c, core=.7)
    # the eye re-forms: identical to frame 0 of the video
    build = smooth(9.3, 11.5, t)
    if build > 0:
        draw_eye(c, 1.0, build, 1.0, 0)
    else:
        pass
    # type (all gone before the loop point)
    label(c, "06", "CHOICE", t, .6, 8.0, AMBER)
    kinetic(c, [("Every life is a ", WARM), ("thread", AMBER), (".", WARM)], CX, 1700, 62, t, .6, 3.8, "InterDisplay-Light")
    kinetic(c, [("Together, we ", WARM), ("choose", AMBER)], CX, 1700, 62, t, 4.5, 7.6, "InterDisplay-Light")
    kinetic(c, [("what comes next.", WARM)], CX, 1776, 62, t, 5.0, 7.6, "InterDisplay-Light")
