"""Sintesis audio latar untuk tiga video (deterministik, tanpa sampel luar).
python3 audio.py  → audio/R1.wav, audio/R3.wav, audio/N4.wav"""
import numpy as np, wave, os

SR = 48000
DUR = 23.5
N = int(SR * DUR)
def set_dur(d):
    global DUR, N
    DUR = d; N = int(SR * d)
rng = np.random.default_rng(29)
os.makedirs('audio', exist_ok=True)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def env_adsr(n, a=.01, d=.2, s=.6, r=.3, sus=None):
    t = np.arange(n) / SR
    sus = sus if sus is not None else (n / SR - r)
    e = np.where(t < a, t / a, np.where(t < a + d, 1 - (1 - s) * (t - a) / d, s))
    rel = np.clip((t - sus) / r, 0, 1)
    return e * (1 - rel)

def add(buf, sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N: return
    sig = sig[: N - i]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    buf[0, i:i + len(sig)] += sig * gain * l * 1.414
    buf[1, i:i + len(sig)] += sig * gain * r * 1.414

def pad(freqs, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.12):
            ff = f * 2 ** (det / 12)
            s += np.sin(2 * np.pi * ff * t) + .25 * np.sin(4 * np.pi * ff * t + .3)
    return s / (len(freqs) * 2) * env_adsr(n, a=.6, d=.5, s=.8, r=.8)

def kick(gain=1.0):
    n = int(.35 * SR); t = np.arange(n) / SR
    f = 50 + 70 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) * gain

def noise_hit(dur=.06, hp=True, decay=60):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    if hp: x = np.diff(np.concatenate([[0], x]))
    return x * np.exp(-t * decay)

def bell(f, dur=1.2):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2*np.pi*f*t)*np.exp(-t*4) + .5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*7) + .25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*12)
    return s * np.clip(t / .004, 0, 1)

def piano(f, dur=2.5, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk > 12000: break
        s += (1 / k ** 1.4) * np.sin(2 * np.pi * fk * t) * np.exp(-t * (1.2 + .9 * k))
    s *= np.clip(t / .006, 0, 1)
    return s * vel * .5

def pluck(f, dur=.6):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2*np.pi*f*t)*np.exp(-t*7) + .35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22) + .15*np.sin(2*np.pi*f*10*t)*np.exp(-t*40)
    return s * np.clip(t / .003, 0, 1)

def reverb(buf, secs=1.4, mix=.25):
    n = int(secs * SR); t = np.arange(n) / SR
    out = np.zeros_like(buf)
    for c in range(2):
        ir = rng.standard_normal(n) * np.exp(-t * 4.5)
        ir[0] = 0
        L = buf.shape[1] + n
        F = np.fft.rfft(buf[c], L) * np.fft.rfft(ir, L)
        wet = np.fft.irfft(F, L)[: buf.shape[1]]
        wet /= (np.max(np.abs(wet)) + 1e-9)
        out[c] = buf[c] + wet * mix * np.max(np.abs(buf[c]))
    return out

def lowpass(x, cut):
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.zeros_like(x); acc = 0.0
    # filter satu kutub, cukup untuk melembutkan derau
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y

def finish(buf, name, fade_in=0.0):
    t = np.arange(N) / SR
    fo = np.clip((DUR - t) / 1.2, 0, 1)
    fi = np.clip(t / fade_in, 0, 1) if fade_in else 1
    buf = buf * fo * fi
    buf = buf / (np.max(np.abs(buf)) + 1e-9) * .85
    data = (buf.T * 32767).astype(np.int16)
    with wave.open(f'audio/{name}.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
    print('audio', name)

# ---------------- R1: instrumental tenang, ketukan jelas, 96 BPM ----------------
def make_r1(lits=(4.0, 7.0, 10.0, 12.8), folders=(16.6, 17.15, 17.7), cta=21.1, name='R1'):
    b = np.zeros((2, N)); beat = 60 / 96
    chords = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 67]]
    bars = int(DUR / (4 * beat)) + 1
    for i in range(bars):
        t0 = i * 4 * beat
        ch = chords[i % 4]
        add(b, pad([mtof(m) for m in ch], 4 * beat + .6), t0, .32)
        add(b, pluck(mtof(ch[0] - 24), 1.2), t0, .5)
        add(b, pluck(mtof(ch[0] - 24), 1.0), t0 + 2.5 * beat, .35)
        for k in range(4):
            if t0 + k*beat > .2: add(b, kick(), t0 + k * beat, .55 if k % 2 == 0 else .4)
            add(b, noise_hit(.05), t0 + k * beat + beat / 2, .06, .3)
        # arpeggio lembut
        for k, m in enumerate([ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 12]):
            add(b, pluck(mtof(m), .5), t0 + k * beat + beat * .5, .09, -.3 + .2 * k)
    # bunyi "benar" saat tombol menyala + tik saat memilih
    for lit in lits:
        add(b, bell(mtof(84)), lit, .28); add(b, bell(mtof(91)), lit + .07, .18)
        for s in range(3): add(b, noise_hit(.03, decay=120), lit - .9 + s * .26, .08)
    for i in range(3): add(b, bell(mtof(79 + i * 3), .8), folders[i], .12)   # map muncul
    add(b, bell(mtof(88), 1.5), cta, .15)
    finish(reverb(b, 1.2, .2), name)

# ---------------- R3: piano pelan, 66 BPM ----------------
def make_r3(sheets=(12.15, 13.2, 14.25, 15.3, 16.35), name='R3'):
    b = np.zeros((2, N)); beat = 60 / 66
    prog = [[45, 57, 60, 64], [41, 53, 57, 60], [48, 55, 60, 64], [43, 55, 59, 62]]   # Am F C G
    mel = [76, 74, 72, 74, 72, 71, 67, 69]
    bars = int(DUR / (4 * beat)) + 1
    for i in range(bars):
        t0 = i * 4 * beat
        ch = prog[i % 4]
        add(b, piano(mtof(ch[0]), 4, .9), t0, .55, -.2)
        for k, m in enumerate([ch[1], ch[2], ch[3], ch[2], ch[1], ch[2], ch[3], ch[2]]):
            add(b, piano(mtof(m), 2.2, .55), t0 + k * beat / 2, .35, .15)
        if i % 2 == 1 or i > 2:
            add(b, piano(mtof(mel[(2*i) % 8]), 3, .8), t0 + beat * .02, .45, .25)
            add(b, piano(mtof(mel[(2*i + 1) % 8]), 3, .7), t0 + 2 * beat, .4, .25)
    # gesekan kertas lembut saat lembar masuk
    for a in sheets:
        sw = lowpass(noise_hit(.35, hp=False, decay=9), 2500)
        add(b, sw, a, .5, .4)
    finish(reverb(b, 2.0, .35), name)

# ---------------- N4: notifikasi pelan, lalu musik ringan ----------------
def make_n4(mt=(3.7, 5.3, 6.9), typ=8.15, m0=9.0, name='N4'):
    b = np.zeros((2, N))
    def notif():
        n = int(.32 * SR); t = np.arange(n) / SR
        f = np.where(t < .08, 988, 1319)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-((t % .08 if False else t) - 0) * 0)
        e = np.where(t < .08, np.exp(-t * 25), np.exp(-(t - .08) * 14)) * np.clip(t / .003, 0, 1)
        return s * e
    for a in mt: add(b, notif(), a, .32)
    for k in range(6): add(b, noise_hit(.02, decay=200), typ + k * .13, .05)   # ketik
    # musik ringan mulai detik 9
    beat = 60 / 104
    music = np.zeros((2, N))
    chords = [[62, 66, 69], [59, 62, 66], [55, 59, 62], [57, 61, 64]]  # D Bm G A
    k = 0; t = m0
    while t < DUR:
        bar = int((t - m0) / (4 * beat)); ch = chords[bar % 4]
        step = k % 8
        add(music, pluck(mtof(ch[step % 3] + 12 * (1 if step in (2, 5) else 0)), .5), t, .22, -.4 + .1 * step)
        if step % 2 == 0: add(music, kick(), t, .4)
        if step % 2 == 1: add(music, noise_hit(.04), t, .05, .3)
        if step == 0:
            add(music, pad([mtof(m) for m in ch], 4 * beat + .4), t, .2)
            add(music, pluck(mtof(ch[0] - 24), 1.0), t, .45)
        t += beat / 2; k += 1
    tt = np.arange(N) / SR
    music *= np.clip((tt - m0) / 1.2, 0, 1)
    b += music
    finish(reverb(b, 1.0, .18), name)

import sys
if len(sys.argv) > 1 and sys.argv[1] == 'r1vo':
    # musik latar R1 untuk versi ber-VO (34 dtk, ding ikut jawaban di VO)
    set_dur(34.0); make_r1(lits=(6.41, 9.17, 12.63, 15.6), folders=(23.6, 25.15, 26.65), cta=30.5, name='R1-bed')
elif len(sys.argv) > 1 and sys.argv[1] == 'r3vo':
    set_dur(40.2); make_r3(sheets=(21.15, 23.55, 25.38, 26.48, 27.65), name='R3-bed')
elif len(sys.argv) > 1 and sys.argv[1] == 'n4vo':
    set_dur(41.4); make_n4(mt=(7.55, 10.2, 12.75), typ=13.9, m0=14.8, name='N4-bed')
else:
    make_r1(); make_r3(); make_n4()
