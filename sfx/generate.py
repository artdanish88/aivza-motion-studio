"""AIVZA Motion Studio - sfx/generate.py (MIT, (c) 2026 AIVZA)
Synthesizes 48 original sound effects with math (no samples, no recordings), so they are yours to use anywhere.
usage: python sfx/generate.py            -> writes sfx/out/*.wav (48 kHz stereo) + sfx/out/index.json
Names: whoosh_1..4, whoosh_up, whoosh_down, swoosh_short, pop_1..3, click_1..3, tick, tap, bubble, boing, riser_2s, riser_4s,
       downlifter, impact_soft, impact_hard, boom, sub_drop, hit_transition, ding_1, ding_2, chime, notify, success, error,
       coin, sparkle, shimmer, glitch_1, glitch_2, typing_3s, key_1, shutter, page_flip, laser, heartbeat, swell, reverse_swell,
       scratch, zap, blip_up, blip_down, ui_open, ui_close
needs: pip install numpy
"""
import json, wave
from pathlib import Path
import numpy as np

SR = 48000
OUT = Path(__file__).resolve().parent / "out"; OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(2026)


def t(d): return np.arange(int(SR * d)) / SR
def env(n, a=.005, r=.2, curve=4.0):
    x = np.arange(n) / SR; e = np.minimum(1, x / max(a, 1e-4)); dur = n / SR
    return e * np.clip(1 - (x - a) / max(r, 1e-4), 0, 1) ** curve if r < dur else e * np.exp(-curve * x / dur)
def noise(d): return rng.standard_normal(int(SR * d))
def lowpass(x, f):  # one-pole lowpass, f in Hz (float or array)
    f = np.broadcast_to(np.asarray(f, float), x.shape); a = np.exp(-2 * np.pi * f / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y
def highpass(x, f): return x - lowpass(x, f)
def sine(freq, d, phase=0):
    freq = np.broadcast_to(np.asarray(freq, float), (int(SR * d),)); return np.sin(2 * np.pi * np.cumsum(freq) / SR + phase)
def norm(x, peak=.89): m = np.max(np.abs(x)) or 1; return x / m * peak
def save(name, x, width=0.0):
    x = norm(np.asarray(x, float)); l = x; r = np.roll(x, int(width * SR)) if width else x
    st = (np.stack([l, r], 1) * 32767).astype(np.int16)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    return name


made = []
# ---- whooshes: filtered noise with a moving cutoff and a volume swell ----
def whoosh(d, f0, f1, peak=.45):
    n = noise(d); x = np.linspace(0, 1, len(n)); cut = f0 + (f1 - f0) * x
    e = np.exp(-((x - peak) ** 2) / .04); return lowpass(highpass(n, 120), cut) * e
for i, (d, f0, f1, pk) in enumerate([(.55, 600, 5000, .45), (.8, 400, 3800, .5), (.4, 900, 7000, .4), (1.1, 300, 2500, .55)], 1):
    made.append(save(f"whoosh_{i}", whoosh(d, f0, f1, pk), .0006))
made.append(save("whoosh_up", whoosh(.9, 300, 8000, .8)))
made.append(save("whoosh_down", whoosh(.9, 8000, 300, .2)))
made.append(save("swoosh_short", whoosh(.25, 1500, 9000, .35)))
# ---- pops / clicks / taps ----
for i, f in enumerate([520, 760, 980], 1):
    d = .12; x = t(d); made.append(save(f"pop_{i}", sine(f * (1 + 2.5 * np.exp(-x * 60)), d) * env(len(x), .001, d, 6)))
for i, f in enumerate([2400, 3600, 5200], 1):
    d = .03; n = highpass(noise(d), f) * env(int(SR * d), .0005, d, 8); made.append(save(f"click_{i}", n))
made.append(save("tick", sine(1800, .05) * env(int(SR * .05), .0005, .05, 10)))
made.append(save("tap", lowpass(noise(.06), 1800) * env(int(SR * .06), .001, .06, 7) + .5 * sine(220, .06) * env(int(SR * .06), .001, .06, 9)))
x = t(.18); made.append(save("bubble", sine(400 + 900 * x / .18, .18) * env(len(x), .002, .18, 3)))
x = t(.6); made.append(save("boing", sine(180 + 120 * np.sin(2 * np.pi * 9 * x) * np.exp(-x * 4), .6) * env(len(x), .002, .6, 2)))
# ---- risers / impacts ----
def riser(d):
    x = t(d); p = x / d; tone = sine(200 + 1400 * p ** 2, d) * .4 + sine(201 + 1404 * p ** 2, d) * .4
    return (tone + lowpass(noise(d), 500 + 9000 * p) * .6) * p ** 2
made.append(save("riser_2s", riser(2), .001)); made.append(save("riser_4s", riser(4), .001))
x = t(1.5); made.append(save("downlifter", (sine(1600 * (1 - x / 1.5) + 60, 1.5) * .5 + lowpass(noise(1.5), 6000 * (1 - x / 1.5) + 200)) * (1 - x / 1.5) ** 1.5))
def impact(d, f, nz):
    x = t(d); body = sine(f * (1 + 1.5 * np.exp(-x * 30)), d) * np.exp(-x * (5 / d))
    return body + lowpass(noise(d), 3000) * np.exp(-x * 40) * nz
made.append(save("impact_soft", impact(.6, 70, .3))); made.append(save("impact_hard", impact(.9, 55, .9)))
made.append(save("boom", lowpass(impact(2.2, 40, 1.0), 900)))
x = t(1.2); made.append(save("sub_drop", sine(110 * np.exp(-x * 1.6) + 30, 1.2) * np.exp(-x * 1.5)))
made.append(save("hit_transition", np.concatenate([whoosh(.35, 800, 6000, .9), impact(.6, 65, .6)])))
# ---- musical / UI ----
def bell(f, d, partials=(1, 2.76, 5.4), decay=3.0):
    x = t(d); return sum(sine(f * p, d) * np.exp(-x * decay * (1 + i)) / (1 + i) for i, p in enumerate(partials))
made.append(save("ding_1", bell(1320, 1.2))); made.append(save("ding_2", bell(990, 1.4)))
made.append(save("chime", np.concatenate([bell(880, .25, decay=6), bell(1320, .9, decay=4)])))
made.append(save("notify", np.concatenate([bell(1174, .14, decay=12), bell(1568, .5, decay=7)])))
made.append(save("success", np.concatenate([bell(784, .12, decay=14), bell(988, .12, decay=14), bell(1318, .7, decay=5)])))
x = t(.35); made.append(save("error", np.sign(sine(140, .35)) * .5 * env(len(x), .005, .35, 2)))
made.append(save("coin", np.concatenate([bell(1975, .07, decay=20), bell(2637, .5, decay=8)])))
def sparkle(d, n_hits):
    x = np.zeros(int(SR * d))
    for k in range(n_hits):
        st = int(rng.uniform(0, d - .2) * SR); b = bell(rng.uniform(2500, 6000), .2, decay=14) * rng.uniform(.3, 1); x[st:st + len(b)] += b[:len(x) - st]
    return x
made.append(save("sparkle", sparkle(.9, 9), .0008)); made.append(save("shimmer", sparkle(2.0, 26) * np.linspace(.4, 1, int(SR * 2)), .0012))
def glitch(d, seed):
    g = np.random.default_rng(seed); x = np.zeros(int(SR * d)); i = 0
    while i < len(x):
        L = int(g.uniform(.01, .05) * SR); seg = np.sign(sine(g.uniform(80, 1200), L / SR)) * .5 if g.random() > .5 else g.standard_normal(L) * .6
        dst = x[i:i + L]; dst[:] = seg[:len(dst)] if len(seg) >= len(dst) else np.pad(seg, (0, len(dst) - len(seg))); i += L + int(g.uniform(0, .02) * SR)
    return x
made.append(save("glitch_1", glitch(.45, 1))); made.append(save("glitch_2", glitch(.8, 2)))
def key(): d = .05; return highpass(noise(d), 1500) * env(int(SR * d), .0005, d, 9) + .3 * sine(rng.uniform(300, 500), d) * env(int(SR * d), .0005, d, 12)
made.append(save("key_1", key()))
typing = np.zeros(int(SR * 3)); p = 0.0
while p < 2.9: k = key(); s = int(p * SR); typing[s:s + len(k)] += k; p += rng.uniform(.06, .16)
made.append(save("typing_3s", typing))
made.append(save("shutter", np.concatenate([highpass(noise(.02), 2000) * env(960, .0005, .02, 6), np.zeros(1800), highpass(noise(.04), 1500) * env(1920, .0005, .04, 5)])))
x = t(.35); made.append(save("page_flip", highpass(lowpass(noise(.35), 5000), 800) * np.sin(np.pi * x / .35) ** 2))
x = t(.4); made.append(save("laser", sine(2400 * np.exp(-x * 9) + 200, .4) * env(len(x), .002, .4, 2)))
beat = impact(.18, 60, .1); hb = np.zeros(int(SR * 1.0)); hb[:len(beat)] += beat; hb[int(.22 * SR):int(.22 * SR) + len(beat)] += beat * .7
made.append(save("heartbeat", lowpass(hb, 400)))
x = t(2.5); sw = (sine(220, 2.5) + sine(277.2, 2.5) + sine(329.6, 2.5)) * (x / 2.5) ** 2 + lowpass(noise(2.5), 2000) * (x / 2.5) ** 3 * .3
made.append(save("swell", sw, .002)); made.append(save("reverse_swell", sw * np.exp(-((x - 2.3) ** 2) * 30) + sw, .002))
x = t(.3); made.append(save("scratch", lowpass(noise(.3), 2500 + 2000 * np.sin(2 * np.pi * 18 * x)) * np.sin(np.pi * x / .3)))
x = t(.25); made.append(save("zap", np.sign(sine(800 * np.exp(-x * 14) + 90, .25)) * .4 * env(len(x), .001, .25, 3)))
x = t(.15); made.append(save("blip_up", sine(600 + 1200 * x / .15, .15) * env(len(x), .002, .15, 3)))
made.append(save("blip_down", sine(1800 - 1200 * x / .15, .15) * env(len(x), .002, .15, 3)))
made.append(save("ui_open", np.concatenate([sine(660, .06) * env(2880, .002, .06, 4), sine(990, .12) * env(5760, .002, .12, 4)])))
made.append(save("ui_close", np.concatenate([sine(990, .06) * env(2880, .002, .06, 4), sine(660, .12) * env(5760, .002, .12, 4)])))

idx = {n: round(wave.open(str(OUT / f"{n}.wav")).getnframes() / SR, 3) for n in made}
json.dump(idx, open(OUT / "index.json", "w"), indent=1)
print(f"{len(made)} sound effects -> {OUT}")
