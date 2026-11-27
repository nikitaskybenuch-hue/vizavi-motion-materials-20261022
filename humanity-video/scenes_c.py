"""v2: new HOOK (0-7 s) and new FINALE (72-90 s, local 0-18 s)."""
import math
import numpy as np
import skia
from engine import *
import scenes_a as A
import scenes_b as B
from scenes_a import vgrad, draw_eye, points

SCRAMBLE = "0123456789#?%&$"

def scramble(t, n, seed=0, rate=16):
    g = np.random.default_rng(int(t * rate) * 977 + seed)
    return "".join(SCRAMBLE[int(v)] for v in g.integers(0, len(SCRAMBLE), n))

def fmt_int(v):
    return f"{int(round(v)):,}"

# ======================================================================
# HOOK  (0-7 s)
# ======================================================================
RULER_Y = 1190
RX0, RX1 = 90, 990

def rx(years_ago):
    return RX0 + (RX1 - RX0) * (1 - years_ago / 300000.0)

def padlock(c, x, y, s, color, a):
    body = skia.RRect.MakeRectXY(skia.Rect(x - 13 * s, y - 2 * s, x + 13 * s, y + 20 * s), 4 * s, 4 * s)
    c.drawRRect(body, paint(color, a, add=True))
    sh = skia.Path()
    sh.moveTo(x - 8 * s, y - 2 * s); sh.lineTo(x - 8 * s, y - 10 * s)
    sh.arcTo(skia.Rect(x - 8 * s, y - 22 * s, x + 8 * s, y - 2 * s), 180, 180, False)
    sh.lineTo(x + 8 * s, y - 2 * s)
    c.drawPath(sh, paint(color, a, w=3.2 * s, add=True))

def hook(c, t):
    # camera: slow roll after the pull-back so the cosmos keeps moving
    rot = 0.0 if t < 1.7 else 1.1 * (t - 1.7)
    with cam(c, 1.0, rot):
        A.scene1(c, t, title=False)
    # ---- 300,000 YEARS OF HUMANITY (slam + count-up)
    if 0.4 < t < 3.6:
        p = ease_out_cubic((t - .42) / .45)
        out = 1 - smooth(3.0, 3.5, t)
        val = 300000 * ease_out_expo((t - .45) / 1.05)
        sc = lerp(1.4, 1.0, p)
        c.save(); c.translate(CX, 1130); c.scale(sc, sc)
        text(c, fmt_int(val), 0, 0, 176, WARM, p * out, "InterDisplay-Light", 2)
        text(c, fmt_int(val), 0, 0, 176, AMBER, p * out * .22, "InterDisplay-Light", 2, add=True)
        c.restore()
        text(c, "YEARS OF HUMANITY", CX, 1215, 30, AMBER, smooth(1.2, 1.6, t) * out, "mono", 14)
    # ---- the ruler of our whole history
    if t > 2.4:
        rp = ease_io((t - 2.4) / 1.0)
        fo = 1 - smooth(6.3, 6.9, t)
        a = fo
        x_end = RX0 + (RX1 - RX0) * rp
        line(c, RX0, RULER_Y, x_end, RULER_Y, WARM, .85 * a, 3)
        line(c, RX0, RULER_Y, x_end, RULER_Y, AMBER, .22 * a, 12)
        for k in range(7):
            xk = RX0 + (RX1 - RX0) * k / 6
            if xk <= x_end:
                line(c, xk, RULER_Y - 10, xk, RULER_Y + 10, WARM, .6 * a, 2)
        text(c, "300,000 YEARS AGO", RX0, RULER_Y + 48, 20, ICE, smooth(2.8, 3.3, t) * a, "mono", 3, "l")
        text(c, "NOW", RX1, RULER_Y + 48, 20, AMBER, smooth(3.3, 3.7, t) * a, "mono", 3, "r")
        marks = [("ART  50,000 YRS", 51200, 3.45, 0), ("WRITING  5,000", 5300, 3.85, 1), ("FLIGHT  1903", 123, 4.15, 2), ("INTERNET", 35, 4.45, 3)]
        for name, ya, t0, k in marks:
            pr = ease_out_cubic((t - t0) / .45)
            if pr <= 0:
                continue
            x = rx(ya)
            ly = RULER_Y - 70 - k * 72 if k else RULER_Y - 70
            if k == 0:
                ly = RULER_Y - 70
            line(c, x, RULER_Y, x, RULER_Y - (RULER_Y - ly) * pr, AMBER, .8 * a, 2)
            glow(c, x, RULER_Y, 22, AMBER, pr * a * .9, core=.6)
            tx = x if k == 0 else RX1 + 8
            text(c, name, min(tx, RX1 + 8), ly - 12, 27, WARM, pr * a, "mono", 3, "c" if k == 0 else "r")
        # the sliver
        sp = smooth(4.9, 5.7, t)
        if sp > 0:
            pul = .6 + .4 * math.sin(t * 7)
            c.drawRect(skia.Rect(rx(5300), RULER_Y - 9, RX1, RULER_Y + 9), paint(AMBER, (.55 + .3 * pul) * sp * a, add=True))
            glow(c, (rx(5300) + RX1) / 2, RULER_Y, 90, AMBER, .6 * sp * a)
            text(c, "98% OF OUR STORY", CX, RULER_Y + 125, 46, WARM, sp * a, "InterDisplay-Light", 1)
            text(c, "HAPPENED BEFORE WRITING", CX, RULER_Y + 182, 46, WARM, sp * a, "InterDisplay-Light", 1)
    # ---- the locked number (open loop)
    if t > 4.3:
        lp = ease_out_cubic((t - 4.3) / .5)
        fly = ease_io((t - 6.1) / .8)
        cx_, cy_ = lerp(CX, 828, fly), lerp(560, 150, fly)
        s = lerp(1.0, .30, fly)
        fo = 1 - smooth(6.7, 7.0, t)
        a = lp * fo
        w_, h_ = 640 * s, 190 * s
        rr = skia.RRect.MakeRectXY(skia.Rect(cx_ - w_ / 2, cy_ - h_ / 2, cx_ + w_ / 2, cy_ + h_ / 2), 26 * s, 26 * s)
        c.drawRRect(rr, paint((8, 8, 14), .55 * a))
        c.drawRRect(rr, paint(AMBER, .85 * a, w=2.4, add=True))
        c.drawRRect(rr, A.blur_paint(AMBER, .35 * a, 8, 10))
        text(c, "THE LAST NUMBER", cx_, cy_ - 44 * s, 24 * s + 1, AMBER, a, "mono", 8 * s, "c")
        padlock(c, cx_ - 220 * s, cy_ + 4 * s, 2.0 * s, AMBER, a)
        text(c, scramble(t, 5, 3, 14), cx_ + 40 * s, cy_ + 50 * s, 96 * s, WARM, a * .95, "InterDisplay-ExtraLight", 6 * s, "c")

# ======================================================================
# FINALE  (local 0-18 s  ==  global 72-90 s)
# ======================================================================
GRID = [(CX + (k - 2) * 112, CY + (r - 1) * 112) for r in range(3) for k in range(5)]   # 15 dots, centre = index 7

def finale(c, t):
    TH = B._threads()
    conv = smooth(.4, 4.0, t)
    retract = smooth(4.2, 5.6, t)
    n = 44
    for th in TH:
        pts = []
        for j in range(n + 1):
            u = j / n
            x1 = -60 + u * (W + 120)
            y1 = th["y"] + th["amp"] * math.sin(u * math.tau * th["f"] + th["ph"] + t * .4) * math.sin(math.pi * u) + 40 * math.sin(t * .3 + th["ph"])
            sx, sy = th["s"]
            bend = th["sw"] * (1 - u) * 260
            ang = math.atan2(960 - sy, 540 - sx) + math.pi / 2
            x2 = lerp(sx, 540, u ** .9) + math.cos(ang) * bend * math.sin(math.pi * u)
            y2 = lerp(sy, 960, u ** .9) + math.sin(ang) * bend * math.sin(math.pi * u)
            wj = clamp(conv * 1.7 - (1 - u) * .7)
            wj = wj * wj * (3 - 2 * wj)
            pts.append((lerp(x1, x2, wj), lerp(y1, y2, wj)))
        k0 = int(retract * n)
        seg = pts[k0:]
        if len(seg) < 2:
            continue
        colr = mix(th["col"], WARM, conv * .75)
        al = (.55 + .25 * math.sin(t + th["ph"])) * (1 - smooth(4.6, 5.6, t))
        poly(c, seg, colr, al, th["w"])
        poly(c, seg, colr, al * .25, th["w"] * 5)
        u = (t * th["sp"] * (1 + conv * 3) + th["ph"]) % 1
        q = pts[min(n, max(k0, int(u * n)))]
        glow(c, q[0], q[1], 20 + 10 * conv, colr, al * .9, core=.5)
    # converging glow, then it bursts into the 15 dots
    gR = 90 + 520 * conv
    shrink = smooth(4.2, 5.6, t)
    gl_fade = 1 - smooth(5.0, 6.4, t)
    glow(c, CX, CY, lerp(gR, 70, shrink), AMBER, (.15 + .55 * conv) * gl_fade, core=.3)
    glow(c, CX, CY, lerp(gR * .4, 36, shrink), GOLD, (.25 + .7 * conv) * gl_fade, core=.7)
    # 15 dots: 14 = everyone who lived before, 1 lit = everyone alive today
    dots_in = 4.5
    out = smooth(15.0, 16.3, t)             # the 14 fade away
    lit_fade = 1 - smooth(15.7, 16.6, t)    # the lit one hands over to the eye's pupil
    for i, (gx, gy) in enumerate(GRID):
        p = ease_out_back((t - dots_in - i * .045) / .9)
        if p <= 0:
            continue
        x, y = lerp(CX, gx, p), lerp(CY, gy, p)
        if i == 7:
            pul = .75 + .25 * math.sin(t * 4.2)
            rev = smooth(7.2, 7.9, t)
            glow(c, x, y, 70 + 40 * rev, AMBER, (.55 + .35 * rev) * pul * lit_fade, core=.5)
            c.drawCircle(x, y, 17, paint(WARM, lit_fade, add=True))
        else:
            dim = lerp(.7, .32, smooth(7.2, 8.2, t))
            glow(c, x, y, 26, ICE, .35 * dim * (1 - out))
            c.drawCircle(x, y, 10, paint(ICE, dim * (1 - out), add=True))
    if 7.6 < t < 15.5:
        a = smooth(7.6, 8.4, t) * (1 - smooth(14.6, 15.4, t))
        text(c, "EVERYONE ALIVE TODAY", CX, GRID[10][1] + 112, 21, AMBER, a, "mono", 6)
        line(c, CX, GRID[7][1] + 26, CX, GRID[10][1] + 78, AMBER, .5 * a, 1.6)
    # the eye re-forms: identical to frame 0 of the film
    build = smooth(15.9, 17.7, t)
    if build > 0:
        draw_eye(c, 1.0, build, 1.0, 0)
