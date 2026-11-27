"""v2 compositor: chapters with speed maps + overlay.  60 fps.
   python render2.py still <t>... | python render2.py all"""
import sys, os, subprocess, time
import numpy as np
import skia
import engine
from engine import *
engine.NO_TEXT = True            # scene-internal captions are replaced by overlay.py
import scenes_a as A, scenes_b as B, scenes_c as C
import overlay as O

FPS2 = 60
TOTAL = 90.0
# (start, end, scene fn, speed)  speed = original_scene_seconds / allotted_seconds
CH = [(0, 7, C.hook, 1.0), (7, 18, A.scene2, 12 / 11), (18, 31, A.scene3, 14 / 13), (31, 46, B.scene4, 18 / 15),
      (46, 60, B.scene5, 18 / 14), (60, 72, B.scene6, 14 / 12), (72, 90, C.finale, 1.0)]
D = .45

def _plus(c, alpha):
    p = skia.Paint(BlendMode=skia.BlendMode.kPlus); p.setAlphaf(clamp(alpha)); c.saveLayer(None, p)

def draw_ch(c, i, gt, zoom=1.0, rot=0.0, alpha=1.0, plus=False):
    if alpha <= .003:
        return
    if plus: _plus(c, alpha)
    elif alpha < .999: c.saveLayerAlpha(None, int(alpha * 255))
    else: c.save()
    st, en, fn, sp = CH[i]
    with cam(c, zoom, rot):
        fn(c, (gt - st) * sp)
    c.restore()

def flare(c, gt):
    fa = math.exp(-((gt - 7.0) / .17) ** 2)
    if fa > .003:
        glow(c, CX, CY, 1300, AMBER, .9 * fa, core=.55)

def compose(c, gt):
    i = max(k for k in range(len(CH)) if CH[k][0] <= gt)
    for (j, b) in ((i, CH[i][0]), (i + 1, CH[i + 1][0] if i + 1 < len(CH) else None)):
        if b is None or j == 0:
            continue
        d = .3 if j == 1 else D
        if abs(gt - b) < d:
            p = smooth(b - d, b + d, gt)
            draw_ch(c, j - 1, gt, 1 + .55 * ease_in_cubic(p), -2.5 * ease_in_cubic(p), 1 - p)
            draw_ch(c, j, gt, 1.45 - .45 * ease_out_cubic(p), 2.0 * (1 - ease_out_cubic(p)), p, plus=True)
            if j == 1: flare(c, gt)
            return
    draw_ch(c, i, gt)

def frame(post, n):
    gt = n / FPS2
    c = post.begin()
    compose(c, gt)
    O.overlay(c, gt)
    return post.finish(n)

def render_range(args):
    a, b, path = args
    post = Post()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS2),
           "-i", "-", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
           "-c:v", "libx264", "-preset", "slower", "-crf", "15", "-profile:v", "high", "-level", "4.2",
           "-maxrate", "32M", "-bufsize", "64M", "-g", "120", "-bf", "3",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for n in range(a, b):
        pr.stdin.write(frame(post, n).tobytes())
        if (n - a) % 120 == 0:
            print(f"[{a}-{b}] {n - a}/{b - a} {time.time() - t0:.0f}s", flush=True)
    pr.stdin.close(); pr.wait()
    return path

if __name__ == "__main__":
    out = os.environ.get("OUT", "/tmp/hum2")
    os.makedirs(out, exist_ok=True)
    if sys.argv[1] == "still":
        from PIL import Image
        post = Post()
        for t in sys.argv[2:]:
            n = int(round(float(t) * FPS2))
            arr = frame(post, n)
            Image.fromarray(arr[:, :, [2, 1, 0]]).resize((405, 720), Image.LANCZOS).save(f"{out}/s_{n:05d}.png")
    else:
        from multiprocessing import Pool
        total = int(TOTAL * FPS2); K = 24
        only = [int(x) for x in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else None
        edges = [round(total * k / K) for k in range(K + 1)]
        jobs = [(edges[k], edges[k + 1], f"{out}/chunk_{k:02d}.mp4") for k in range(K)]
        run = [j for k, j in enumerate(jobs) if only is None or k in only]
        with Pool(4) as p:
            for r in p.imap(render_range, run):
                print("done", r, flush=True)
        with open(f"{out}/list.txt", "w") as f:
            for j in jobs: f.write(f"file '{j[2]}'\n")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-c", "copy", f"{out}/video_silent.mp4"])
        print("video_silent.mp4 ready")
