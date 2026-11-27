"""v2 typography layer: captions (from vo.json), HUD chips, stat cards, mystery-number badge, CTA, progress."""
import json, math, os
import skia
from engine import *
from scenes_a import vgrad
from scenes_c import scramble, fmt_int, padlock

HERE = os.path.dirname(os.path.abspath(__file__))
VO = json.load(open(os.path.join(HERE, "vo.json")))

# chapter chips: (t_in, t_out, index, name, colour)
CHIPS = [(7.6, 17.6, "01", "FIRE  ·  50,000+ YEARS AGO", AMBER), (18.5, 30.6, "02", "MEMORY  ·  5,000 YEARS AGO", GOLD),
         (31.5, 45.6, "03", "SPEED  ·  1903 → TODAY", GOLD), (46.5, 59.6, "04", "NETWORK  ·  NOW", CYAN),
         (60.5, 71.6, "05", "PARADOX  ·  TODAY", WARM)]

# stat cards: (t_in, t_out, value or None, formatter, big-text, descriptor, colour, y, size)
STATS = [
    (14.4, 18.0, 50000, lambda v: fmt_int(v) + "+", "YEARS  ·  OLDEST KNOWN CAVE PAINTINGS", AMBER, 1240, 118),
    (25.0, 28.5, 5000, lambda v: fmt_int(v), "YEARS AGO  ·  WRITING IS INVENTED", GOLD, 1240, 118),
    (37.3, 40.4, 12, lambda v: f"{int(round(v))} SEC", "FIRST POWERED FLIGHT  ·  1903", GOLD, 1240, 118),
    (40.5, 43.5, 66, lambda v: f"{int(round(v))} YEARS", "FROM FIRST FLIGHT TO THE MOON  ·  1969", GOLD, 1240, 118),
    (43.8, 46.4, 57, lambda v: f"{int(round(v))}%", "OF HUMANITY NOW LIVES IN CITIES", GOLD, 1240, 118),
    (49.2, 52.2, 5, lambda v: f"{v:.0f}+ BILLION", "PEOPLE ARE ONLINE", CYAN, 1240, 118),
    (62.8, 67.6, 96, lambda v: f"{int(round(v))}%", "OF ALL MAMMALS, BY WEIGHT:  HUMANS + LIVESTOCK", WARM, 1240, 118),
    (72.6, 76.4, 117, lambda v: f"{int(round(v))} BILLION", "HUMANS HAVE EVER LIVED  (ESTIMATE)", WARM, 620, 120),
    (76.6, 79.2, 8, lambda v: f"{v:.0f} BILLION", "ALIVE RIGHT NOW", AMBER, 620, 120),
    (79.4, 82.4, None, None, "1 IN 15", "OF EVERYONE WHO EVER LIVED IS ALIVE TODAY", AMBER, 640, 190),
]
REVEAL_T = 79.4
CTA_T0, CTA_T1 = 82.4, 89.85

def segs_of(cap, accent):
    out = []
    for i, part in enumerate(cap.split("*")):
        if part:
            out.append((part, accent if i % 2 else WARM))
    return out

def wrap(cap, maxc=25):
    """split a '*accent*' caption into lines of <= maxc chars; a word is a list of (text, accent) chunks"""
    words, prev_open = [], False
    for i, part in enumerate(cap.split("*")):
        acc = i % 2 == 1
        for k, w in enumerate(part.split(" ")):
            if w == "":
                continue
            if k == 0 and part[:1] != " " and words and i > 0 and prev_open:
                words[-1].append((w, acc))
            else:
                words.append([(w, acc)])
        prev_open = part != "" and part[-1] != " "
    lines, cur, n = [], [], 0
    for w in words:
        L = sum(len(x[0]) for x in w)
        if cur and n + 1 + L > maxc:
            lines.append(cur); cur, n = [], 0
        cur.append(w); n += L + (1 if n else 0)
    if cur:
        lines.append(cur)
    return lines

def accent_for(t):
    if t < 18: return AMBER
    if t < 31: return GOLD
    if t < 46: return GOLD
    if t < 60: return CYAN
    return AMBER

def captions(c, t):
    """TikTok-style: big bold white text with outline, upper-middle of the frame (clear of the bottom UI)."""
    starts = [x["t0"] for x in VO if x["cap"]]
    for v in VO:
        if not v["cap"]:
            continue
        t0, t1 = v["t0"], v["t0"] + v["dur"] + .1
        nxt = min([s for s in starts if s > t0 + .01] + [1e9])
        t1 = min(t1, nxt - .1)              # never overlap the next caption
        fade = clamp(nxt - t1 - .02, .1, .35)
        if t < t0 - .05 or t > t1 + fade + .05:
            continue
        lines = wrap(v["cap"], 21)
        ac = accent_for(t0)
        env = smooth(t0 - .05, t0 + .25, t) * (1 - smooth(t1, t1 + fade, t))
        vgrad(c, 300, 840, [(0, (0, 0, 0), 0), (.3, (0, 0, 0), .42 * env), (.75, (0, 0, 0), .42 * env), (1, (0, 0, 0), 0)])
        for k, ln in enumerate(lines):
            segs = []
            for wi, word in enumerate(ln):
                for (txt, a) in word:
                    segs.append((txt, ac if a else WARM))
                if wi < len(ln) - 1:
                    segs.append((" ", WARM))
            kinetic(c, segs, CX, 500 + k * 88, 68, t, t0 + k * .12, t1, "InterDisplay-Bold",
                    stagger=.016, rise=20, fade_out=fade, force=True, outline=12)

def chips(c, t):
    for (a, b, idx, name, colr) in CHIPS:
        label(c, idx, name, t, a, b, colr, 215, force=True)

def badge(c, t):
    if t < 6.8:
        return
    a_in = smooth(6.8, 7.5, t)
    if t < REVEAL_T:
        a = a_in
        text(c, "THE NUMBER", 984, 215, 22, AMBER, a, "mono", 5, "r")
        text(c, scramble(t, 5, 5, 12), 984, 262, 40, WARM, a * .9, "InterDisplay-Light", 5, "r")
        padlock(c, 984 - text_width(scramble(t, 5, 5, 12), "InterDisplay-Light", 38, 5) - 34, 236, .9, AMBER, a)
    else:
        u = t - REVEAL_T
        a = 1 - smooth(4.2, 5.0, u)
        pop = ease_out_back(u / .35)
        glow(c, 900, 240, 170 * (1 - clamp(u / 1.6) * .5), AMBER, .8 * (1 - smooth(.3, 1.6, u)), core=.6)
        text(c, "THE NUMBER  ·  UNLOCKED", 984, 215, 22, AMBER, a, "mono", 5, "r")
        text(c, "1 IN 15", 984, 268, 42 * clamp(pop, .2, 1.1), WARM, a, "InterDisplay-Medium", 3, "r")

def stat(c, t, a, b, val, fm, big, desc, colr, y, size):
    if t < a or t > b:
        return
    p = ease_out_cubic((t - a) / .6)
    out = 1 - smooth(b - .35, b, t)
    al = p * out
    if val is not None:
        s = fm(val * ease_out_expo((t - a) / 1.0))
    else:
        s = big
    pp = skia.Paint(AntiAlias=True, Color=col((0, 0, 0), .66 * al))
    pp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 34))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX - 430, y - size * .95, CX + 430, y + 112), 60, 60), pp)
    sc = lerp(1.18, 1.0, p)
    c.save(); c.translate(CX, y); c.scale(sc, sc)
    text(c, s, 0, 0, size, colr if size > 150 else WARM, al, "InterDisplay-Light", 1)
    text(c, s, 0, 0, size, colr, al * .35, "InterDisplay-Light", 1, add=True)
    c.restore()
    w = 180 * p
    line(c, CX - w, y + 34, CX + w, y + 34, colr, .7 * al, 2, add=True)
    text(c, desc, CX, y + 82, 28, WARM, al, "mono", 3)

def cta(c, t):
    if t < CTA_T0 or t > CTA_T1 + .2:
        return
    fo = 1 - smooth(CTA_T1 - .6, CTA_T1, t)
    kinetic(c, [("WHAT CHANGED", WARM)], CX, 380, 84, t, CTA_T0 + .05, CTA_T1 - .5, "InterDisplay-SemiBold",
            tracking=2, stagger=.03, fade_out=.5, force=True)
    kinetic(c, [("US ", WARM), ("MOST?", AMBER)], CX, 480, 84, t, CTA_T0 + .35, CTA_T1 - .5, "InterDisplay-SemiBold",
            tracking=2, stagger=.03, fade_out=.5, force=True)
    opts = [("A", "FIRE", 84.9, AMBER), ("B", "WRITING", 85.65, GOLD), ("C", "FLIGHT", 86.4, ICE), ("D", "THE INTERNET", 87.05, CYAN)]
    for i, (L, name, t0, colr) in enumerate(opts):
        p = ease_out_back((t - t0) / .45)
        if p <= 0:
            continue
        x0 = 130 + (i % 2) * 420
        y0 = 1250 + (i // 2) * 125
        w, h = (380 if i != 3 else 400), 96
        sc = clamp(p, 0, 1.08)
        c.save(); c.translate(x0 + w / 2, y0 + h / 2); c.scale(sc, sc)
        rr = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), 48, 48)
        c.drawRRect(rr, paint((10, 10, 18), .6 * fo))
        c.drawRRect(rr, paint(colr, .9 * fo, w=2.4, add=True))
        c.drawRRect(rr, A_blur(colr, .3 * fo))
        text(c, L, -w / 2 + 52, 14, 40, colr, fo, "InterDisplay-SemiBold", 0, "c")
        text(c, name, -w / 2 + 100, 12, 30, WARM, fo, "InterDisplay-Medium", 2, "l")
        c.restore()
    k = smooth(87.6, 88.2, t) * fo
    text(c, "TYPE YOUR LETTER IN THE COMMENTS", CX, 1465, 30, AMBER, k, "mono", 3)
    text(c, "FOLLOW FOR MORE  ·  SHARE IF YOU FELT IT", CX, 1520, 25, WARM, k * .85, "mono", 3)

def A_blur(colr, a):
    from scenes_a import blur_paint
    return blur_paint(colr, a, 10, 10)

def overlay(c, t):
    # legibility scrims
    vgrad(c, 0, 280, [(0, (0, 0, 0), .45), (1, (0, 0, 0), 0)])
    if t > 7.0:
        chips(c, t)
    badge(c, t)
    for s in STATS:
        if len(s) == 8:
            a, b, val, fm, desc, colr, y, size = s; big = None
        else:
            a, b, val, fm, big, desc, colr, y, size = s
        stat(c, t, a, b, val, fm, big, desc, colr, y, size)
    captions(c, t)
    cta(c, t)
    # the flash when the number unlocks
    if REVEAL_T < t < REVEAL_T + .5:
        glow(c, CX, CY, 1200, AMBER, .35 * (1 - (t - REVEAL_T) / .5), core=.5)
