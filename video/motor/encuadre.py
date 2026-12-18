"""Reencuadre cerrado de clips FNF-SEP (primeros planos, ver video/LEEME.md).
Rutas SRC/OUT/BOX y modelo /tmp/yolov8s.pt: las de la sesión del 012; ajustarlas. Requiere ultralytics y opencv.
Uso: python3 reframe.py <nombre> <clip> <t0> <t1> <W>x<H> <modo> [params JSON]
modo 'track': sigue al atleta (caja de persona más grande, suavizada). params: zoom (alto del recorte
  como fracción del alto de la caja), ay (centro vertical como fracción de la caja desde arriba),
  ax (centro horizontal), minh/maxh (límites del alto del recorte en px de origen), sm (suavizado, s),
  ymin (borde superior mínimo del recorte), ymax (borde inferior máximo), xmin/xmax (bordes izquierdo y
  derecho permitidos, para dejar fuera a quien esté al lado).
Opcional en cualquier modo: fondo (desenfoque, p. ej. 4.5) y keep [[x0,y0,x1,y1], ...] (zonas que siguen nítidas):
  segmenta al atleta en cada fotograma (/tmp/yolov8s-seg.pt) y desenfoca todo lo demás.
El origen se escala a 720×1280 antes de recortar: las coordenadas van siempre en ese espacio.
modo 'fixed': recorte fijo. params: x, y, h (el ancho sale de la proporción de salida).
modo 'keys': paneo por fotogramas clave. params: keys [[t, cx, cy, alto], ...] (t en s desde el inicio del tramo).
Comunes: slow (cámara lenta con fotogramas interpolados, p. ej. 0.79), logo [x0, y0, x1, y1] + ref (segundo de un
  fotograma con el rótulo despejado): borra el rótulo de la valla copiando la valla limpia, sin tocar barra ni cuerpo.
"""
import sys, json, subprocess, numpy as np, cv2, os
from scipy.ndimage import gaussian_filter1d

G = ("eq=contrast=1.07:saturation=0.86:gamma=0.97,huesaturation=saturation=-0.25:colors=g,"
     "colorbalance=rs=0.02:bs=-0.03:rm=0.03:bm=-0.03:rh=0.04:gh=0.01:bh=-0.04,curves=master='0/0.02 0.5/0.47 1/0.96'")
SRC = '/home/claude/c12/src/'; OUT = '/home/claude/c12/tc/'; BOX = '/home/claude/c12/boxes/'
os.makedirs(OUT, exist_ok=True); os.makedirs(BOX, exist_ok=True)

def frames(clip, t0, t1, slow=1.0):
    vf = 'fps=30,scale=720:1280:flags=lanczos' if slow == 1.0 else f'fps=30,scale=720:1280:flags=lanczos,minterpolate=fps={30 / slow:.3f}:mi_mode=mci:mc_mode=aobmc:vsbmc=1'
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', SRC + clip + '.mp4', '-t', f'{t1 - t0:.3f}',
           '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (720 * 1280 * 3)
    return np.frombuffer(raw[:n * 720 * 1280 * 3], np.uint8).reshape(n, 1280, 720, 3)

def boxes(clip, t0, t1, F):
    key = f'{BOX}{clip}_{t0:.2f}_{t1:.2f}_{len(F)}.json'
    if os.path.exists(key):
        return json.load(open(key))
    from ultralytics import YOLO
    m = YOLO('/tmp/yolov8s.pt'); out = []
    for i in range(0, len(F), 2):
        r = m(F[i], classes=[0], conf=0.2, imgsz=1280, verbose=False)[0]
        out.append([i, [[float(v) for v in b] + [float(c)] for b, c in zip(r.boxes.xyxy, r.boxes.conf)]])
    json.dump(out, open(key, 'w'))
    return out

def subject(bx, n):
    """Caja del atleta por fotograma: la de mayor área, con continuidad."""
    idx, arr, prev = [], [], None
    for i, bs in bx:
        if not bs:
            continue
        if prev is None:
            b = max(bs, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
        else:
            cx, cy = (prev[0] + prev[2]) / 2, (prev[1] + prev[3]) / 2
            b = max(bs, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]) / (1 + (((b[0] + b[2]) / 2 - cx) ** 2 + ((b[1] + b[3]) / 2 - cy) ** 2) / 4e4))
        prev = b; idx.append(i); arr.append(b[:4])
    arr = np.array(arr); t = np.arange(n)
    return np.stack([np.interp(t, idx, arr[:, k]) for k in range(4)], 1)

class Unlogo:
    """Borra el rotulo de la valla con una mascara fija sacada de un fotograma limpio.
    Solo se borran los pixeles que siguen pareciendose al rotulo: la barra o el cuerpo que pasan por delante se respetan."""
    def __init__(self, clip, t_ref, bb):
        self.bb = bb; x0, y0, x1, y1 = bb
        self.ref = frames(clip, t_ref, t_ref + 0.05)[0].astype(np.int16)
        hsv = cv2.cvtColor(self.ref[y0:y1, x0:x1].astype(np.uint8), cv2.COLOR_BGR2HSV)
        m = ((hsv[..., 2] > 140) & (hsv[..., 1] < 80)).astype(np.uint8) * 255
        self.m = np.zeros((1280, 720), np.uint8); self.m[y0:y1, x0:x1] = m
        self.m = cv2.dilate(self.m, np.ones((3, 3), np.uint8), iterations=2)
        self.clean = cv2.inpaint(self.ref.astype(np.uint8), self.m, 5, cv2.INPAINT_TELEA)
        g = cv2.cvtColor(self.ref.astype(np.uint8), cv2.COLOR_BGR2GRAY)
        self.tpl = g[y0 - 6:y1 + 6, x0 - 6:x1 + 6]
    def __call__(self, im):
        x0, y0, x1, y1 = self.bb
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        win = g[y0 - 36:y1 + 36, x0 - 36:x1 + 36]
        r = cv2.matchTemplate(win, self.tpl, cv2.TM_CCOEFF_NORMED); _, sc, _, loc = cv2.minMaxLoc(r)
        if sc > 0.55:
            self.last = (loc[0] - 30, loc[1] - 30)
        dx, dy = getattr(self, 'last', (0, 0))
        Ms = np.float32([[1, 0, dx], [0, 1, dy]])
        m = cv2.warpAffine(self.m, Ms, (720, 1280))
        ref = cv2.warpAffine(self.ref.astype(np.uint8), Ms, (720, 1280)).astype(np.int16)
        same = (np.abs(im.astype(np.int16) - ref).max(axis=2) < 45).astype(np.uint8) * 255
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        bright = ((hsv[..., 2] > 120) & (hsv[..., 1] < 90)).astype(np.uint8) * 255
        letters = cv2.dilate(cv2.bitwise_and(cv2.bitwise_and(m, same), bright), np.ones((3, 3), np.uint8), iterations=1)
        M = cv2.bitwise_and(letters, m)
        # filas de barra: el fotograma cambia respecto a la referencia en casi todo el ancho del rotulo
        X0, Y0, X1, Y1 = x0 + dx, y0 + dy, x1 + dx, y1 + dy
        diff = (np.abs(im.astype(np.int16) - ref)[Y0:Y1, X0:X1].max(axis=2) > 45)
        rows = diff.mean(axis=1) > 0.4
        rows = np.convolve(rows.astype(float), np.ones(3), 'same') > 0
        M[Y0:Y1][rows] = 0
        clean = cv2.warpAffine(self.clean, Ms, (720, 1280), borderMode=cv2.BORDER_REPLICATE)
        a = cv2.GaussianBlur(M.astype(np.float32) / 255, (0, 0), 1.0)[..., None]
        return (im * (1 - a) + clean * a).astype(np.uint8)

class Fondo:
    """Desenfoca todo menos el atleta (segmentación por fotograma) para que no se reconozca a nadie detrás.
    sigma: desenfoque a un cuarto de resolución; keep: rectángulos [x0,y0,x1,y1] (espacio 720x1280) que se mantienen nítidos."""
    def __init__(self, sigma, keep):
        from ultralytics import YOLO
        self.m = YOLO('/tmp/yolov8s-seg.pt'); self.s = sigma; self.keep = keep; self.prev = None; self.last = None
    def __call__(self, im, rect):
        x, y, w, h = [int(v) for v in rect]
        r = self.m(im, classes=[0], conf=0.15, verbose=False, retina_masks=True, imgsz=1280)[0]
        keep = None
        if r.masks is not None and len(r.masks.data):
            ms = r.masks.data.cpu().numpy()
            if ms.shape[1:] != (1280, 720):
                ms = np.stack([cv2.resize(m, (720, 1280)) for m in ms])
            area = [(m[y:y + h, x:x + w] > 0.5).sum() for m in ms]
            if max(area) > 2000:
                j = int(np.argmax(area))
                keep = (ms[j] > 0.5).astype(np.uint8) * 255
                others = [m for i2, m in enumerate(ms) if i2 != j]
                if others:
                    o = (np.max(others, axis=0) > 0.4).astype(np.uint8) * 255
                    self.other = cv2.bitwise_and(cv2.dilate(o, np.ones((9, 9), np.uint8)), cv2.bitwise_not(keep))
                else:
                    self.other = None
        if keep is None:
            keep = self.last if self.last is not None else np.full((1280, 720), 255, np.uint8)
        self.last = keep
        k = keep.copy()
        for a, b, c, d in self.keep:
            k[b:d, a:c] = 255
        k = cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
        a = cv2.GaussianBlur(k, (0, 0), 7).astype(np.float32) / 255
        if self.prev is not None:
            a = np.maximum(a, 0.6 * self.prev)
        self.prev = a
        if getattr(self, 'other', None) is not None:
            # las demás personas se desenfocan siempre, aunque toquen al atleta
            a = a * (1 - cv2.GaussianBlur(self.other, (0, 0), 3).astype(np.float32) / 255)
        small = cv2.resize(im, (180, 320), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), self.s), (720, 1280), interpolation=cv2.INTER_LINEAR)
        a3 = a[..., None]
        return (im * a3 + bl * (1 - a3)).astype(np.uint8)

def main():
    name, clip, t0, t1, size, mode = sys.argv[1:7]
    p = json.loads(sys.argv[7]) if len(sys.argv) > 7 else {}
    t0, t1 = float(t0), float(t1); W, H = map(int, size.split('x')); asp = W / H
    F = frames(clip, t0, t1, p.get('slow', 1.0)); n = len(F)
    if mode == 'keys':
        K = np.array(p['keys'], float); tt = np.arange(n) / 30
        cx = np.interp(tt, K[:, 0], K[:, 1]); cy = np.interp(tt, K[:, 0], K[:, 2]); ch = np.interp(tt, K[:, 0], K[:, 3])
        cy = gaussian_filter1d(cy, 4, mode='nearest'); cx = gaussian_filter1d(cx, 4, mode='nearest')
    elif mode == 'fixed':
        ch = np.full(n, float(p['h'])); cx = np.full(n, p['x'] + p['h'] * asp / 2); cy = np.full(n, p['y'] + p['h'] / 2)
    else:
        B = subject(boxes(clip, t0, t1, F), n)
        bh = B[:, 3] - B[:, 1]
        sm = p.get('sm', 0.5) * 30
        bh_s = gaussian_filter1d(bh, sm * 2, mode='nearest')
        ch = np.clip(bh_s * p.get('zoom', 0.6), p.get('minh', 200), p.get('maxh', 1280))
        cx = gaussian_filter1d(B[:, 0] + (B[:, 2] - B[:, 0]) * p.get('ax', 0.5), sm, mode='nearest')
        cy = gaussian_filter1d(B[:, 1] + bh * p.get('ay', 0.5), sm, mode='nearest')
    cw = ch * asp
    cw = np.minimum(cw, 720); ch = cw / asp
    x0 = np.clip(cx - cw / 2, p.get('xmin', 0), p.get('xmax', 720) - cw); y0 = np.clip(cy - ch / 2, p.get('ymin', 0), None)
    y0 = np.minimum(y0, np.minimum(1280, p.get('ymax', 1280)) - ch); y0 = np.maximum(y0, 0)
    UL = Unlogo(clip, p['ref'], p['logo']) if 'logo' in p else None
    FD = Fondo(p['fondo'], p.get('keep', [])) if 'fondo' in p else None
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                            '-vf', f'{G},format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-g', '15',
                            OUT + name + '.mp4'], stdin=subprocess.PIPE)
    log = []
    for i in range(n):
        x, y, w, h = x0[i], y0[i], cw[i], ch[i]
        if 'logo' in p:
            F_i = UL(F[i].copy())
        else:
            F_i = F[i]
        if FD is not None:
            F_i = FD(F_i, (x, y, w, h))
        M = np.float32([[W / w, 0, -x * W / w], [0, H / h, -y * H / h]])
        im = cv2.warpAffine(F_i, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        bl = cv2.GaussianBlur(im, (0, 0), 1.6)
        im = cv2.addWeighted(im, 1.55, bl, -0.55, 0)
        enc.stdin.write(im.tobytes())
        log.append([round(float(x)), round(float(y)), round(float(w)), round(float(h))])
    enc.stdin.close(); enc.wait()
    json.dump({'clip': clip, 't0': t0, 't1': t1, 'crop': log}, open(OUT + name + '.json', 'w'))
    print(name, n, 'fotogramas', 'zoom min/max', round(W / max(cw), 2), round(W / min(cw), 2))

main()
