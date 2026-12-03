"""Efectos de sonido sintéticos (originales, sin derechos de terceros) sincronizados con la línea de tiempo del vídeo."""
import numpy as np, scipy.signal as sg, wave, sys
SR = 48000
rng = np.random.default_rng(28)
def db(x): return 10 ** (x / 20)

def whoosh(dur=.5, f0=350, f1=3200, f2=700, peak=.7):
    n = int(dur * SR); x = rng.standard_normal(n); t = np.arange(n) / n
    fc = np.where(t < peak, f0 * (f1 / f0) ** (t / peak), f1 * (f2 / f1) ** ((t - peak) / (1 - peak)))
    out = np.zeros(n); zi = None; blk = 256
    for i in range(0, n, blk):
        f = float(fc[min(i, n - 1)]); b, a = sg.iirpeak(min(f, SR / 2 - 100) / (SR / 2), Q=1.6)
        if zi is None: zi = sg.lfilter_zi(b, a) * 0
        out[i:i + blk], zi = sg.lfilter(b, a, x[i:i + blk], zi=zi)
    env = np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.6)
    y = out * env; y /= np.abs(y).max() + 1e-9
    pan = np.clip(t * 1.4 - .2, 0, 1)  # recorre de izquierda a derecha
    return np.stack([y * np.cos(pan * np.pi / 2), y * np.sin(pan * np.pi / 2)], 1) * 1.3

def impact(dur=.9):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 95 * (42 / 95) ** np.clip(t / .35, 0, 1); ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 5.5)
    click = sg.lfilter(*sg.butter(2, 2500 / (SR / 2), 'high'), rng.standard_normal(n)) * np.exp(-t * 180) * .5
    tail = sg.lfilter(*sg.butter(2, 300 / (SR / 2)), rng.standard_normal(n)) * np.exp(-t * 7) * .6
    y = np.tanh((body + click + tail) * 1.8); y /= np.abs(y).max()
    return np.stack([y, y], 1)

def tick(f=1700, dur=.07):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (f * t - (f * .35) * t * t / dur)) * np.exp(-t * 70)
    y += sg.lfilter(*sg.butter(2, 4000 / (SR / 2), 'high'), rng.standard_normal(n)) * np.exp(-t * 400) * .25
    return np.stack([y, y], 1)

def thump(dur=.25):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 70 * t * (1 - t * 1.2)) * np.exp(-t * 18) + tick(900, dur)[:, 0] * .3
    return np.stack([y, y], 1)

def shimmer(dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * t + i) / (i + 1) for i, f in enumerate([660, 990, 1320, 1980])) * np.exp(-t * 2.4) * (1 - np.exp(-t * 40))
    y *= 1 + .15 * np.sin(2 * np.pi * 6 * t)
    return np.stack([y * .9, np.roll(y, 240)], 1) / 2

def build(scenes, total, out):
    mix = np.zeros((int((total + 1.5) * SR), 2))
    def put(snd, at, gain_db):
        i = int(max(0, at) * SR); s = snd * db(gain_db); j = min(len(mix), i + len(s)); mix[i:j] += s[:j - i]
    for kind, st, du, extra in scenes:
        if kind == 'intro':
            put(impact(), st + .1, -4); put(whoosh(.6, peak=.6), st, -16)
            for i in range(3): put(tick(1500 + i * 150), st + .42 + i * .1, -22)
            put(tick(1200), st + .82, -20)
            for c in extra.get('cuts', []): put(whoosh(.3, 500, 2600, 900, .8), st + c - .24, -19)
        elif kind == 'blockr':
            put(whoosh(.62, 250, 3600, 500, .55), st - .12, -9); put(impact(.8), st + .36, -8)
            put(tick(1300), st + .52, -20)
            for i in range(extra.get('dots', 0)): put(tick(900 + i * 110, .05), st + .67 + i * .08, -27)
            for i in range(extra.get('rows', 0)): put(tick(1900, .05), st + .67 + i * .12, -25)
        elif kind == 'exw':
            put(whoosh(.32, 600, 3000, 1000, .78), st - .25, -15); put(thump(), st + .2, -11)
            put(tick(1600), st + .38, -23)
            if extra.get('cue'): put(tick(1400), st + .52, -25)
            for c in extra.get('cuts', []): put(whoosh(.3, 500, 2600, 900, .8), st + c - .24, -19)
        elif kind == 'keys':
            put(whoosh(.4, 400, 2800, 700, .75), st - .3, -14)
            for i in range(extra.get('rows', 0)): put(thump(), st + .3 + i * .25, -15)
        elif kind == 'outro':
            put(whoosh(.45, 400, 3000, 700, .75), st - .34, -13); put(impact(1.0), st + .4, -7); put(shimmer(), st + .98, -15)
    peak = np.abs(mix).max(); mix = np.tanh(mix / peak * 1.1) / np.tanh(1.1) * db(-1)
    fade = int(.4 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    pcm = (mix[:int(total * SR)] * 32767).astype('<i2')
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

if __name__ == '__main__':
    S = [('intro', 0, 3.12, {'cuts': [1.27, 2.14]}), ('blockr', 3.12, 3.0, {'dots': 5, 'rows': 3}),
         ('exw', 6.12, 2.75, {}), ('exw', 8.87, 2.55, {}), ('blockr', 11.42, 3.0, {'dots': 3, 'rows': 3}),
         ('exw', 14.42, 2.9, {}), ('exw', 17.32, 2.8, {'cuts': [1.1]}), ('blockr', 20.12, 3.3, {'dots': 3, 'rows': 4}),
         ('exw', 23.42, 2.8, {}), ('exw', 26.22, 2.65, {'cue': True}), ('keys', 28.87, 3.6, {'rows': 2}), ('outro', 32.47, 3.39, {})]
    build(S, 35.866, sys.argv[1] if len(sys.argv) > 1 else 'sfx.wav')
