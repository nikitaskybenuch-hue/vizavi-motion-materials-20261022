"""Tiny motion-graphics engine on top of skia-python.

Everything is a pure function of time, so any frame can be rendered
independently (and in parallel).
"""
import math
import numpy as np
import skia

W, H = 1080, 1920
CX, CY = W / 2, H / 2
FPS = 30
DUR = 90.0

# ---------------------------------------------------------------- palette
BG = (4, 5, 10)
AMBER = (255, 150, 48)
GOLD = (255, 205, 120)
EMBER = (255, 88, 30)
WARM = (255, 238, 215)
CYAN = (70, 205, 255)
BLUE = (80, 120, 255)
VIOLET = (160, 100, 255)
ICE = (205, 235, 255)
STONE = (120, 105, 95)

# ---------------------------------------------------------------- maths
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def lerp(a, b, t):
    return a + (b - a) * t

def smooth(a, b, x):
    t = clamp((x - a) / (b - a)) if b != a else (1.0 if x >= b else 0.0)
    return t * t * (3 - 2 * t)

def win(t, a, b, fi=0.4, fo=0.4):
    """Trapezoid window 0->1->0 : in over fi seconds after a, out over fo before b."""
    return smooth(a, a + fi, t) * (1 - smooth(b - fo, b, t))

def ease_out_expo(x):
    x = clamp(x)
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)

def ease_out_cubic(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3

def ease_in_cubic(x):
    x = clamp(x)
    return x ** 3

def ease_io(x):
    x = clamp(x)
    return 4 * x * x * x if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

def ease_out_back(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def mix(c1, c2, t):
    return tuple(lerp(a, b, t) for a, b in zip(c1, c2))

def vnoise(x, seed=0.0):
    """Cheap smooth 1D noise in roughly [-1, 1]."""
    s = seed * 12.9898
    return (math.sin(x * 1.0 + s) * .5 + math.sin(x * 2.17 + s * 1.7 + 1.3) * .3
            + math.sin(x * 4.31 + s * .6 + 2.1) * .2)

def rng(seed):
    return np.random.default_rng(seed)

# ---------------------------------------------------------------- paints
def col(c, a=1.0):
    return skia.Color(int(clamp(c[0], 0, 255)), int(clamp(c[1], 0, 255)),
                      int(clamp(c[2], 0, 255)), int(clamp(a) * 255))

_P = skia.Paint(AntiAlias=True)

def paint(c, a=1.0, w=None, add=False, cap=True):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if w is not None:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
    if add:
        p.setBlendMode(skia.BlendMode.kPlus)
    return p

def glow(c, x, y, r, color, a=1.0, core=0.0):
    """Soft additive radial glow. core = 0..1 hotter centre."""
    if a <= 0.003 or r <= 0.5:
        return
    stops = [col(mix(color, (255, 255, 255), core), a),
             col(color, a * .42), col(color, a * .12), col(color, 0)]
    sh = skia.GradientShader.MakeRadial((x, y), r, stops, [0, .22, .55, 1])
    p = skia.Paint(AntiAlias=True)
    p.setShader(sh)
    p.setBlendMode(skia.BlendMode.kPlus)
    c.drawCircle(x, y, r, p)

def dot(c, x, y, r, color, a=1.0):
    p = paint(color, a, add=True)
    c.drawCircle(x, y, r, p)

def line(c, x1, y1, x2, y2, color, a=1.0, w=2.0, add=True):
    c.drawLine(x1, y1, x2, y2, paint(color, a, w=w, add=add))

def poly(c, pts, color, a=1.0, w=2.0, add=True, closed=False):
    if len(pts) < 2:
        return
    path = skia.Path()
    path.moveTo(*pts[0])
    for q in pts[1:]:
        path.lineTo(*q)
    if closed:
        path.close()
    c.drawPath(path, paint(color, a, w=w, add=add))

def trim_poly(pts, f):
    """Return the first fraction f (0..1) of a polyline, by length."""
    if f >= 1:
        return list(pts)
    if f <= 0:
        return pts[:1]
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg)
    want = tot * f
    out = [pts[0]]
    acc = 0
    for i, s in enumerate(seg):
        if acc + s >= want:
            u = (want - acc) / s if s else 0
            out.append((lerp(pts[i][0], pts[i + 1][0], u), lerp(pts[i][1], pts[i + 1][1], u)))
            return out
        acc += s
        out.append(pts[i + 1])
    return out

def catmull(pts, n=8, closed=False):
    """Catmull-Rom smoothing of a polyline."""
    P = list(pts)
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t +
                                   (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                   (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(P[-2])
    return out

# ---------------------------------------------------------------- camera
class cam:
    """with cam(c, zoom, rot_deg, px, py): ...   (pivot = frame centre)"""
    def __init__(self, c, zoom=1.0, rot=0.0, px=0.0, py=0.0, cx=CX, cy=CY):
        self.c, self.a = c, (zoom, rot, px, py, cx, cy)
    def __enter__(self):
        z, r, px, py, cx, cy = self.a
        self.c.save()
        self.c.translate(cx, cy)
        self.c.rotate(r)
        self.c.scale(z, z)
        self.c.translate(-cx + px, -cy + py)
    def __exit__(self, *a):
        self.c.restore()

class layer:
    """with layer(c, alpha): ... composites contents at the given alpha."""
    def __init__(self, c, alpha=1.0):
        self.c, self.alpha = c, alpha
    def __enter__(self):
        if self.alpha < 0.999:
            self.c.saveLayerAlpha(None, int(clamp(self.alpha) * 255))
        else:
            self.c.save()
    def __exit__(self, *a):
        self.c.restore()

# ---------------------------------------------------------------- text
NO_TEXT = False   # when True, kinetic()/label() are skipped unless force=True
_FD = "/usr/share/fonts/opentype/inter/"
_TF = {}
def face(name):
    if name not in _TF:
        if name == "mono":
            from glob import glob
            f = (glob("/usr/share/fonts/**/JetBrainsMono-Regular*.ttf", recursive=True) or
                 glob("/usr/share/fonts/**/JetBrainsMono*.ttf", recursive=True))
            _TF[name] = skia.Typeface.MakeFromFile(f[0]) if f else skia.Typeface.MakeFromFile(_FD + "Inter-Regular.otf")
        else:
            _TF[name] = skia.Typeface.MakeFromFile(_FD + name + ".otf")
    return _TF[name]

_FONTS = {}
def font(name, size):
    k = (name, round(size, 1))
    if k not in _FONTS:
        f = skia.Font(face(name), size)
        f.setEdging(skia.Font.Edging.kSubpixelAntiAlias)
        f.setSubpixel(True)
        _FONTS[k] = f
    return _FONTS[k]

def text_width(s, name, size, tracking=0):
    f = font(name, size)
    return sum(f.measureText(ch) + tracking for ch in s) - tracking

def text(c, s, x, y, size, color=WARM, a=1.0, face_name="InterDisplay-Light", tracking=0.0,
         align="c", add=False):
    if a <= 0.005 or not s:
        return
    f = font(face_name, size)
    w = text_width(s, face_name, size, tracking)
    x0 = x - w / 2 if align == "c" else x - w if align == "r" else x
    p = paint(color, a, add=add)
    cx_ = x0
    for ch in s:
        c.drawString(ch, cx_, y, f, p)
        cx_ += f.measureText(ch) + tracking

def kinetic(c, segs, x, y, size, t, t_in, t_out, face_name="InterDisplay-Light",
            tracking=0.0, stagger=0.028, rise=22, fade_out=0.5, a=1.0, add=False, align="c", force=False, outline=0):
    """Per-character staggered reveal. segs = [(string, color), ...]."""
    if NO_TEXT and not force:
        return
    if t < t_in - 0.01 or t > t_out + fade_out:
        return
    chars = [(ch, cc) for s, cc in segs for ch in s]
    f = font(face_name, size)
    full = "".join(ch for ch, _ in chars)
    w = text_width(full, face_name, size, tracking)
    x0 = x - w / 2 if align == "c" else x
    outp = 1 - smooth(t_out, t_out + fade_out, t)
    cx_ = x0
    for i, (ch, cc) in enumerate(chars):
        ti = t_in + i * stagger
        pr = ease_out_cubic((t - ti) / 0.55)
        al = pr * outp * a
        if al > 0.005 and ch != " ":
            if outline:
                po = paint((0, 0, 0), al * .9, w=outline)
                c.drawString(ch, cx_, y + (1 - pr) * rise, f, po)
            p = paint(cc, al, add=add)
            c.drawString(ch, cx_, y + (1 - pr) * rise, f, p)
        cx_ += f.measureText(ch) + tracking

def label(c, idx, name, t, t_in, t_out, color=AMBER, y=150, force=False):
    if NO_TEXT and not force:
        return
    """Chapter tag: '01  ———  ORIGINS' in tracked mono, with a drawing rule."""
    if t < t_in or t > t_out + 0.6:
        return
    p_in = ease_out_cubic((t - t_in) / 0.8)
    p_out = 1 - smooth(t_out, t_out + 0.5, t)
    a = p_in * p_out
    text(c, idx, 96, y, 24, color, a, "mono", 5, "l")
    L = 70 * p_in
    line(c, 156, y - 8, 156 + L, y - 8, color, a * .7, 1.6, add=False)
    text(c, name, 156 + 70 + 18, y, 24, WARM, a * .9, "mono", 6, "l")

# ---------------------------------------------------------------- post
class Post:
    """Holds reusable surfaces; bloom + vignette + grain."""
    def __init__(self):
        self.main = skia.Surface(W, H)
        self.s4 = skia.Surface(W // 4, H // 4)
        self.s4b = skia.Surface(W // 4, H // 4)
        self.s8 = skia.Surface(W // 8, H // 8)
        self.s8b = skia.Surface(W // 8, H // 8)
        g = rng(7)
        self.noise = []
        for k in range(6):
            n = g.normal(1.7, 1.5, (H, W)).clip(0, 6).astype(np.uint8)
            rgba = np.stack([n, n, n, np.full_like(n, 255)], -1)
            self.noise.append(skia.Image.fromarray(rgba, skia.ColorType.kBGRA_8888_ColorType))
        self.lin = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        sh = skia.GradientShader.MakeRadial(
            (CX, CY + 40), 1250, [col((0, 0, 0), 0), col((0, 0, 0), 0), col((0, 0, 0), .62)], [0, .5, 1])
        self.vig = skia.Paint(Shader=sh)

    @staticmethod
    def _down(src_img, dst, sx, sigma, lin):
        cv = dst.getCanvas()
        cv.clear(skia.ColorBLACK)
        cv.save()
        cv.scale(sx, sx)
        cv.drawImage(src_img, 0, 0, lin)
        cv.restore()

    def finish(self, frame_idx, bloom=1.0):
        img = self.main.makeImageSnapshot()
        # bloom tier 1 (1/4 res)
        self._down(img, self.s4, .25, 0, self.lin)
        i4 = self.s4.makeImageSnapshot()
        cv = self.s4b.getCanvas(); cv.clear(skia.ColorBLACK)
        cv.drawImage(i4, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(5, 5)))
        b4 = self.s4b.makeImageSnapshot()
        # tier 2 (1/8 res, wide)
        self._down(i4, self.s8, .5, 0, self.lin)
        i8 = self.s8.makeImageSnapshot()
        cv = self.s8b.getCanvas(); cv.clear(skia.ColorBLACK)
        cv.drawImage(i8, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(7, 7)))
        b8 = self.s8b.makeImageSnapshot()
        c = self.main.getCanvas()
        add = skia.Paint(BlendMode=skia.BlendMode.kPlus)
        add.setAlphaf(.85 * bloom)
        c.save(); c.scale(4, 4); c.drawImage(b4, 0, 0, self.lin, add); c.restore()
        add.setAlphaf(.9 * bloom)
        c.save(); c.scale(8, 8); c.drawImage(b8, 0, 0, self.lin, add); c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), self.vig)
        # grain / dither
        gp = skia.Paint(BlendMode=skia.BlendMode.kPlus)
        c.drawImage(self.noise[frame_idx % 6], 0, 0, skia.SamplingOptions(), gp)
        return self.main.makeImageSnapshot().toarray()

    def begin(self):
        c = self.main.getCanvas()
        c.clear(skia.Color(*BG, 255))
        return c
