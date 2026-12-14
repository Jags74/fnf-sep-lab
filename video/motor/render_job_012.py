import asyncio, base64, json, sys, os, pathlib
# Reel del 012 (pista a 86 BPM, sin calentamiento). Rutas de clips y salidas: las de la sesión original; ajustarlas.
# Los clips de tc/ ya vienen reencuadrados a 1080×796 (ventana) o 1080×1920 (intro) en primer plano,
# sin nadie detrás y con el rótulo de la valla borrado (ver la sección «Primeros planos» de video/LEEME.md).
# Dos atletas: Jorge y su compañero (shoulder-to-overhead, peso muerto, flexiones diamante y dos planos de la intro).
# Sin toma real de clean & jerk ni de squat clean: solo aparecen en la lista del Bloque 1.
# Descartados: la carrera del compañero (se ve el rótulo «arena» de la instalación) y sus clips de comba y hang
# power clean (gente detrás).
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c12/tc/'; J = '/home/claude/c12/job/'
WIN = {'x': 0, 'y': 0, 'w': 1080, 'h': 796}
def M(file, a=0.0, b=None, rate=None):
    b = b if b is not None else a + B6
    seg = {'from': a, 'to': b}
    if rate: seg['rate'] = rate
    return {'file': file+'.mp4', 'crop': WIN, 'segs': [seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_012.txt').read_text(),
  'media': {
    'Dobles de comba': M('comba'), 'Carrera': [M('carrera'), None, None],
    'Shoulder-to-overhead': M('stoh_p'), 'Hang power clean': M('hpc'), 'Front squat': M('fs'),
    'Peso muerto': M('dl_p'), 'Press de banca': M('bench'), 'Dominadas': M('pull'), 'Flexiones diamante': M('diamond_p')},
  'intro': {'file': 'i_thr.mp4', 'segs': [{'file': 'i_thr.mp4', 'from': 0, 'to': 4*H}, {'file': 'i_stoh_p.mp4', 'from': 0, 'to': 4*H},
            {'file': 'i_pull.mp4', 'from': 0.3, 'to': 0.3+3*H}, {'file': 'i_dl_p.mp4', 'from': 0, 'to': 3*H}, {'file': 'i_comba.mp4', 'from': 0, 'to': 2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('outro', 0, 4.16)}
BEATS = [8, 6, 4,4,4,4,4, 6, 4,4,4,4, 6,6]
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
CLIPS = ['comba','carrera','stoh_p','hpc','fs','dl_p','bench','pull','diamond_p','outro','i_thr','i_stoh_p','i_pull','i_dl_p','i_comba']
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
        os.makedirs(J, exist_ok=True); json.dump(sc, open(J+'timeline12.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c12/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c12/st/{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
