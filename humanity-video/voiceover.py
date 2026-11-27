"""Neural narration (Kokoro) placed on the film's timeline -> voice.wav"""
import sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
VOICE = sys.argv[1] if len(sys.argv) > 1 else "af_heart"
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else .86
K = Kokoro("/tmp/kok/kokoro.onnx", "/tmp/kok/voices.bin")
# (start second, text, next start) -- starts aligned to on-screen captions
LINES = [(1.0, "Humanity."), (4.9, "We gathered around the fire."), (9.7, "It became our first memory."),
 (14.6, "We found our voice."), (17.9, "We carved our stories in stone."), (21.8, "We wrote them down."),
 (24.7, "Each generation stands on the shoulders of the last."), (28.6, "We built machines."),
 (32.0, "We lit the dark."), (35.9, "We crossed land and sky."), (39.3, "We left the ground."),
 (42.8, "Faster, everywhere."), (46.6, "We connected."), (50.6, "Every voice. Every place."),
 (56.9, "All at once."), (61.1, "Faster than we can feel."), (66.0, "So far-reaching."),
 (68.1, "So fragile."), (71.0, "Same species."), (74.0, "What do we do with what we've built?"),
 (78.8, "Every life is a thread."), (82.6, "Together, we choose what comes next.")]
SR = 24000
OUT = 44100
buf = np.zeros(int(90 * OUT), np.float32)
import subprocess
for i, (t0, txt) in enumerate(LINES):
    s, sr = K.create(txt, voice=VOICE, speed=SPEED, lang="en-us")
    s = np.asarray(s, np.float32)
    # trim silence at the edges
    nz = np.where(np.abs(s) > .01)[0]
    s = s[max(0, nz[0] - 200): nz[-1] + 600]
    d = len(s) / sr
    nxt = LINES[i + 1][0] if i + 1 < len(LINES) else 90
    print(f"{t0:6.2f}s  dur {d:4.2f}s  ends {t0 + d:6.2f}s  next {nxt:5.1f}  gap {nxt - t0 - d:+5.2f}  {txt}")
    # resample to 44.1k
    x = np.interp(np.arange(int(len(s) * OUT / sr)) / OUT * sr, np.arange(len(s)), s).astype(np.float32)
    x *= np.minimum(1, np.arange(len(x)) / 200)
    a = int(t0 * OUT)
    buf[a:a + len(x)] += x[:len(buf) - a]
sf.write("/tmp/hum/voice_raw.wav", buf, OUT)
