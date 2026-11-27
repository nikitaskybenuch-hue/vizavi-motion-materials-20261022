"""Procedural score for the 90 s film (numpy only). Writes score.wav"""
import numpy as np, wave, sys
SR = 44100
N = 90 * SR
g = np.random.default_rng(2024)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
bus = {"pad": [np.zeros(N, np.float32), np.zeros(N, np.float32)],
       "fx": [np.zeros(N, np.float32), np.zeros(N, np.float32)],
       "mel": [np.zeros(N, np.float32), np.zeros(N, np.float32)]}

def put(b, t0, sig, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i + len(sig) <= 0:
        return
    s = sig
    if i < 0:
        s = s[-i:]; i = 0
    n = min(len(s), N - i)
    lg, rg = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    bus[b][0][i:i + n] += s[:n] * gain * lg
    bus[b][1][i:i + n] += s[:n] * gain * rg

def tt(d):
    return np.arange(int(d * SR)) / SR

def sm(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def noise_band(d, lo, hi):
    n = int(d * SR)
    x = g.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = ((f > lo) & (f < hi)).astype(float)
    m = np.convolve(m, np.ones(9) / 9, "same")
    y = np.fft.irfft(X * m, n)
    return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)

def pad_note(f, d, fade=2.0, harm=(1, .35, .15), det=.004):
    t = tt(d)
    y = np.zeros_like(t)
    for k, a in enumerate(harm, 1):
        y += a * (np.sin(2 * np.pi * f * k * t) + np.sin(2 * np.pi * f * (1 + det) * k * t + 1.3) * .8)
    env = sm(t / fade) * sm((d - t) / fade)
    lfo = .85 + .15 * np.sin(2 * np.pi * (.11 + (f % 7) * .01) * t + f)
    return (y * env * lfo * .3).astype(np.float32)

def pluck(f, d=.5, bright=3):
    t = tt(d)
    y = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.2 * np.exp(-t * (5 + k * 4 / bright * 3)) for k in range(1, 6))
    y *= np.minimum(1, t * 800)
    return y.astype(np.float32) * .6

def thump(f0, f1, d, tau=8):
    t = tt(d)
    ph = 2 * np.pi * (f1 * t + (f0 - f1) / tau * (1 - np.exp(-tau * t)))
    return (np.sin(ph) * np.exp(-t * (5 + 0))).astype(np.float32)

def click(d=.03, lo=1500, hi=7000):
    n = noise_band(d, lo, hi); t = tt(d)
    return n * np.exp(-t * 180)

def bell(f, d=4.0):
    t = tt(d)
    y = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 2) + .3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 4)
    return (y * np.exp(-t * 1.3) * np.minimum(1, t * 400) * .4).astype(np.float32)

def swell(d, lo0, hi0, lo1, hi1, power=2.0):
    # noise riser with sweeping band
    out = np.zeros(int(d * SR), np.float32)
    seg = 12
    for k in range(seg):
        a, b = k / seg, (k + 1) / seg
        n = noise_band(d / seg + .01, lo0 + (lo1 - lo0) * a, hi0 + (hi1 - hi0) * a)[:int(d / seg * SR)]
        out[int(a * d * SR):int(a * d * SR) + len(n)] = n
    t = tt(d)
    return out * (t / d) ** power

# -------------------------------------------------------------- harmony
NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)
chords = [(0, 18, [33, 40, 45, 48]),             # Am
          (18, 31, [29, 36, 45, 53]),            # F
          (31, 46, [38, 45, 50, 53]),            # Dm
          (46, 60, [40, 47, 52, 55]),            # Em
          (60, 72, [33, 40, 47, 52]),            # Am sus
          (72, 90.6, [33, 40, 45, 49, 52])]      # A major, resolves
for (a, b, ns) in chords:
    for n in ns:
        put("pad", a - 1.0, pad_note(NOTE(n), b - a + 2.0, 2.0), 1.0, g.uniform(-.5, .5))


G = lambda st, sp, loc: st + loc / sp
def vowel(f0, d, form=((700, 110, 1.0), (1150, 130, .6), (2600, 200, .25))):
    t = tt(d); y = np.zeros_like(t)
    for h in range(1, 40):
        fh = f0 * h
        if fh > 5000: break
        a = sum(w * np.exp(-((fh - fc) / bw) ** 2) for fc, bw, w in form) + .04 / h
        y += a * np.sin(2 * np.pi * fh * t + h)
    return y.astype(np.float32)
# -------------------------------------------------------------- HOOK 0-7
put("fx", 0, thump(130, 30, 2.4, 3.5), 1.7)
put("fx", 0, noise_band(1.9, 400, 6000) * np.exp(-tt(1.9) * 1.8), .7)
put("fx", .45, swell(.9, 300, 1500, 2000, 9000, 2.0), .35)
for tm, n in [(3.45, 69), (3.85, 72), (4.15, 76), (4.45, 81)]:     # ruler markers land
    put("fx", tm, pluck(NOTE(n), .6, 5), .5, 0.3)
    put("fx", tm, thump(160, 70, .25, 20), .5)
put("fx", 4.9, swell(.9, 400, 2500, 3000, 12000, 2.0), .35)         # the sliver lights up
put("fx", 4.3, bell(NOTE(93), 3.0), .45)                           # the lock appears
for k in range(38):                                                 # scrambling digits
    put("fx", 4.4 + k / 14.0, pluck(NOTE(84 + (k * 5) % 9), .09, 2), .07, g.uniform(-.7, .7))
put("fx", 5.6, swell(1.4, 300, 1500, 2000, 14000, 2.6), .6)
put("fx", 7.0, thump(110, 34, 1.8, 3), 1.5)                         # flare -> fire
put("fx", 7.0, noise_band(1.2, 300, 5000) * np.exp(-tt(1.2) * 3), .5)
# -------------------------------------------------------------- FIRE 7-18
sp = 12 / 11
for _ in range(900):
    t0 = g.uniform(7.2, 18)
    put("fx", t0, click(g.uniform(.01, .05), 1200, 6000) * g.uniform(.05, .35), 1.0, g.uniform(-.8, .8))
put("fx", 7.2, noise_band(11, 40, 380) * (sm(tt(11) / 3) * .35), 1.0)
bt = G(7, sp, 6.0); k = 0
while bt < 17.8:
    put("fx", bt, thump(150, 62, .5), (1.0 if k % 4 == 0 else .6) * .9, -.2)
    if k % 4 == 2:
        put("fx", bt + .46, thump(190, 90, .3), .35, .3)
    bt += 1 / sp; k += 1
put("fx", G(7, sp, 8.4), swell(2.2, 400, 2000, 2000, 9000, 2.0), .3)
# -------------------------------------------------------------- MEMORY 18-31
sp = 14 / 13
for i, (a, f0) in enumerate([(G(18, sp, .5), 110), (G(18, sp, 1.9), 123.5), (G(18, sp, 3.0), 98)]):
    d = 1.2
    v = vowel(f0, d) * (sm(tt(d) / .25) * sm((d - tt(d)) / .5)) * (.6 + .4 * np.abs(np.sin(tt(d) * 7)))
    put("pad", a, v, .22, -.2 + i * .25)
for i in range(18):
    t0 = G(18, sp, 3.3 + .9 + i * .2 + .1)
    put("fx", t0, bell(NOTE(76 + [0, 3, 5, 7, 10][i % 5]), 1.6), .35, g.uniform(-.6, .6))
    put("fx", t0, click(.04, 800, 5000), .6)
put("fx", G(18, sp, 7.6), noise_band(3.0, 2000, 9000) * (sm(tt(3.0) / 1.2) * sm((3.0 - tt(3.0)) / 1.0)) * .12, 1.0)
for i in range(14):
    ti = G(18, sp, 10.2 + .35 + .30 * i - .0075 * i * i + .45)
    put("fx", ti, thump(110 - i * 2, 48 + i, .6), .7)
    put("fx", ti, noise_band(.3, 200, 1500) * np.exp(-tt(.3) * 14), .3)
put("fx", G(18, sp, 13.4), bell(NOTE(81), 4), .5); put("fx", G(18, sp, 13.4), bell(NOTE(88), 4), .35)
# -------------------------------------------------------------- SPEED 31-46
sp = 1.2
t = 31.0; k = 0
while t < G(31, sp, 4.0):
    u = (t - 31) / (4 / sp)
    put("fx", t, click(.025, 2500, 9000), .5 + .3 * u, .3 * (1 if k % 2 else -1))
    put("fx", t, thump(220, 110, .08, 40), .2)
    t += (.5 - .32 * u) / sp; k += 1
for h in range(1, 6):
    d = 3.6
    put("fx", G(31, sp, 3.5), np.sin(2 * np.pi * 60 * h * tt(d)).astype(np.float32) * (sm(tt(d) / .8) * sm((d - tt(d)) / .8)) * .1 / h, 1.0)
t = G(31, sp, 7.3)
while t < G(31, sp, 11.3):
    u = (t - G(31, sp, 7.3)) / 3.4
    put("fx", t, noise_band(.12, 300, 2500) * np.exp(-tt(.12) * 25), .5, 0)
    put("fx", t + .5 * (.38 - .22 * min(1, u)) / sp, noise_band(.1, 400, 3000) * np.exp(-tt(.1) * 30), .3, 0)
    t += (.38 - .24 * min(1, u)) / sp
put("fx", G(31, sp, 8.0), swell(2.6, 200, 900, 1500, 9000, 2.0), .4)
put("fx", G(31, sp, 11.1), noise_band(.6, 100, 900) * np.exp(-tt(.6) * 6), .8)
put("fx", G(31, sp, 11.5), noise_band(3.4, 40, 1800) * (sm(tt(3.4) / 1.0) * sm((3.4 - tt(3.4)) / 1.4)) * .85, 1.0)
put("fx", G(31, sp, 12.0), thump(90, 24, 3.0, 2.0), 1.7)
for i in range(26):
    n = [57, 60, 64, 67, 69, 72, 76, 79][i % 8] + (12 if i > 15 else 0)
    put("mel", G(31, sp, 14.4) + i * .1, pluck(NOTE(n), .8), .22 + .004 * i, ((i * .37) % 1.6) - .8)
put("fx", G(31, sp, 14.0), swell(2.6, 300, 1500, 3000, 14000, 2.3), .5)
# -------------------------------------------------------------- NETWORK 46-60
sp = 18 / 14
duck = np.ones(N, np.float32)
def duck_range(a, b, depth, fade=.25):
    t = np.arange(N) / SR
    d = 1 - (1 - depth) * sm((t - a) / fade) * sm((b - t) / fade)
    duck[:] = np.minimum(duck, d.astype(np.float32))
penta = [45, 48, 50, 52, 55, 57, 60, 62, 64, 67, 69, 72]
def arp(a, b, step, density=1.0, lift=0):
    t = a; k = 0
    while t < b:
        i = int(abs(np.sin(k * .7) * 5 + k % 4 * 1.3 + lift)) % len(penta)
        if g.uniform() < density:
            put("mel", t, pluck(NOTE(penta[i] + 12), .5, 4), .33, ((k * .31) % 1.8) - .9)
        t += step; k += 1
s0, s1 = G(46, sp, 8.1), G(46, sp, 10.7)       # the stillness
arp(46.2, s0, .125, .85)
arp(s1, 59.5, .0625 * 2, 1.0, 3)
for i in range(int((s0 - 46.5) / .25)):
    put("pad", 46.5 + i * .25, pluck(NOTE(33 if i % 16 < 8 else 29), .24, 1), .5)
put("fx", 46.0, swell(2.6, 800, 3000, 3000, 14000, 2), .3)
put("fx", s0, thump(120, 32, 2.0, 3), 1.2); put("fx", s0 + .1, bell(NOTE(93), 4.0), .4)
put("fx", s0 + 1.4, bell(NOTE(81), 4.0), .35)
duck_range(s0 + .1, s1 + .1, .12, .12)
put("fx", s1 - 1.6, swell(1.7, 600, 2400, 4000, 16000, 3), .6)
put("fx", s1, thump(130, 30, 2.0, 3), 1.3)
put("fx", G(46, sp, 13.0), swell(2.6, 500, 3000, 3000, 15000, 2.2), .5)
put("fx", 59.7, thump(100, 28, 2.4, 3), 1.2)
# -------------------------------------------------------------- PARADOX 60-72
sp = 14 / 12
per = 1.1 / sp; tb = 60.0
while tb < 71.5:
    a = min(1, (tb - 60) / 2) * (1 - sm((tb - 69.5) / 2.5))
    put("fx", tb, thump(75, 42, .45, 10), .95 * a)
    put("fx", tb + .22 / sp, thump(68, 40, .4, 10), .6 * a)
    put("fx", tb, click(.02, 200, 900), .2 * a)
    tb += per
for i, (tm, n) in enumerate([(62.0, 81), (64.1, 76), (65.6, 79), (67.8, 84), (69.1, 76)]):
    put("fx", tm, bell(NOTE(n), 5.0), .42, [-.5, .4, -.2, .5, -.4][i])
put("fx", 69.6, swell(2.4, 200, 900, 1000, 6000, 2.6), .3)
# -------------------------------------------------------------- FINALE 72-90
put("fx", 72.4, swell(3.8, 200, 1200, 1500, 12000, 2.4), .5)           # threads converge
for i, n in enumerate([69, 73, 76, 81]):
    put("mel", 73.0 + i * 1.0, bell(NOTE(n), 7), .28, ((i * .4) % 1.6) - .8)
put("fx", 76.5, thump(120, 30, 2.2, 3), 1.3)                           # glow bursts into 15 dots
for i in range(15):
    put("mel", 76.55 + i * .045, pluck(NOTE(penta[i % 12] + 24), .6, 5), .2, ((i * .4) % 1.8) - .9)
put("fx", 79.4, thump(140, 28, 2.6, 3), 1.6)                           # THE NUMBER unlocks
for i, n in enumerate([57, 64, 69, 73, 76, 81]):
    put("mel", 79.4 + i * .07, bell(NOTE(n), 4.0), .45, ((i * .5) % 1.6) - .8)
put("fx", 79.4, click(.06, 1500, 9000), .8)
put("fx", 79.0, swell(.4, 500, 3000, 3000, 14000, 2), .4)
put("fx", 82.4, bell(NOTE(81), 5), .35)
for tm, n in [(84.9, 69), (85.65, 73), (86.4, 76), (87.05, 81)]:       # A B C D chips pop
    put("fx", tm, bell(NOTE(n), 2.4), .5, ((n % 5) / 2.5) - .8)
    put("fx", tm, thump(240, 130, .12, 30), .4)
put("fx", 88.6, swell(1.4, 400, 2000, 3000, 14000, 2.5), .7)           # riser back into the opening hit
# -------------------------------------------------------------- reverb + master
def reverb(x, secs, wet):
    n = int(secs * SR)
    t = np.arange(n) / SR
    ir = g.standard_normal(n) * np.exp(-t * (5.0 / secs)) * (1 - np.exp(-t * 80))
    M = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, M) * np.fft.rfft(ir, M), M)[:len(x)]
    return (y / (np.abs(y).max() + 1e-9) * np.abs(x).max() * wet).astype(np.float32)

out = []
for ch in (0, 1):
    mel = bus["mel"][ch] * duck
    fx = bus["fx"][ch]
    pad = bus["pad"][ch] * (1 - .6 * (1 - duck))
    dry = pad * .9 + mel + fx
    wet = reverb(pad * .8 + mel * 1.0 + fx * .6, 3.2 if ch == 0 else 3.6, .55)
    out.append(dry + wet)
out = np.stack(out, 1)
# gentle loop-safe edges: tiny fades; low-cut rumble < 25 Hz
out *= (1 - np.exp(-np.arange(N) / SR * 60))[:, None] * 0 + 1
out = np.tanh(out * 1.15 / (np.abs(out).max() + 1e-9) * 1.6) 
out = out / np.abs(out).max() * .89
print("peak", np.abs(out).max(), "rms", np.sqrt((out ** 2).mean()))
path = sys.argv[1] if len(sys.argv) > 1 else "score.wav"
with wave.open(path, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
