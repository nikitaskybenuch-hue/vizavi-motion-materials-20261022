"""v2 narration: Kokoro, each line placed on the timeline; writes vo.json for on-screen captions."""
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
VOICE = sys.argv[1] if len(sys.argv) > 1 else "af_heart"
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else .84
K = Kokoro("/tmp/kok/kokoro.onnx", "/tmp/kok/voices.bin")
# (start, spoken text, caption with *accent*; caption None = drawn by the CTA layer instead)
L = [
 (0.45, "Three hundred thousand years of humanity.", None),
 (3.15, "Ninety seconds.", "In *90 seconds*."),
 (4.40, "Stay to the end.", "Stay to the end."),
 (6.00, "One number will change how you see today.", "One *number* will change how you see today."),
 (9.40, "Long before cities, we gathered around fire.", "Long before cities, we gathered around *fire*."),
 (13.40, "Our oldest known paintings are over fifty thousand years old.", "Our oldest known paintings are over *50,000 years* old."),
 (18.40, "We found our voice.", "We found our *voice*."),
 (21.40, "We carved our stories in stone.", "We carved our stories in *stone*."),
 (24.60, "About five thousand years ago, we learned to write.", "About *5,000 years* ago, we learned to *write*."),
 (28.60, "Every generation stands on the last.", "Every generation stands on the *last*."),
 (31.40, "Then everything accelerated.", "Then everything *accelerated*."),
 (33.80, "Machines. Electricity. Steel and speed.", "*Machines. Electricity.* Steel and speed."),
 (37.20, "In nineteen oh three, humans flew for twelve seconds.", "In *1903*, humans flew for *12 seconds*."),
 (40.40, "Sixty-six years later, we reached the Moon.", "*66 years* later, we reached the *Moon*."),
 (43.70, "Today, most of us live in cities.", "Today, most of us live in *cities*."),
 (46.30, "Then we wired the planet.", "Then we *wired* the planet."),
 (48.80, "More than five billion of us are online.", "More than *5 billion* of us are online."),
 (54.40, "Every voice. Every place. All at once.", "Every voice. Every place. *All at once.*"),
 (57.80, "Faster than any generation could feel.", "Faster than any generation could *feel*."),
 (60.70, "We reshaped the planet.", "We *reshaped* the planet."),
 (62.70, "Humans and livestock: ninety-six percent of all mammals, by weight.", "Humans and livestock: *96%* of all mammals, by weight."),
 (67.80, "Never so powerful. Never so fragile.", "Never so *powerful*. Never so *fragile*."),
 (72.40, "A hundred and seventeen billion people have ever lived.", None),
 (76.50, "Eight billion are alive right now.", None),
 (79.30, "One in fifteen. You're one of them.", None),
 (82.40, "So, what changed us most?", None),
 (84.90, "Fire.", None), (85.65, "Writing.", None), (86.40, "Flight.", None),
 (87.05, "Or the internet?", None),
 (88.55, "Comment below.", None),
]
OUT = 44100
buf = np.zeros(90 * OUT, np.float32)
meta = []
for i, (t0, txt, cap) in enumerate(L):
    s, sr = K.create(txt, voice=VOICE, speed=SPEED, lang="en-us")
    s = np.asarray(s, np.float32)
    nz = np.where(np.abs(s) > .01)[0]
    s = s[max(0, nz[0] - 150): nz[-1] + 500]
    d = len(s) / sr
    nxt = L[i + 1][0] if i + 1 < len(L) else 90
    x = np.interp(np.arange(int(len(s) * OUT / sr)) / OUT * sr, np.arange(len(s)), s).astype(np.float32)
    x *= np.minimum(1, np.arange(len(x)) / 150)
    a = int(t0 * OUT)
    buf[a:a + len(x)] += x[:len(buf) - a]
    flag = "" if t0 + d < nxt - .05 else "  <-- OVERLAP"
    print(f"{t0:6.2f} +{d:4.2f} -> {t0 + d:6.2f} (next {nxt:5.2f}){flag}  {txt}")
    meta.append(dict(t0=t0, dur=d, cap=cap, text=txt))
sf.write("/tmp/hum2/voice_raw.wav", buf, OUT)
json.dump(meta, open("vo.json", "w"), indent=1)
