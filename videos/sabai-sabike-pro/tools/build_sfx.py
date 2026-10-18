"""Synthesise the soundtrack (assets/sfx.wav): wave bed, engine start + revs, whooshes,
hits. Event times match index.html."""
import numpy as np, wave
from numpy.fft import rfft, irfft, rfftfreq

SR, D = 48000, 10.0
n = int(SR * D)
t = np.arange(n) / SR
rng = np.random.default_rng(5)
L = np.zeros(n); R = np.zeros(n)

def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR); m = min(len(sig), n - i)
    L[i:i + m] += sig[:m] * g * (1 - max(pan, 0)); R[i:i + m] += sig[:m] * g * (1 + min(pan, 0))

def lp(x, a):
    y = np.zeros_like(x); p = 0.0
    for i in range(len(x)):
        p += a * (x[i] - p); y[i] = p
    return y

def coloured(m, fc, slope=0.9):
    X = rfft(rng.standard_normal(m)); f = rfftfreq(m, 1 / SR)
    X *= 1 / np.maximum(f, 20) ** slope; X *= np.exp(-(f / fc) ** 2)
    y = irfft(X, m); return y / np.max(np.abs(y))

# wave bed (quiet under everything)
env = np.zeros(n)
for c in np.arange(1.2, D + 4, 4.6):
    s = t - c; env += np.where(s < 0, np.exp(-(s / 1.3) ** 2), np.exp(-s / 1.6))
bed = coloured(n, 2200) * (0.3 + env)
fade = np.minimum(1, t / 1.0) * np.minimum(1, (D - t) / 0.8)
add(bed * fade, 0, 0.18)

def engine(dur, f0, f1, shape="rev", g=1.0):
    m = int(SR * dur); tt = np.arange(m) / SR; u = tt / dur
    if shape == "start":   # crank, catch, rev up, settle to idle
        f = np.interp(u, [0, .15, .25, .55, 1], [f0 * .5, f0 * .7, f0, f1, f0 * 1.2])
    else:                  # quick blip
        f = np.interp(u, [0, .35, 1], [f0, f1, f0 * 1.1])
    f = f * (1 + 0.04 * np.sin(2 * np.pi * 9 * tt))
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 9))
    pulse = 0.6 + 0.4 * np.sign(np.sin(ph / 2))          # firing rhythm
    x = lp(saw * pulse + 0.25 * rng.standard_normal(m), 0.12)
    e = np.minimum(1, tt / 0.03) * np.minimum(1, (dur - tt) / 0.25)
    return x / np.max(np.abs(x)) * e * g

def whoosh(dur=0.45):
    m = int(SR * dur); x = rng.standard_normal(m); y = np.zeros(m); p = 0.0
    for i in range(m):
        a = 0.02 + 0.33 * np.sin(np.pi * i / m); p += a * (x[i] - p); y[i] = p
    return y * np.sin(np.pi * np.arange(m) / m) ** 2 / np.max(np.abs(y))

def hit():
    m = int(SR * 0.9); tt = np.arange(m) / SR
    f = 45 + 120 * np.exp(-tt * 14)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5)
    click = rng.standard_normal(m) * np.exp(-tt * 60) * 0.4
    return (body + click) * (1 - np.exp(-tt * 900))

def tick():
    m = int(SR * 0.06); tt = np.arange(m) / SR
    return np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 90) * 0.5

def ding():
    tt = np.arange(int(SR * 1.4)) / SR
    s = sum(np.sin(2 * np.pi * f * tt) * a for f, a in [(880, .4), (1318.5, .25), (1760, .12)])
    return s * np.exp(-tt * 3.2) * (1 - np.exp(-tt * 600))

add(tick(), 0.18, 0.8)                         # key turn
add(engine(1.6, 70, 150, "start"), 0.28, 0.75)  # engine start under the lights
for at, p in [(0.3, -0.5), (0.5, 0), (0.7, 0.5)]: add(tick(), at, 0.5, p)  # DRLs clicking on
add(hit(), 1.0, 0.8)                           # reveal
for at, p in [(1.75, 0.3), (3.38, -0.3), (4.98, -0.3), (6.58, 0)]: add(whoosh(), at, 0.55, p)
for at, f1 in [(2.1, 190), (3.7, 160), (5.3, 210)]: add(engine(0.7, 80, f1), at, 0.55)
for at in (2.2, 3.8, 5.4): add(hit(), at, 0.45)
add(hit(), 6.75, 0.7)
add(engine(0.8, 80, 200), 8.35, 0.5)           # final headlight flash
add(ding(), 8.45, 0.45)

mix = np.stack([L, R], 1)
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.4)   # gentle glue/limit
mix = mix / np.max(np.abs(mix)) * 0.89
with wave.open("assets/sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
