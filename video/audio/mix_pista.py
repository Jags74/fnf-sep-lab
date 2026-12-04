"""Mezcla de un reel con su propia pista: tempo, tramo y ganancia de música configurables (ver video/LEEME.md)."""
import json, numpy as np, scipy.signal as sg, librosa, wave, sys
sys.path.insert(0, '/home/claude/chatvid')
from sfx import whoosh, impact, tick, thump, SR, db

rng = np.random.default_rng(7)

def smooth_noise(n, fc):
    x = rng.standard_normal(n); b, a = sg.butter(2, fc / (SR / 2)); y = sg.filtfilt(b, a, x); return y / (np.abs(y).max() + 1e-9)

def tv_bandpass(x, fc, q):
    out = np.zeros_like(x); zi = None; blk = 256
    for i in range(0, len(x), blk):
        f = float(np.clip(fc[min(i, len(x) - 1)], 60, SR / 2 - 200)); b, a = sg.iirpeak(f / (SR / 2), Q=q)
        if zi is None: zi = np.zeros(max(len(a), len(b)) - 1)
        out[i:i + blk], zi = sg.lfilter(b, a, x[i:i + blk], zi=zi)
    return out

def peak_eq(f0, gain_db, q):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]); a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A]); return b / a[0], a / a[0]

def roar(dur=2.8):
    n = int(dur * SR); t = np.arange(n) / SR
    f0 = np.interp(t, [0, .1, .35, .8, 1.4, 1.9, dur], [90, 140, 172, 160, 118, 84, 70]) * (1 + .07 * smooth_noise(n, 25))
    ph = np.cumsum(f0) / SR; saw = 2 * (ph % 1) - 1
    sub = np.sign(np.sin(2 * np.pi * np.cumsum(f0 / 2) / SR)) * np.interp(t, [0, .15, 1.5, 2.0, dur], [0, .7, .6, 0, 0])
    src = (saw + .6 * sub) * (1 + .6 * smooth_noise(n, 60))
    asp = rng.standard_normal(n) * (.45 + .55 * np.clip(saw, 0, 1))
    exc = .7 * src + .55 * asp
    F = [(np.interp(t, [0, .3, 1.0, dur], [360, 720, 620, 380]), 5, 1.0), (np.interp(t, [0, .3, 1.0, dur], [900, 1350, 1200, 950]), 6, .65),
         (np.full(n, 2400.), 7, .32), (np.full(n, 3400.), 8, .18)]
    y = sum(tv_bandpass(exc, fc, q) * g for fc, q, g in F)
    snarl = sg.lfilter(*sg.butter(2, 2500 / (SR / 2), 'high'), rng.standard_normal(n)) * np.exp(-t * 9) * np.clip(t / .02, 0, 1) * .35
    env = (1 - np.exp(-t / .05)) * np.where(t < 1.05, 1, np.exp(-(t - 1.05) * 2.6))
    y = y / (np.abs(y).max() + 1e-9) * env + snarl
    y = np.tanh(2.4 * y) / np.tanh(2.4)
    body = sg.lfilter(*sg.butter(2, 160 / (SR / 2)), np.sin(2 * np.pi * np.cumsum(f0 * .5) / SR)) * env * .9
    y = y + body; y /= np.abs(y).max()
    L = int(1.8 * SR); tl = np.arange(L) / SR; out = []
    for ch in range(2):
        ir = rng.standard_normal(L) * np.exp(-tl * 3.2); ir = sg.lfilter(*sg.butter(2, 3800 / (SR / 2)), ir); ir /= np.sqrt((ir ** 2).sum())
        wet = sg.fftconvolve(y, ir)[:n + L]; dry = np.pad(y, (0, L)); m = min(len(wet), len(dry)); wet, dry = wet[:m], dry[:m]
        out.append(dry * .82 + wet * .45)
    s = np.stack(out, 1); return s / np.abs(s).max()

def key(seed):
    r = np.random.default_rng(seed); n = int(.07 * SR); t = np.arange(n) / SR
    click = sg.lfilter(*sg.butter(2, [2600 / (SR / 2), 5200 / (SR / 2)], 'band'), r.standard_normal(n)) * np.exp(-t / .0025)
    body = sg.lfilter(*sg.butter(2, [700 / (SR / 2), 1400 / (SR / 2)], 'band'), r.standard_normal(n)) * np.exp(-t / .007) * .5
    f = 200 + r.uniform(-30, 30); thock = np.sin(2 * np.pi * f * t) * np.exp(-t / .016) * .35
    up = np.zeros(n); k = int(r.uniform(.035, .05) * SR); m = min(n - k, int(.01 * SR)); up[k:k + m] = sg.lfilter(*sg.butter(2, 3000 / (SR / 2), 'high'), r.standard_normal(m)) * np.exp(-np.arange(m) / SR / .002) * .25
    y = click + body + thock + up; y /= np.abs(y).max(); pan = r.uniform(.35, .65)
    return np.stack([y * np.cos(pan * np.pi / 2), y * np.sin(pan * np.pi / 2)], 1) * 1.3 * r.uniform(.7, 1)

_kseed = [0]
def typing(put, at, dur, gdb):
    r = np.random.default_rng(int(at * 1000)); x = at
    while x < at + dur: _kseed[0] += 1; put(key(_kseed[0]), x, gdb + r.uniform(-2, 1), -1.5); x += r.uniform(.034, .058)

def main(tl_path, music_path, m0, out, mus_db=-8.0):
    sc = json.load(open(tl_path)); total = sc[-1][1] + sc[-1][2]; N = int(total * SR)
    y, _ = librosa.load(music_path, sr=SR, mono=False, offset=m0, duration=total + 1)
    mus = y.T[:N + SR].copy(); mus /= np.abs(mus).max()
    t = np.arange(len(mus)) / SR
    logo_t = [s[1] for s in sc if s[0] == 'logo'][0]
    # parada de cinta antes del rugido
    a = logo_t - .45; i0, i1 = int(a * SR), int(logo_t * SR)
    u = np.linspace(0, 1, i1 - i0); speed = 1 - .88 * u ** 1.4; pos = i0 + np.cumsum(speed)
    stop = np.stack([np.interp(pos, np.arange(len(mus)), mus[:, c]) for c in range(2)], 1) * (1 - u ** 2)[:, None]
    mus[i0:i1] = stop; mus[i1:] = 0
    g = np.ones(len(mus))
    def duck(at, depth_db, att=.03, hold=.18, rel=.35):
        a0 = at - att; i = (t >= a0) & (t < at); r = (t[i] - a0) / att; g[i] = np.minimum(g[i], db(depth_db * r))
        i = (t >= at) & (t < at + hold); g[i] = np.minimum(g[i], db(depth_db))
        j = (t >= at + hold) & (t < at + hold + rel); r = (t[j] - at - hold) / rel; g[j] = np.minimum(g[j], db(depth_db * (1 - r)))
    sfx = np.zeros((len(mus), 2)); hits = []
    def put(snd, at, gdb, dk=None, main=False):
        i = int(max(0, at) * SR); s = snd * db(gdb); j = min(len(sfx), i + len(s)); sfx[i:j] += s[:j - i]
        if dk is not None:
            pk = at + np.argmax(np.abs(snd).sum(1)) / SR; duck(pk, dk, hold=min(.25, len(snd) / SR * .4))
            if main: hits.append(pk)
    for kind, st, du, *extra in sc:
        if kind == 'intro':
            ta = st + INTRO_TITLE
            put(whoosh(.5, 300, 4200, 800, .85), ta - .43, -4, -6, True); put(impact(1.1), ta, -3, -9, True)
        elif kind == 'blockr':
            put(whoosh(.62, 400, 5200, 900, .55), st - .12, -3, -7, True); put(impact(.8), st + .36, -6, -8, True)
        elif kind == 'exw':
            nm, cue = extra[0].upper(), extra[1]
            d1 = min(.55, max(.18, len(nm) * .02)); typing(put, st + .16, d1, -12)
            if cue: typing(put, st + .16 + d1 + .08, min(.55, max(.18, len(cue) * .014)), -16)
        elif kind == 'keys':
            put(whoosh(.4, 600, 4500, 1100, .75), st - .3, -3, -8, True)
        elif kind == 'outro':
            put(whoosh(.45, 600, 4800, 1100, .75), st - .34, -3, -8, True); put(impact(1.0), st + .4, -10, -8, True)
        elif kind == 'logo':
            put(REAL_ROAR, st - ROAR_PEAK, -1); put(impact(1.2), st, -5)
    # música: más baja y con un hueco en presencias (2,5-4 kHz) para que los efectos se oigan nítidos
    b, a = peak_eq(3200, -4.5, .8); mus = sg.lfilter(b, a, mus, axis=0)
    musg = mus * g[:, None] * db(mus_db)
    for h in hits[:40]:
        i, j = int(h * SR), int((h + .12) * SR)
        e = lambda x: 10 * np.log10(np.mean(x[i:j] ** 2) + 1e-12)
        print(f'{h:6.2f}s  efecto-música {e(sfx) - e(musg):+5.1f} dB')
    mix = musg + sfx
    mix = mix[:N]; fade = int(.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    mix = mix / np.abs(mix).max() * db(-1)
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())

P = 0.4761
INTRO_TITLE = 6 * P  # se sobrescribe desde fuera si cambia la pista
_r, _ = librosa.load('/home/claude/clips/src/roar.mp3', sr=SR, mono=False, offset=9.45, duration=2.6)
_r = _r.T if _r.ndim == 2 else np.stack([_r, _r], 1)
_env = np.abs(_r).sum(1); ROAR_PEAK = float(np.argmax(sg.convolve(_env, np.ones(2400) / 2400, 'same')) / SR)
_f = int(.45 * SR); _r[-_f:] *= np.linspace(1, 0, _f)[:, None]; _r[:240] *= np.linspace(0, 1, 240)[:, None]
REAL_ROAR = _r / np.abs(_r).max()
print('roar peak at', round(ROAR_PEAK, 3), 's into excerpt')
if __name__ == '__main__':
    # uso: python3 mix_pista.py timeline.json pista.mp3 inicio_s salida.wav ganancia_musica_db titulo_intro_s
    # 029: timeline29b.json tyson.mp3 65.096 mix.wav -9.2 2.78984  (título en el compás 2 a 86 BPM)
    a = sys.argv[1:]
    INTRO_TITLE = float(a[5])
    main(a[0], a[1], float(a[2]), a[3], float(a[4]))
