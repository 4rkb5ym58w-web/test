"""Synthesise a music-box "Vive le vent" (Jingle Bells chorus, public domain) + sleigh bells.

Writes assets/music.wav. Tempo is set so the 8-bar chorus fills the 9.7 s film.
"""
import numpy as np, wave

SR = 48000
DUR = 9.7
BPM = 200
BEAT = 60 / BPM
out = np.zeros(int(SR * DUR))
rng = np.random.default_rng(3)

def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)

def add(sig, t, g=1.0):
    i = int(t * SR); n = min(len(sig), len(out) - i)
    if n > 0: out[i:i + n] += sig[:n] * g

def box(freq, length=1.6):
    t = np.arange(int(SR * length)) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 6)
         + 0.12 * np.sin(2 * np.pi * 4.01 * freq * t) * np.exp(-t * 14))
    return s * np.exp(-t * 3.2) * (1 - np.exp(-t * 900))

def bass(freq, length=0.8):
    t = np.arange(int(SR * length)) / SR
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * 4) * (1 - np.exp(-t * 300))

def bells(length=0.12):
    n = int(SR * length); x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))  # crude high-pass
    t = np.arange(n) / SR
    return x * np.exp(-t * 40)

E, F, G, C, D = 76, 77, 79, 72, 74  # E5 F5 G5 C5 D5
# (note, beats) — "Vive le vent" chorus
mel = [(E,1),(E,1),(E,2), (E,1),(E,1),(E,2), (E,1),(G,1),(C,1.5),(D,.5), (E,4),
       (F,1),(F,1),(F,1.5),(F,.5), (F,1),(E,1),(E,1),(E,.5),(E,.5), (E,1),(D,1),(D,1),(E,1), (D,2),(G,2)]
t = 0.15
for n, b in mel:
    add(box(midi(n)), t, 0.32)
    t += b * BEAT
# chords: C C C C | F C G C (one per bar, root + fifth, an octave low)
roots = [48, 48, 48, 48, 53, 48, 55, 48]
for bar, r in enumerate(roots):
    for k in (0, 2):
        add(bass(midi(r)), 0.15 + (bar * 4 + k) * BEAT, 0.22)
        add(bass(midi(r + 7)), 0.15 + (bar * 4 + k) * BEAT, 0.1)
# sleigh bells on every beat, softer on off-beats
for k in range(int(DUR / (BEAT / 2))):
    add(bells(), 0.15 + k * BEAT / 2, 0.06 if k % 2 == 0 else 0.035)
# shimmer at the loop cut (4.87 s) and the final hit
for tt in (4.82, 9.0):
    for i, n in enumerate([88, 91, 95, 100]):
        add(box(midi(n), 1.2), tt + i * 0.05, 0.12)

fade = np.ones_like(out); m = int(SR * 0.6); fade[-m:] = np.linspace(1, 0, m)
out *= fade
out = out / np.max(np.abs(out)) * 0.8
with wave.open("assets/music.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(t, 2), "s melody end")
