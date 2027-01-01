#!/usr/bin/env python3
"""Themed score + voice mix for a v2 spec. usage: uu_music.py spec.json  -> out/audio.wav
Timeline mirrors uu_render.py (scene length = max(min, voice + lead + tail + extra))."""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

spec_path = sys.argv[1]; spec = json.load(open(spec_path)); work = os.path.dirname(os.path.abspath(spec_path))
FPS = 30; SR = 48000
durs = json.load(open(os.path.join(work, "vo", "durs.json")))
LEAD, TAIL = spec.get("lead", 0.25), spec.get("tail", 0.35)
D = [round(max(sc.get("min", 3.0), durs[i] + LEAD + TAIL + sc.get("extra", 0.0)) * FPS) / FPS for i, sc in enumerate(spec["scenes"])]
ST = np.cumsum([0] + D).tolist(); T = ST[-1]; n = int(T * SR) + SR
rng = np.random.default_rng(5); t = np.arange(n) / SR
theme = spec.get("theme", "war")

def lp(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def add(buf, x, t0, g=1.0):
    s = int(t0 * SR)
    if s < 0: x = x[-s:]; s = 0
    if s >= len(buf): return
    e = min(len(buf), s + len(x)); buf[s:e] += x[: e - s] * g
def saw(f, dur, harm=10):
    tt = np.arange(int(dur * SR)) / SR; return sum(np.sin(2 * np.pi * f * k * tt) / k for k in range(1, harm + 1))
def boom(g=1.0, f0=70, dec=4.0, L=2.0):
    tt = np.arange(int(L * SR)) / SR; f = f0 * np.exp(-tt * 2.5) + 30
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * dec) + lp(rng.standard_normal(len(tt)), 900) * np.exp(-tt * 18) * 0.5) * g
def riser(L):
    tt = np.arange(int(L * SR)) / SR; x = rng.standard_normal(len(tt)); out = np.zeros_like(x); seg = int(0.05 * SR)
    for i in range(0, len(x), seg):
        fr = 300 + 5000 * (i / len(x)) ** 2
        out[i:i + seg] = bp(x[i:i + seg + 2000], fr, fr * 1.6)[: len(out[i:i + seg])]
    return out * (tt / L) ** 2 * 0.6

music = np.zeros(n)
# drone bed
drone = (saw(55, T + 2, 8) + saw(55.35, T + 2, 8) * 0.8 + saw(82.4, T + 2, 6) * 0.35)[:n]
drone = lp(drone, 260) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 9) ** 2)
music += drone * 0.05
pad = (np.sin(2 * np.pi * 880 * t) * 0.4 + np.sin(2 * np.pi * 1318.5 * t) * 0.25) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.23 * t))
music += lp(pad, 3000) * 0.006

ranks = [i for i, sc in enumerate(spec["scenes"]) if sc["type"] == "rank"]
outro = [i for i, sc in enumerate(spec["scenes"]) if sc["type"].endswith("outro")]
t_end_beats = ST[outro[0]] if outro else T
def chime(L=2.2, f0=1568.0):
    """Bright metallic clink (gold): inharmonic partials with fast decay."""
    t = np.arange(int(L * SR)) / SR; y = np.zeros_like(t)
    for m, a, d in ((1, 1.0, 3.0), (2.76, 0.5, 4.5), (5.4, 0.25, 6), (8.9, 0.12, 8)):
        y += a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-d * t)
    return y / np.max(np.abs(y))
film = any(sc["type"] == "toon" for sc in spec["scenes"])
def pluck(f, L=1.6, bright=1.0):
    """Plucked string (sitar/tanpura-like): harmonics with faster decay up the series, a little jawari buzz."""
    tt = np.arange(int(L * SR)) / SR; y = np.zeros_like(tt)
    for k in range(1, 12):
        y += np.sin(2 * np.pi * f * k * (1 + 0.0007 * k) * tt) * (0.9 ** k) * np.exp(-tt * (1.2 + 0.9 * k / bright))
    return y * np.minimum(1, tt / 0.004) / 3
if film:   # proud period-film score: tanpura drone, sitar-like phrases, brass swells on the big moments
    music *= 0.4
    sa = 130.81; tan = [sa * 1.5, sa * 2, sa * 2, sa]; tt = 0.2; j = 0
    while tt < T:
        add(music, pluck(tan[j % 4], 2.6, 0.6), tt, 0.10); tt += 1.15; j += 1
    scale = [1, 9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8, 2]
    phr = [[0, 2, 4, 5, 4], [4, 5, 7, 5, 4, 2], [2, 4, 2, 1, 0], [4, 4, 5, 4, 2, 1, 2], [7, 5, 4, 5, 4, 2, 0]]
    mood = {"river": 0.35, "teagarden": 0.45, "measure": 0.6, "office": 0.6}
    for i, sc in enumerate(spec["scenes"]):
        g = mood.get(sc.get("set"), 1.0); tt = ST[i] + 0.4; p = i
        while tt < ST[i + 1] - 1.0:
            for k, nidx in enumerate(phr[p % len(phr)]):
                add(music, pluck(sa * 2 * scale[nidx] * (0.5 if sc.get("set") in ("river", "teagarden") else 1), 1.4), tt, 0.07 * g)
                tt += 0.36 if k % 3 != 2 else 0.54
            tt += 1.6; p += 1
    for i, sc in enumerate(spec["scenes"]):
        st = sc.get("set")
        if st in ("credit", "finale", "writers"):   # warm brass-like chord swell
            L = D[i]; ch = sum(saw(f, L, 7) for f in (sa / 2, sa * 0.75, sa, sa * 1.25, sa * 1.5)); tq = np.arange(len(ch)) / SR
            add(music, lp(ch, 1800) * np.minimum(1, tq / 2.5) * np.minimum(1, (L - tq) / 2.0), ST[i], 0.03)
        if st in ("street", "finale"):   # horse carriage: clip-clop
            hoof = bp(rng.standard_normal(int(0.05 * SR)), 300, 2500) * np.exp(-np.arange(int(0.05 * SR)) / SR * 70)
            tq = 0.3
            while tq < D[i] - 0.3: add(music, hoof, ST[i] + tq, 0.10); add(music, hoof, ST[i] + tq + 0.17, 0.07); tq += 0.55
        if st == "office":   # ceiling fan hum
            seg = np.arange(int(D[i] * SR)) / SR; add(music, lp(rng.standard_normal(len(seg)), 400) * (0.7 + 0.3 * np.sin(2 * np.pi * 3 * 3 / 6.28 * seg)), ST[i], 0.04)
        if st == "teagarden":   # rain
            seg = int(D[i] * SR); add(music, bp(rng.standard_normal(seg), 1500, 7000) * np.minimum(1, np.arange(seg) / SR / 1.0), ST[i], 0.05)
        if st == "telegraph":   # morse key
            L = int(0.09 * SR); tp = np.arange(L) / SR; beep = np.sin(2 * np.pi * 750 * tp) * np.minimum(1, tp / 0.004)
            tq = 0.6
            while tq < D[i] - 0.5: add(music, beep[: int(L * (2.6 if rng.random() < 0.4 else 1)) if False else L], ST[i] + tq, 0.05); tq += rng.choice([0.14, 0.14, 0.32, 0.5])
        if st == "committee" and sc.get("stamp_at") is not None: add(music, boom(1.0, 60, 7, 1.2), ST[i] + sc["stamp_at"] + 0.3, 0.9)
        if st == "court" and sc.get("hit_at") is not None:
            add(music, boom(0.8, 70, 6, 1.2), ST[i] + sc["hit_at"] - 0.05, 0.8); add(music, chime(2.0, 1046.5), ST[i] + sc["hit_at"] + 0.1, 0.12)
        if st == "drawers" and sc.get("drawer_at") is not None: add(music, boom(0.6, 80, 5, 1.5), ST[i] + sc["drawer_at"], 0.6)
        if st == "credit":
            if sc.get("medal_at") is not None: add(music, chime(2.0, 1568), ST[i] + sc["medal_at"], 0.12)
            if sc.get("reveal_at") is not None: add(music, riser(1.2), ST[i] + sc["reveal_at"] - 1.2, 0.3); add(music, boom(1.0, 80, 3, 2.5), ST[i] + sc["reveal_at"], 0.7)
        if st == "london":   # Big Ben-ish bell
            add(music, chime(4.0, 392.0), ST[i] + 0.5, 0.10)
        if st == "measure":
            for at in sc.get("panel_at", []): add(music, boom(0.4, 90, 8, 0.8), ST[i] + at, 0.4)
# heartbeat, faster as the countdown approaches #1
bt = 0.6 if not (film or theme in ("pharma", "news", "orbit", "ocean", "forensic", "gold")) else T
while bt < t_end_beats - 0.5:
    k = sum(1 for i in ranks if ST[i] <= bt)
    bpm = 66 + 6 * k
    add(music, boom(0.55, 60, 9, 0.5), bt); add(music, boom(0.35, 55, 10, 0.4), bt + 0.22)
    bt += 60 / bpm
if theme == "nuclear":
    # Geiger counter: density rises during each hidden phase, spikes before the reveal
    clicks = np.zeros(n); L = int(0.003 * SR); c = hp(rng.standard_normal(L), 2500) * np.hanning(L)
    for i, sc in enumerate(spec["scenes"]):
        base = 1.5 if sc["type"] in ("hook", "tease", "stat") else 3
        rev = sc.get("reveal_at", 1.4) if sc["type"] == "rank" else None
        tt = ST[i]
        while tt < ST[i + 1]:
            loc = tt - ST[i]
            rate = base + (14 * (loc / rev) if rev and loc < rev else 0) + (3 if sc["type"] == "rank" else 0)
            add(clicks, c * rng.uniform(0.4, 1.0), tt); tt += rng.exponential(1 / rate)
    music += clicks * 0.22
if theme == "corporate":
    # office wall clock: soft tick-tock every second, the time running out
    tick = hp(rng.standard_normal(int(0.012 * SR)), 1800) * np.hanning(int(0.012 * SR))
    tock = lp(hp(rng.standard_normal(int(0.016 * SR)), 600), 2500) * np.hanning(int(0.016 * SR))
    tt = 0.5
    while tt < t_end_beats:
        add(music, tick if int(tt) % 2 == 0 else tock, tt, 0.16); tt += 1.0
if theme == "gold":
    reveals = [ST[i] + spec["scenes"][i].get("reveal_at", 1.4) for i in ranks]
    for i, sc in enumerate(spec["scenes"]):
        if sc["type"] == "roll":
            ni = len(sc["items"]); a = sc.get("first_at", 0.5); b = max(a + 0.1, D[i] - sc.get("hold", 1.2))
            reveals += [ST[i] + a + j * (b - a) / max(1, ni - 1) for j in range(ni)]
        if sc.get("twist"):   # the big surprise: a cascade of coins
            for j in range(9):
                add(music, chime(1.6, 1318.5 * 2 ** (j % 5 / 12)), ST[i] + 0.35 + j * 0.07, 0.10)
    for tt in reveals:
        add(music, chime(), tt, 0.16)
# risers + impacts at reveals; whooshes at cuts
for i in ranks:
    rev = spec["scenes"][i].get("reveal_at", 1.4)
    add(music, riser(rev), ST[i], 0.35)
    add(music, boom(1.0, 80, 3.2, 2.5), ST[i] + rev, 0.9)
for i, sc in enumerate(spec["scenes"]):   # short edits: an impact on every roll reveal
    if sc["type"] == "roll":
        ni = len(sc["items"]); a = sc.get("first_at", 0.5); b = max(a + 0.1, D[i] - sc.get("hold", 1.2))
        for j in range(ni):
            tj = ST[i] + (a + j * (b - a) / max(1, ni - 1) if ni > 1 else a)
            add(music, riser(0.5), tj - 0.5, 0.25); add(music, boom(0.9 if j == ni - 1 else 0.6, 80, 3.5, 1.5), tj, 0.8)
if theme == "desert":   # desert wind: band-passed noise with slow gusts
    wind = bp(rng.standard_normal(n), 250, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * t * 0.07) * np.sin(2 * np.pi * t * 0.031 + 1))
    music += wind * 0.10
if theme == "oil":   # refinery: low industrial drone + slow steam hiss swells
    music += (np.sin(2 * np.pi * 49 * t) + 0.5 * np.sin(2 * np.pi * 98.3 * t)) * 0.02 * (0.7 + 0.3 * np.sin(2 * np.pi * t * 0.11))
    music += hp(rng.standard_normal(n), 3000) * 0.012 * np.clip(np.sin(2 * np.pi * t / 9.0), 0, 1) ** 3
if theme == "pharma":   # bright, hopeful: soft major pad + marimba arpeggios instead of the dark drone and heartbeat
    music *= 0.15
    for f in (261.63, 329.63, 392.0, 523.25):
        music += np.sin(2 * np.pi * f * t) * 0.004 * (0.6 + 0.4 * np.sin(2 * np.pi * t * 0.07 + f))
    def mar(f, L=0.7):
        tt = np.arange(int(L * SR)) / SR
        return (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 30)) * np.exp(-tt * 7) * np.minimum(1, tt / 0.003)
    prog_ = [[261.63, 329.63, 392.0, 523.25], [220.0, 261.63, 329.63, 440.0], [174.61, 220.0, 261.63, 349.23], [196.0, 246.94, 293.66, 392.0]]
    bt = 60 / 104; tt = 0.0; j = 0
    while tt < T - 1:
        ch = prog_[(j // 8) % 4]; f = ch[[0, 1, 2, 3, 2, 1, 2, 3][j % 8]]
        add(music, mar(f), tt, 0.045 if j % 2 == 0 else 0.03); tt += bt / 2; j += 1
if theme == "news":   # newsroom: low, neutral pad + a soft clock tick; a firm stamp on every verdict
    music *= 0.12
    for f in (110.0, 164.81, 220.0, 261.63):
        music += np.sin(2 * np.pi * f * t) * 0.005 * (0.6 + 0.4 * np.sin(2 * np.pi * t * 0.05 + f))
    L = int(0.03 * SR); tp = np.arange(L) / SR; tick = np.sin(2 * np.pi * 2600 * tp) * np.exp(-tp * 120)
    for j in range(int(T)): add(music, tick, j + 0.25, 0.035 if j % 2 else 0.05)
    for i, sc in enumerate(spec["scenes"]):
        for key in ("verdict_at",):
            if sc.get(key) is not None: add(music, boom(0.6, 70, 7, 1.4), ST[i] + sc[key], 0.75); add(music, chime(1.5, 880.0), ST[i] + sc[key] + 0.05, 0.05)
        for key in ("urban_at", "rank_at", "pc_at", "q_at", "jobs_at"):
            if sc.get(key) is not None: add(music, boom(0.35, 95, 10, 0.8), ST[i] + sc[key], 0.35)
        for at in sc.get("claim_at", [])[1:] + sc.get("row_at", []): add(music, boom(0.35, 95, 10, 0.8), ST[i] + at, 0.35)
if theme == "peace":   # warm, hopeful: major pad swell + a soft parade snare roll under the countdown
    for f in (130.81, 164.81, 196.0, 261.63):
        music += np.sin(2 * np.pi * f * t) * 0.006 * (0.6 + 0.4 * np.sin(2 * np.pi * t * 0.05 + f))
    sn = bp(rng.standard_normal(int(0.05 * SR)), 1500, 8000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 60)
    for i in ranks:
        tt = ST[i] + 0.2; rev = spec["scenes"][i].get("reveal_at", 1.4)
        while tt < ST[i] + rev: add(music, sn, tt, 0.05 + 0.08 * (tt - ST[i]) / rev); tt += 0.09
if theme == "forensic":   # lab hum + a soft scanner tick every 2 s
    music += np.sin(2 * np.pi * 120 * t) * 0.012 * (0.6 + 0.4 * np.sin(2 * np.pi * t * 0.2))
    L = int(0.08 * SR); tp = np.arange(L) / SR; tick = np.sin(2 * np.pi * 3200 * tp) * np.exp(-tp * 60)
    for j in range(int(len(t) / SR / 2)): add(music, tick, j * 2.0 + 0.5, 0.05)
for i, sc in enumerate(spec["scenes"]):
    if sc["type"] == "fingerprint":   # scanner sweep, then an impact on the match
        L = int(1.4 * SR); tp = np.arange(L) / SR
        sweep = np.sin(2 * np.pi * (600 + 900 * tp) * tp) * np.sin(np.pi * tp / 1.4) * 0.5
        add(music, sweep, ST[i] + sc.get("scan_at", 0.6), 0.10)
        if sc.get("match_at") is not None: add(music, boom(0.8, 70, 3.5, 2), ST[i] + sc["match_at"], 0.75)
    if sc["type"] == "drawers":   # a click for every lit finger, a boom when the drawer opens
        L = int(0.1 * SR); tp = np.arange(L) / SR; clk = np.sin(2 * np.pi * 2200 * tp) * np.exp(-tp * 45)
        for at in sc.get("finger_at", []): add(music, clk, ST[i] + at, 0.18)
        if sc.get("drawer_at") is not None: add(music, boom(0.6, 80, 5, 1.5), ST[i] + sc["drawer_at"], 0.6)
    if sc["type"] == "spread":   # a ping per destination
        L = int(1.0 * SR); tp = np.arange(L) / SR; ping = np.sin(2 * np.pi * 1320 * tp) * np.exp(-tp * 6)
        for r in sc.get("routes", []): add(music, ping, ST[i] + (r[3] if len(r) > 4 else r[2]), 0.12)
    if sc["type"] == "satellite":   # sonar pings while the satellite sweeps
        L = int(1.2 * SR); tp = np.arange(L) / SR
        ping = np.sin(2 * np.pi * 1760 * tp) * np.exp(-tp * 5)
        for j in range(int(D[i] / 1.4)): add(music, ping, ST[i] + 0.4 + j * 1.4, 0.10)
        if sc.get("status") == "detected": add(music, boom(0.8, 70, 3.5, 2), ST[i] + sc.get("reveal_at", 2.0), 0.7)
    if sc["type"] == "dossier":
        st = sc.get("stamp_at", 0.5 + len(sc.get("rows", [])) * 0.55 + 0.4)
        add(music, boom(0.5, 60, 9, 1.2), ST[i] + st + 0.16, 0.9)
    if sc["type"] == "blast":
        bt = sc.get("blast_at", 1.6)
        add(music, riser(bt), ST[i], 0.4); add(music, boom(2.5, 45, 1.2, 4), ST[i] + bt, 1.0)
    if sc["type"] == "map":
        L = int(1.0 * SR); tp = np.arange(L) / SR
        add(music, np.sin(2 * np.pi * 1320 * tp) * np.exp(-tp * 4), ST[i] + sc.get("zoom_at", 1.6) + 1.2, 0.12)
for i, sc in enumerate(spec["scenes"]):   # payments reel (015) scene sounds
    if sc["type"] == "scanpay":   # scanner chirp, a two-note "payment received" ding, impact on the big number
        L = int(1.0 * SR); tp = np.arange(L) / SR
        add(music, np.sin(2 * np.pi * (900 + 600 * tp) * tp) * np.sin(np.pi * tp) * 0.4, ST[i] + 0.55, 0.08)
        pa = sc.get("pay_at", 1.9)
        add(music, chime(1.4, 1318.5), ST[i] + pa, 0.20); add(music, chime(1.8, 1760.0), ST[i] + pa + 0.16, 0.20)
        add(music, boom(0.8, 80, 3.5, 2), ST[i] + sc.get("count_at", pa + 0.6), 0.6)
    if sc["type"] == "keys":   # a lock click per key, a low hit on the mystery key
        L = int(0.12 * SR); tp = np.arange(L) / SR; clk = hp(rng.standard_normal(L), 1500) * np.exp(-tp * 60)
        ka = sc.get("key_at", [0.6, 1.6, 3.2])
        for at in ka[:2]: add(music, clk, ST[i] + at, 0.35)
        add(music, boom(0.9, 55, 3.0, 2), ST[i] + ka[2], 0.75)
    if sc["type"] == "pricefall":   # falling tone as the price collapses, a rising sweep for data use
        da = sc.get("drop_at", 2.5); L = int(0.7 * SR); tp = np.arange(L) / SR
        add(music, np.sin(2 * np.pi * np.cumsum(1400 * np.exp(-tp * 3.5) + 120) / SR) * np.exp(-tp * 2) * 0.5, ST[i] + da, 0.12)
        add(music, boom(0.6, 70, 4, 1.5), ST[i] + da + 0.55, 0.55)
        ua = sc.get("use_at", da + 2.0); add(music, riser(1.2), ST[i] + ua, 0.25)
    if sc["type"] == "qrshops":   # little pops as the stickers spread, a chime on the merchant count
        qa = sc.get("qr_at", 1.0); L = int(0.05 * SR); tp = np.arange(L) / SR; pop = np.sin(2 * np.pi * 2600 * tp) * np.exp(-tp * 80)
        for j in range(18): add(music, pop, ST[i] + qa + j * 0.09 + rng.uniform(0, 0.04), 0.10)
        add(music, chime(1.6, 1568.0), ST[i] + sc.get("count_at", qa + 2.4), 0.14)
    if sc["type"] == "network":   # riser into the switch lighting up
        la = sc.get("link_at", 1.6); add(music, riser(min(1.5, la)), ST[i] + la - min(1.5, la), 0.35)
        add(music, boom(1.0, 75, 3.0, 2.2), ST[i] + la, 0.8)
    if sc["type"] == "share":
        add(music, boom(0.6, 70, 4, 1.5), ST[i] + sc.get("hl_at", 2.1), 0.5)
        add(music, boom(0.9, 60, 3, 2), ST[i] + sc.get("chip_at", 3.3), 0.7)
def siren(L, f0=620, f1=920, rate=0.55):
    """Distant air-raid style wail (rising/falling), softened."""
    tt = np.arange(int(L * SR)) / SR; f = f0 + (f1 - f0) * (0.5 - 0.5 * np.cos(2 * np.pi * rate * tt))
    ph = 2 * np.pi * np.cumsum(f) / SR; y = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    return lp(y, 2200) * np.minimum(1, tt / 0.6) * np.minimum(1, (L - tt) / 0.8) * 0.5
for i in spec.get("siren", []):   # optional distant siren under chosen scenes
    add(music, siren(D[i] + 0.4), ST[i] - 0.2, 0.09)
for i, sc in enumerate(spec["scenes"]):   # bomb-core reel (024) scene sounds
    ty = sc["type"]
    if ty == "p_hook":
        add(music, siren(D[i] + 0.6), ST[i] - 0.3, 0.16)
        ra = sc.get("reveal_at", 3.5); add(music, riser(1.0), ST[i] + ra - 1.0, 0.3); add(music, boom(1.4, 55, 2.2, 3), ST[i] + ra, 1.0)
        if sc.get("stamp_at") is not None: add(music, boom(0.9, 60, 6, 1.5), ST[i] + sc["stamp_at"] + 0.16, 0.9)
    if ty == "p_pit":
        sq = sc.get("squeeze_at", 5.0); add(music, riser(1.5), ST[i] + sq - 1.5, 0.45); add(music, boom(2.5, 45, 1.2, 4), ST[i] + sq + 0.3, 1.0)
    if ty == "p_factory":   # press stamping rhythm
        L = int(0.15 * SR); tp = np.arange(L) / SR; clank = bp(rng.standard_normal(L), 300, 3000) * np.exp(-tp * 30) + np.sin(2 * np.pi * 140 * tp) * np.exp(-tp * 25)
        tq = 0.3
        while tq < D[i] - 0.3: add(music, clank, ST[i] + tq, 0.18); tq += 0.5
    if ty == "p_years":
        L = int(0.02 * SR); tk = hp(rng.standard_normal(L), 2000) * np.hanning(L); da = sc.get("date_at", 4.0)
        for j in range(35): add(music, tk, ST[i] + 0.3 + j * (da - 0.8) / 35, 0.25)
        add(music, riser(0.8), ST[i] + da - 0.8, 0.3); add(music, boom(1.0, 70, 3, 2.5), ST[i] + da, 0.8); add(music, chime(2.0, 880.0), ST[i] + da + 0.05, 0.06)
    if ty == "p_ramp":
        ats = sc.get("bar_at", [1.0, 3.0, 5.0])
        for j, at in enumerate(ats): add(music, boom(0.6 + 0.3 * j, 75 - 8 * j, 4 - j, 2), ST[i] + at, 0.6 + 0.15 * j)
        add(music, siren(max(1.0, D[i] - ats[-1])), ST[i] + ats[-1], 0.09)
    if ty == "p_mox":
        for key, g in (("now_at", 0.9), ("stamp_at", 0.8), ("cost_at", 0.8)):
            if sc.get(key) is not None:
                if key == "now_at": add(music, riser(1.0), ST[i] + sc[key] - 1.0, 0.3)
                add(music, boom(g, 60, 4, 2), ST[i] + sc[key], 0.8)
    if ty == "p_debate":
        add(music, boom(0.6, 80, 5, 1.5), ST[i] + sc.get("right_at", 4.0), 0.5)
    if ty == "p_treaty":
        ta = sc.get("tear_at", 2.0); L = int(0.7 * SR); tp = np.arange(L) / SR
        add(music, bp(rng.standard_normal(L), 900, 6000) * np.abs(np.sin(2 * np.pi * 13 * tp)) * np.exp(-tp * 3), ST[i] + ta, 0.35)
        add(music, boom(0.7, 60, 8, 1.2), ST[i] + sc.get("stamp_at", 2.6) + 0.16, 0.8)
        ba = sc.get("big_at", 5.0); add(music, boom(1.5, 45, 1.6, 3.5), ST[i] + ba, 1.0); add(music, siren(max(1.0, D[i] - ba)), ST[i] + ba, 0.12)
if theme in ("orbit", "ocean", "forensic", "gold"):   # cinematic space thriller: deep slow pulse, cold high shimmer, hits on reveals (no sirens, no Geiger)
    tq = 0.8
    while tq < (ST[outro[0]] if outro else T) - 0.5:
        add(music, boom(0.32, 48, 3.2, 1.6), tq); tq += 2.4
    sh = sum(np.sin(2 * np.pi * f * t + p) for f, p in ((1975.5, 0), (2093.0, 1.1), (2637.0, 2.3))) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t)) ** 2
    music += lp(sh, 5000) * 0.004
    for i, sc in enumerate(spec["scenes"]):
        ty = sc["type"].replace("gb_", "gc_").replace("m2_", "md_"); hit = lambda at, g=0.8: (add(music, riser(1.0), ST[i] + at - 1.0, 0.22), add(music, boom(g, 55, 2.4, 3), ST[i] + at, g))
        if ty == "or_hook": hit(sc.get("fell_at", 4.5) + 1.5, 0.9)
        if ty == "or_count": add(music, boom(0.6, 70, 4, 2), ST[i] + 2.2, 0.6)
        if ty == "or_file": add(music, boom(0.6, 60, 7, 1.4), ST[i] + sc.get("stamp_at", 5) + 0.16, 0.8)
        if ty == "or_debris": hit(sc.get("rec_at", 7))
        if ty == "or_k1402":
            add(music, boom(0.7, 60, 3, 2.5), ST[i] + sc.get("hit_at", 2), 0.7); add(music, chime(2.0, 880.0), ST[i] + sc.get("core_at", 6), 0.05)
        if ty == "or_orbit": hit(sc.get("warn_at", 6), 0.7)
        if ty == "or_nak":
            for j in range(6): add(music, chime(1.6, 2349.3 * (1 + 0.06 * j)), ST[i] + sc.get("drop_at", 3) - 0.6 + j * 0.13, 0.025)
        if ty == "or_question": hit(sc.get("a_at", 4) + 1.6, 0.8)
        if ty == "or_photo2": add(music, riser(1.2), ST[i] + sc.get("img2_at", 9) - 1.0, 0.2)
        if ty == "tv_hook": hit(sc.get("eq_at", 4), 0.8)
        if ty == "tv_globe": add(music, chime(2.0, 1318.5), ST[i] + 0.9, 0.05)
        if ty == "tv_stat": hit(sc.get("s2_at", 5), 0.7)
        if ty == "tv_lottery": hit(sc.get("d2_at", 8), 0.7)
        if ty == "tv_quota": add(music, boom(0.6, 60, 4, 2), ST[i] + sc.get("q_at", 0.6), 0.6); hit(sc.get("y_at", 4), 0.7)
        if ty == "tv_law": hit(sc.get("doc_at", 2), 0.9)
        if ty == "ap_hook": hit(sc.get("q_at", 4), 0.8)
        if ty == "md_hook": add(music, boom(0.8, 50, 3, 2.5), ST[i] + 0.05, 0.8); hit(sc.get("off_at", 3) + 0.4, 0.9)
        if ty == "md_1971": hit(1.0, 0.6)
        if ty == "md_2025": hit(sc.get("d_at", 2) + 0.2, 0.8)
        if ty == "md_timeline":
            for e in sc.get("events", []): add(music, boom(0.5, 60, 5, 2), ST[i] + e[0] + 0.1, 0.5)
        if ty == "md_why": hit(sc.get("mha_at", 1) + 0.2, 0.5)
        if ty == "ln_map":
            for j_, a_ in enumerate(sc.get("i_at", [])): add(music, boom(0.5, 60, 5, 2), ST[i] + a_ + 0.8, 0.45 if j_ < len(sc.get("i_at", [])) - 1 else 0.0)
            if sc.get("i_at"): hit(sc["i_at"][-1] + 0.8, 0.8)
        if ty == "mdp_why": hit(sc.get("q_at", 6) + 0.1, 0.6)
        if ty == "sj_hook": hit(sc.get("q_at", 6), 0.7)
        if ty == "kp_hook": hit(0.2, 0.7); hit(sc.get("sides_at", 3), 0.6); hit(sc.get("q_at", 8), 0.8)
        if ty == "s4_hook": hit(0.15, 0.9); hit(sc.get("q_at", 6), 1.0)
        if ty == "s4_kills":
            for a_ in sc.get("j_at", []): hit(a_ + 0.35, 0.5)
            hit(sc.get("b_at", 8) + 0.4, 0.9); hit(sc.get("c_at", 9), 0.7)
        if ty == "sg_hook": hit(0.15, 0.8); hit(sc.get("q_at", 6), 0.9)
        if ty == "sg_map": hit(sc.get("s_at", 1), 0.6)
        if ty == "sg_order":
            hit(sc.get("stamp1_at", 6), 0.9); hit(sc.get("stamp2_at", 9), 0.9)
        if ty == "sg_race": hit(sc.get("i_at", 1), 0.5); hit(sc.get("p_at", 3), 0.5); hit(sc.get("x_at", 5), 0.7); hit(sc.get("g_at", 6), 1.0)
        if ty == "sg_alt": add(music, boom(0.5, 60, 5, 2), ST[i] + sc.get("a_at", 0.5), 0.4); hit(sc.get("m_at", 8), 1.0)
        if ty == "sg_years": hit(sc.get("e_at", 4), 0.9)
        if ty == "im_hook": hit(0.15, 0.9); hit(sc.get("q_at", 6), 1.0)
        if ty == "im_month": hit(sc.get("y_at", 0.5) + 1.2, 0.6); add(music, boom(0.5, 60, 5, 2), ST[i] + sc.get("i_at", 6), 0.5); hit(sc.get("i_at", 6), 1.0)
        if ty == "lb_hook": hit(0.2, 0.7); hit(sc.get("q_at", 6), 0.8)
        if ty == "lb_route": hit(sc.get("lbr_at", 0.5), 0.6); add(music, boom(0.5, 60, 5, 2), ST[i] + sc.get("route_at", 3), 0.4)
        if ty == "lb_unit": hit(sc.get("w_at", 1), 0.6); hit(sc.get("m_at", 5), 0.5); hit(sc.get("y_at", 8), 0.8)
        if ty == "lb_count": add(music, boom(0.5, 60, 5, 2), ST[i] + sc.get("f_at", 3), 0.5); hit(sc.get("f_at", 3) + 2.2, 1.0)
        if ty == "fz_claim":
            for a_ in sc.get("c_at", []): hit(a_, 0.6)
            hit(sc.get("stamp_at", 12), 0.9)
        if ty == "fz_gap": hit(sc.get("i_at", 3), 0.6); hit(sc.get("p_at", 6), 0.6); hit(sc.get("g_at", 8), 1.0)
        if ty == "of_hook": hit(0.2, 0.8); hit(sc.get("q_at", 6), 0.8)
        if ty == "of_split": hit(sc.get("m_at", 5) + 1.3, 0.7); hit(sc.get("d_at", 9), 0.6)
        if ty == "of_flip": add(music, boom(0.5, 60, 5, 2), ST[i] + sc.get("f_at", 3), 0.5); hit(sc.get("f_at", 3) + 2.4, 0.9)
        if ty == "of_export": hit(sc.get("x_at", 9), 1.0); add(music, boom(0.5, 60, 5, 2), ST[i] + sc.get("b_at", 5), 0.5)
        if ty == "pk_hook": hit(0.2, 0.8); hit(sc.get("price_at", 6), 0.8)
        if ty == "pk_weak":
            for a_ in sc.get("i_at", []): hit(a_, 0.7)
        if ty == "lf_timeline": pass
        if ty == "sp_hook": hit(0.2, 0.7); hit(sc.get("age_at", 6), 0.7); hit(sc.get("q_at", 10), 0.8)
        if ty == "sp_record": hit(0.3, 0.6); hit(sc.get("bars_at", 4), 0.5); hit(sc.get("stamp_at", 8), 0.9)
        if ty == "sp_ai":
            for a_ in sc.get("c_at", []): hit(a_, 0.8)
        if ty == "sp_ladder":
            for a_ in sc.get("r_at", []): add(music, boom(0.5, 60, 5, 2), ST[i] + a_, 0.5)
            hit(sc.get("note_at", 12), 0.8)
        if ty == "sp_bars":
            for a_ in sc.get("b_at", []): add(music, boom(0.5, 60, 5, 2), ST[i] + a_, 0.5)
            hit(sc.get("stamp_at", 9), 0.9)
        if ty == "sp_race": hit(sc.get("race_at", 1), 0.5); hit(sc.get("cmp_at", 9), 0.9)
        if ty == "cg_hook": hit(0.2, 0.7); hit(sc.get("stop_at", 2), 0.6); hit(sc.get("q_at", 9), 0.8)
        if ty == "cg_map": hit(sc.get("kat_at", 3), 0.6); hit(sc.get("jet_at", 6), 0.6)
        if ty == "cg_route": hit(sc.get("route_at", 1), 0.5)
        if ty == "cg_strike":
            for p_ in range(2):
                st_ = sc.get("strike_at", 2) + p_ * 2.6
                add(music, boom(0.9, 50, 3, 2.5), ST[i] + st_ + 0.5, 0.8)
                for j_ in range(10): add(music, boom(0.12, 180, 16, 1.5), ST[i] + st_ + 0.2 + j_ * 0.07, 0.22)
        if ty == "cg_dummy": add(music, boom(0.9, 50, 3, 2.5), ST[i] + sc.get("hit_at", 1.5), 0.8); hit(sc.get("dummy_at", 5), 1.0); hit(sc.get("real_at", 8), 0.6)
        if ty == "kp_open": hit(0.2, 0.7); hit(sc.get("trust_at", 4), 0.6); hit(sc.get("job_at", 7), 0.8)
        if ty == "kp_sides": hit(sc.get("inv_at", 2), 0.9); hit(sc.get("un_at", 6), 0.5); hit(sc.get("cn_at", 9), 0.5)
        if ty == "kp_route": hit(sc.get("route_at", 1), 0.5)
        if ty == "kp_camp": hit(sc.get("count_at", 4), 0.7)
        if ty == "kp_screen": hit(sc.get("rule_at", 0.6), 0.8); hit(sc.get("guard_at", 6), 0.5)
        if ty == "kp_quote": hit(sc.get("doc_at", 1), 0.5); hit(sc.get("stamp_at", 9), 0.9)
        if ty == "kp_ship": hit(sc.get("n_at", 1), 0.9)
        if ty == "rl_hook": hit(0.2, 0.6); hit(sc.get("q_at", 6), 0.7)
        if ty == "rl_germany": hit(sc.get("in_at", 3), 0.8)
        if ty == "rl_pace":
            for r_ in sc.get("rows", []): add(music, boom(0.5, 60, 5, 2), ST[i] + r_[3], 0.5)
            hit(sc.get("stamp_at", 9), 0.8)
        if ty == "rl_rank":
            for cc_, a_ in sc.get("r_at", {}).items(): hit(a_, 1.0 if cc_ == "IN" else 0.5)
        if ty == "rl_twist":
            for r_ in sc.get("rows", []): add(music, boom(0.5, 60, 5, 2), ST[i] + r_[3], 0.5)
            hit(sc.get("stamp_at", 9), 0.8)
        if ty == "lf_hook":
            add(music, boom(0.8, 50, 3, 2.5), ST[i] + 0.05, 0.7); hit(sc.get("crack_at", 4), 1.0)
            for j_ in range(3): add(music, boom(0.25, 140, 12, 1.5), ST[i] + sc.get("crack_at", 4) + 0.25 + j_ * 0.22, 0.35)
            hit(sc.get("q_at", 7), 0.6)
        if ty == "lf_map":
            for a_ in sc.get("p_at", []): add(music, boom(0.5, 60, 5, 2), ST[i] + a_, 0.5)
        if ty == "lf_versus":
            for a_ in sc.get("s_at", []): add(music, boom(0.6, 60, 4, 2), ST[i] + a_, 0.5)
        if ty == "lf_rounds":
            fa_, fd_ = sc.get("fill_at", 1.5), sc.get("fill_dur", 3.5)
            for j_ in range(14): add(music, boom(0.18, 160, 14, 1.5), ST[i] + fa_ + j_ * fd_ / 14, 0.18)
            hit(sc.get("stamp_at", 6), 0.85)
        if ty == "lf_timeline":
            for a_ in sc.get("e_at", []): add(music, boom(0.5, 60, 5, 2), ST[i] + a_ + 0.1, 0.45)
        if ty == "mn_hook": hit(0.2, 0.6)
        if ty == "mn_rules":
            for a_ in sc.get("c_at", []): add(music, boom(0.5, 70, 5, 2), ST[i] + a_, 0.4)
        if ty == "mn_zones": hit(sc.get("z40_at", 4), 0.7); add(music, boom(0.5, 60, 5, 2), ST[i] + sc.get("z75_at", 7), 0.45)
        if ty == "mn_air": hit(sc.get("z10_at", 5), 0.7)
        if ty == "mn_twist": hit(sc.get("q_at", 3), 0.8)
        if ty == "ai_rank":
            for a_ in sc.get("t_at", [])[:3]: add(music, boom(0.5, 60, 5, 2), ST[i] + a_, 0.45)
            hit(sc.get("reveal_at", 12), 0.9)
        if ty == "ai_users": hit(0.2 + 1.0, 0.6); add(music, boom(0.5, 70, 5, 2), ST[i] + sc.get("c_at", 6), 0.4)
        if ty == "ai_money": hit(sc.get("h_at", 5), 0.85)
        if ty == "sj_rank":
            ia = sc.get("i_at", [])
            for a_ in ia[:-1]: add(music, boom(0.5, 60, 5, 2), ST[i] + a_, 0.45)
            if ia: hit(ia[-1], 0.85)
        if ty == "sj_dodge": add(music, boom(0.5, 70, 5, 2), ST[i] + sc.get("tally_at", 5), 0.4); hit(sc.get("move_at", 8), 0.7)
        if ty == "sj_scan":
            for a_ in sc.get("c_at", []): add(music, boom(0.5, 70, 5, 2), ST[i] + a_, 0.4)
        if ty == "sj_startups": hit(sc.get("inv_at", 5), 0.6)
        if ty == "mdp_siren": add(music, boom(0.5, 70, 5, 2), ST[i] + sc.get("w_at", 1.0), 0.4); add(music, boom(0.5, 70, 5, 2), ST[i] + sc.get("c_at", 4.0), 0.4)
        if ty == "md_siren": add(music, boom(0.5, 70, 5, 2), ST[i] + sc.get("w_at", 1.5), 0.4); add(music, boom(0.5, 70, 5, 2), ST[i] + sc.get("c_at", 5), 0.4)
        if ty == "gc_hook": add(music, boom(0.8, 50, 3, 2.5), ST[i] + 0.05, 0.8); add(music, chime(2.4, 1318.5), ST[i] + 1.6, 0.04)
        if ty == "gc_size":
            for a_ in ("people_at", "dim_at"): add(music, boom(0.5, 70, 5, 2), ST[i] + sc.get(a_, 4), 0.45)
            hit(sc.get("gate_at", 8), 0.8)
        if ty == "gc_1950": hit(1.2, 0.7)
        if ty == "gc_pitch": add(music, boom(0.5, 70, 5, 2), ST[i] + sc.get("cube_at", 0.4), 0.45); hit(sc.get("pitch_at", 1.5) + 0.3, 0.6)
        if ty == "gc_grow": hit(sc.get("slab_at", 3) + 1.0, 0.8); add(music, chime(1.8, 1760.0), ST[i] + sc.get("slab_at", 3) + 1.05, 0.04)
        if ty == "gc_reserve": hit(sc.get("res_at", 3) + 0.8, 0.8)
        if ty == "gc_end": hit(1.0, 0.6)
        if ty == "ph_hook": add(music, boom(0.8, 50, 3, 2.5), ST[i] + 0.05, 0.8); hit(sc.get("q_at", 3.5), 0.7)
        if ty == "ph_flow":
            for r_ in sc.get("r_at", []): add(music, boom(0.5, 70, 5, 2), ST[i] + r_, 0.45)
        if ty == "ph_china": hit(sc.get("n_at", 2.5), 0.9)
        if ty == "ph_tb": hit(sc.get("r_at", [0.6])[0], 0.9)
        if ty == "ph_end": hit(sc.get("q_at", 4), 0.7)
        if ty == "bm_hook":
            add(music, boom(0.8, 50, 3, 2.5), ST[i] + 0.1, 0.8)
            for f_ in sc.get("f_at", []): add(music, boom(0.5, 70, 5, 2), ST[i] + f_, 0.45)
        if ty == "bm_report":
            for c_ in sc.get("c_at", []): add(music, boom(0.5, 70, 5, 2), ST[i] + c_, 0.4)
            if sc.get("flag_at") is not None: hit(sc["flag_at"], 0.85)
        if ty == "bm_specs": hit(sc.get("n_at", 1.5) + 0.9, 0.7)
        if ty == "bm_map": hit(sc.get("dispute_at", 5), 0.8)
        if ty == "bm_money": hit(sc.get("t_at", 6), 0.8)
        if ty in ("bm_twist", "mdp_why"):
            for l_ in sc.get("l_at", []): add(music, boom(0.6, 60, 4, 2), ST[i] + l_, 0.5)
        if ty == "ap_rank": hit(0.15, 0.9 if sc.get("cc") == "IN" else 0.6)
        if ty == "ap_top2": add(music, boom(0.6, 60, 4, 2), ST[i] + 0.2, 0.5); add(music, boom(0.7, 55, 4, 2), ST[i] + sc.get("b_at", 4), 0.6); hit(sc.get("gap_at", 7), 0.8)
        if ty == "ap_drop": hit(sc.get("big_at", 3), 0.8)
        if ty == "ap_india":
            for c_ in sc.get("c_at", []): add(music, boom(0.5, 70, 5, 2), ST[i] + c_, 0.45)
    if theme == "ocean":   # slow surf under the whole reel
        nz = lp(np.random.default_rng(3).standard_normal(len(t)), 900) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t)) ** 3
        music += nz * 0.05
for s0 in ST[1:-1]:
    Lw = int(0.45 * SR); tw = np.arange(Lw) / SR
    add(music, bp(rng.standard_normal(Lw), 700, 5000) * np.sin(np.pi * tw / 0.45) ** 2, s0 - 0.3, 0.16)
if outro:   # resolve: warm chord swell
    o = ST[outro[0]]; L = T - o + 1
    ch = sum(saw(f, L, 6) for f in (110, 164.8, 220, 261.6)); tt = np.arange(len(ch)) / SR
    add(music, lp(ch, 1400) * np.minimum(1, tt / 2.0) * np.minimum(1, (L - tt) / 2.5), o, 0.035)
add(music, boom(1.2, 90, 2.5, 3), 0.05, 0.6)
ir = rng.standard_normal(int(1.8 * SR)) * np.exp(-np.arange(int(1.8 * SR)) / SR * 3); ir = lp(ir, 4500)
wet = fftconvolve(music, ir)[:n]; wet *= np.abs(music).max() / (np.abs(wet).max() + 1e-9)
music = music * 0.8 + wet * 0.3
music *= np.clip(np.minimum(t / 0.8, (T - t) / 1.5), 0, 1)
music /= np.abs(music).max() + 1e-9
voice = np.zeros(n)
for i in range(len(spec["scenes"])):
    a, sr = sf.read(os.path.join(work, "vo", f"{i:02d}.wav")); a = resample_poly(a, SR, sr) if sr != SR else a
    add(voice, a, ST[i] + LEAD)
env = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same")
duck = 1 - 0.6 * np.clip(env / 0.06, 0, 1)
mix = voice * 1.0 + music * 0.38 * duck
mix = mix[: int(T * SR)]; mix /= np.abs(mix).max() / 0.93
os.makedirs(os.path.join(work, "out"), exist_ok=True)
sf.write(os.path.join(work, "out", "audio.wav"), np.stack([mix, mix], 1), SR)
print("audio", round(T, 2))
