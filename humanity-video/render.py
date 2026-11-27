"""Compositor + parallel renderer.  python render.py all | python render.py still <t>..."""
import sys, os, subprocess, time
import numpy as np
import skia
from engine import *
import scenes_a as A
import scenes_b as B

STARTS = [0, 2, 14, 28, 46, 64, 78, 90]
SCENES = [A.scene1, A.scene2, A.scene3, B.scene4, B.scene5, B.scene6, B.scene7]
D = 0.45

def _plus_layer(c, alpha):
    p = skia.Paint(BlendMode=skia.BlendMode.kPlus)
    p.setAlphaf(clamp(alpha))
    c.saveLayer(None, p)

def draw_scene(c, i, gt, zoom=1.0, rot=0.0, alpha=1.0, plus=False):
    if alpha <= 0.003:
        return
    if plus:
        _plus_layer(c, alpha)
    elif alpha < .999:
        c.saveLayerAlpha(None, int(alpha * 255))
    else:
        c.save()
    with cam(c, zoom, rot):
        SCENES[i](c, gt - STARTS[i])
    c.restore()

def compose(c, gt):
    i = max(k for k in range(7) if STARTS[k] <= gt)
    # incoming transition (at the start of scene i)?
    if i > 0 and gt < STARTS[i] + D:
        b = STARTS[i]
        d = (D if i != 1 else .3)
        p = smooth(b - d, b + d, gt)
        draw_scene(c, i - 1, gt, 1 + .55 * ease_in_cubic(p), -2.5 * ease_in_cubic(p), 1 - p)
        draw_scene(c, i, gt, 1.45 - .45 * ease_out_cubic(p), 2.0 * (1 - ease_out_cubic(p)), p, plus=True)
        if i == 1:   # the spark becomes fire: amber flare covers the cut
            fa = math.exp(-((gt - 2.0) / .16) ** 2)
            glow(c, CX, CY, 1300, AMBER, .9 * fa, core=.55)
        return
    # outgoing transition (end of scene i)
    if i < 6 and gt > STARTS[i + 1] - D:
        b = STARTS[i + 1]
        d = (D if i + 1 != 1 else .3)
        p = smooth(b - d, b + d, gt)
        draw_scene(c, i, gt, 1 + .55 * ease_in_cubic(p), -2.5 * ease_in_cubic(p), 1 - p)
        draw_scene(c, i + 1, gt, 1.45 - .45 * ease_out_cubic(p), 2.0 * (1 - ease_out_cubic(p)), p, plus=True)
        if i + 1 == 1:
            fa = math.exp(-((gt - 2.0) / .16) ** 2)
            glow(c, CX, CY, 1300, AMBER, .9 * fa, core=.55)
        return
    draw_scene(c, i, gt)

def frame(post, n):
    gt = n / FPS
    c = post.begin()
    compose(c, gt)
    # a touch more bloom for the hook & finale
    return post.finish(n, bloom=1.0)

def render_range(args):
    a, b, path = args
    post = Post()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", "-g", "30",
           "-movflags", "+faststart", path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for n in range(a, b):
        pr.stdin.write(frame(post, n).tobytes())
        if (n - a) % 60 == 0:
            print(f"[{a}-{b}] {n - a}/{b - a}  {time.time() - t0:.0f}s", flush=True)
    pr.stdin.close(); pr.wait()
    return path

if __name__ == "__main__":
    mode = sys.argv[1]
    out = os.environ.get("OUT", "/tmp/hum")
    os.makedirs(out, exist_ok=True)
    if mode == "still":
        from PIL import Image
        post = Post()
        for t in sys.argv[2:]:
            n = int(float(t) * FPS)
            arr = frame(post, n)
            Image.fromarray(arr[:, :, [2, 1, 0]]).resize((405, 720), Image.LANCZOS).save(f"{out}/f_{n:04d}.png")
    elif mode == "all":
        from multiprocessing import Pool
        total = int(DUR * FPS)
        K = 12
        edges = [round(total * k / K) for k in range(K + 1)]
        jobs = [(edges[k], edges[k + 1], f"{out}/chunk_{k:02d}.mp4") for k in range(K)]
        with Pool(4) as p:
            for r in p.imap(render_range, jobs):
                print("done", r, flush=True)
        with open(f"{out}/list.txt", "w") as f:
            for j in jobs:
                f.write(f"file '{j[2]}'\n")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt",
                               "-c", "copy", f"{out}/video_silent.mp4"])
        print("video_silent.mp4 ready")
