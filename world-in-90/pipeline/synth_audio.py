#!/usr/bin/env python3
"""
Original, procedurally synthesised score + SFX (no third-party samples -> no licensing issues).
  python3 pipeline/synth_audio.py <resolved.json> <outdir>
Writes music.wav (stereo 44.1k, 90s) and sfx.wav (cues placed on the timeline).
"""
import json, sys, numpy as np, wave, os
SR = 44100
rs = np.random.RandomState(1944)

def lp(x, fc):  # one-pole low-pass (vectorised via cumulative filter approximation)
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    # block loop is slow in pure python for 4M samples; use scipy-free FFT filter instead
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))
def hp(x, fc):
    return x - lp(x, fc)
def env(n, a, r):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e
def saw(f, n, ph=0.0):
    t = np.arange(n) / SR
    return 2 * ((t * f + ph) % 1) - 1
def reverb(x, sec=2.8, mix=0.35):
    n = int(sec * SR); ir = rs.randn(n) * np.exp(-np.linspace(0, 6, n)); ir = lp(ir, 3500)
    ir /= np.abs(ir).sum() / 8
    wet = np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n))[:len(x)]
    return x * (1 - mix) + wet * mix

def music(T):
    n = int(T * SR); t = np.arange(n) / SR
    # D minor-ish pad: Dm - Bb - Gm - A (each 11.25 s), slowly swelling
    chords = [[73.42, 110.0, 146.83, 174.61], [58.27, 87.31, 116.54, 146.83], [49.0, 98.0, 146.83, 233.08 / 1.0], [55.0, 110.0, 164.81, 220.0]]
    pad = np.zeros(n)
    seg = T / 8.0
    for i in range(8):
        a, b = int(i * seg * SR), int(min(n, (i + 1) * seg * SR + 2 * SR))
        ch = chords[i % 4]; m = b - a; tt = np.arange(m) / SR; s = np.zeros(m)
        for f in ch:
            for det in (-0.4, 0.0, 0.5):
                s += saw(f * (1 + det / 100), m, rs.rand()) * 0.12
        s = lp(s, 700 + 500 * (i / 7.0)) * env(m, 2.5, 2.5)
        pad[a:b] += s
    # sub drone
    sub = np.sin(2 * np.pi * 36.7 * t) * 0.35 + np.sin(2 * np.pi * 73.4 * t) * 0.12
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * t / 22.5 - 1.2) ** 2
    # heartbeat-like pulse (slow tension) growing through the film
    pulse = np.zeros(n); bpm = 54
    k = 0.0
    while k < T:
        for off, amp in ((0.0, 1.0), (0.32, 0.6)):
            i0 = int((k + off) * SR); L = int(0.28 * SR)
            if i0 + L < n:
                tt = np.arange(L) / SR
                pulse[i0:i0 + L] += np.sin(2 * np.pi * (52 - 18 * tt) * tt) * np.exp(-tt * 14) * amp * (0.25 + 0.55 * k / T)
        k += 60 / bpm
    # sparse high shimmer / strings-ish
    air = lp(hp(rs.randn(n) * 0.04, 2500), 7000) * (0.4 + 0.6 * np.sin(2 * np.pi * t / 15) ** 2)
    m = pad * 0.9 + sub * swell + pulse * 0.9 + air * 0.8
    m *= env(n, 3.0, 4.0)
    m = reverb(m, 3.0, 0.3)
    m /= np.abs(m).max()
    L = m * 0.9; R = np.roll(m, int(0.011 * SR)) * 0.9
    return np.stack([L, R], 1) * 0.55

def whoosh(d=1.1, up=True):
    n = int(d * SR); x = rs.randn(n); t = np.linspace(0, 1, n)
    fc = (300 + 5000 * t ** 2) if up else (5000 - 4600 * t)
    # time-varying LP via blocks
    out = np.zeros(n); B = 2048
    for i in range(0, n, B):
        out[i:i + B] = lp(x[i:i + B + B // 2], fc[min(i, n - 1)])[:min(B, n - i)]
    e = np.sin(np.pi * t) ** 2
    return out * e * 0.9
def impact():
    n = int(2.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (70 - 30 * np.minimum(t, 1) * 0.5) * t) * np.exp(-t * 2.2) * 1.0
    s += lp(rs.randn(n), 400) * np.exp(-t * 5) * 0.7
    return reverb(s, 2.2, 0.35)
def boom():
    n = int(1.8 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (48 - 15 * t) * t) * np.exp(-t * 3) + lp(rs.randn(n), 250) * np.exp(-t * 6) * 0.6
    return s * 0.9
def low():
    n = int(2.0 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 55 * t) * np.sin(np.pi * t / 2) ** 2 * 0.7
def tick():
    n = int(0.09 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 60) * 0.35 + hp(rs.randn(n), 3000) * np.exp(-t * 90) * 0.15
def bell():
    n = int(3.5 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * d) for f, a, d in ((440, 1, 1.2), (880 * 1.002, 0.5, 1.8), (1320, 0.25, 2.5), (587, 0.35, 1.5)))
    return reverb(s * 0.35, 3.0, 0.4)
def rain(d):
    n = int(d * SR); x = hp(lp(rs.randn(n), 9000), 1200) * 0.25
    return x * env(n, 1.0, 1.5)
def plane(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = (saw(62, n) + saw(63.3, n) + saw(31.4, n)) * 0.12
    s = lp(s, 380) * (1 + 0.25 * np.sin(2 * np.pi * 9 * t)) + lp(rs.randn(n), 600) * 0.05
    return s * env(n, 1.5, 1.5)

def main():
    resolved = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    T = resolved["meta"]["durationSec"]
    M = music(T)
    def write(name, arr):
        a = np.clip(arr, -1, 1); a = (a * 32767).astype(np.int16)
        with wave.open(os.path.join(out, name), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())
    write("music.wav", M)
    n = int(T * SR); S = np.zeros((n, 2))
    scenes = resolved["scenes"]
    for cue in resolved["sfxCues"]:
        name = cue["name"]; t0 = cue["t"]
        sc = scenes[cue["scene"]]; dur = sc["durationFrames"] / resolved["meta"]["fps"]
        if name == "whoosh": x = whoosh(1.1, True); gain = 0.55
        elif name == "impact": x = impact(); gain = 0.9
        elif name == "boom": x = boom(); gain = 0.8
        elif name == "low": x = low(); gain = 0.7
        elif name == "bell": x = bell(); gain = 0.55
        elif name == "rain": x = rain(dur); gain = 0.6
        elif name == "plane": x = plane(dur); gain = 0.7
        elif name == "tick":
            # a short run of ticks (map/stat reveals)
            x = np.zeros(int(2.0 * SR)); 
            for k in range(6): i0 = int((0.1 + k * 0.28) * SR); tk = tick(); x[i0:i0 + len(tk)] += tk
            gain = 0.8
        else: continue
        i0 = int(t0 * SR); i1 = min(n, i0 + len(x))
        if i0 < n:
            pan = 0.5 + 0.25 * np.sin(i0)
            S[i0:i1, 0] += x[:i1 - i0] * gain * (1 - pan) * 1.4; S[i0:i1, 1] += x[:i1 - i0] * gain * pan * 1.4
    # scene-boundary whoosh for every cut after the first (subtle, adds motion)
    for sc in scenes[1:]:
        t0 = sc["fromFrame"] / resolved["meta"]["fps"] - 0.25; x = whoosh(0.7, True) * 0.35
        i0 = max(0, int(t0 * SR)); i1 = min(n, i0 + len(x)); S[i0:i1] += x[:i1 - i0, None]
    write("sfx.wav", S)
    print("synthesised music.wav + sfx.wav")
main()
