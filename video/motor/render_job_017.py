import asyncio, base64, json, sys, os, pathlib
# Reel del 017 (pista a 86 BPM, sin calentamiento). Rutas de clips y salidas: las de la sesión original; ajustarlas.
# Montado con clips ya disponibles (remo y chin-ups de sesiones anteriores, clean y diamantes de la sesión del 012),
# reencuadrados en primer plano con encuadre.py: sin nadie detrás (chin-ups con límite derecho xmax 630), rótulo de la
# valla borrado en el clean y rótulo MATRIX fuera de cuadro en los diamantes. Los dos tramos de 50 m de carrera van
# con escena: dos tramos distintos del mismo corredor de espaldas en el campo de fútbol (recorte limitado a la derecha
# del contenedor con escudo, xmin 190). Intro alternando atletas y movimientos: remo, diamantes de Jorge,
# chin-ups, diamantes del compañero (recorte limitado a la izquierda de las letras MATRIX) y chin-ups.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c12/tc/'; J = '/home/claude/c12/job/'
WIN = {'x': 0, 'y': 0, 'w': 1080, 'h': 796}
def M(file, a=0.0, b=None, rate=None):
    b = b if b is not None else a + B6
    seg = {'from': a, 'to': b}
    if rate: seg['rate'] = rate
    return {'file': file+'.mp4', 'crop': WIN, 'segs': [seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_017.txt').read_text(),
  'media': {
    'Remo': M('x17_remo'), 'Chin-ups': M('x17_chin'), 'Hang power clean': M('x17_hpc'),
    'Carrera': [M('x17_run1'), M('x17_run2')], 'Flexiones diamante': M('diamond')},
  'intro': {'file': 'i17_row.mp4', 'segs': [{'file': 'i17_row.mp4', 'from': 0, 'to': 4*H}, {'file': 'i17_dia.mp4', 'from': 0, 'to': 4*H},
            {'file': 'i17_chin.mp4', 'from': 0, 'to': 3*H}, {'file': 'i17_dia_p.mp4', 'from': 0, 'to': 3*H}, {'file': 'i17_chin2.mp4', 'from': 0, 'to': 2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('x17_outro', 0, 4.16)}
BEATS = [8, 4, 4,4, 6, 4,4,4,4, 6,6]
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
CLIPS = ['x17_remo','x17_chin','x17_hpc','diamond','x17_outro','i17_row','i17_chin','i17_dia','i17_dia_p','i17_chin2','x17_run1','x17_run2']
FILES = [D+f+'.mp4' for f in CLIPS] + ['/home/claude/logo_in/symbol.png']
async def main(mode, out):
    JOB['full'] = False
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file:///home/claude/vid/dist/render.html')
        await pg.set_input_files('#f', FILES)
        await pg.wait_for_function("document.getElementById('st').textContent.includes('symbol.png')", timeout=120000)
        await pg.evaluate("job => setup(job)", JOB)
        sc = await pg.evaluate("() => TL.scenes.map(s => [s.kind, +s.start.toFixed(3), +s.dur.toFixed(3), s.kind==='exw' ? s.data.it.name : s.group, s.kind==='exw' ? (s.data.it.cue||'') : ''])")
        os.makedirs(J, exist_ok=True); json.dump(sc, open(J+'timeline17.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c12/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c12/st/x17_{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
