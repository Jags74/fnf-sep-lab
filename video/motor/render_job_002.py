import asyncio, base64, json, sys, os, pathlib
# Reel del 002 (pista a 86 BPM). Rutas de clips y salidas: las de la sesión original; ajustarlas.
# Montado con clips ya disponibles, reencuadrados en primer plano con encuadre.py y sin nadie detrás: trineo (límites
# xmin/xmax por gente al fondo), peso muerto y double unders de Jorge (xmin 150 por una persona sentada a la izquierda),
# press de banca del compañero y STOH de Jorge con las letras MATRIX de la valla borradas (logo + ref).
# Completado el 18/12/2026 con tomas reales nuevas: burpee pull-ups de Jorge (73060), hang power clean de Jorge con la
# valla de fondo (83157) y suicidios de otro atleta (74393, xmax 585 para dejar fuera las letras MATRIX de la valla).
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c12/tc/'; J = '/home/claude/c12/job/'
WIN = {'x': 0, 'y': 0, 'w': 1080, 'h': 796}
def M(file, a=0.0, b=None, rate=None):
    b = b if b is not None else a + B6
    seg = {'from': a, 'to': b}
    if rate: seg['rate'] = rate
    return {'file': file+'.mp4', 'crop': WIN, 'segs': [seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_002.txt').read_text(),
  'media': {
    'Empuje de trineo': M('x02_trineo'), 'Peso muerto': M('x02_dl'), 'Press de banca': M('x02_bench'), 'Burpee pull-ups': M('x02_bpu'),
    'Double unders': M('x02_du'), 'Hang power clean': M('x02_hpc'), 'Shoulder-to-overhead': M('x02_stoh'), 'Suicidios': M('x02_suic')},
  'intro': {'file': 'i02_trineo.mp4', 'segs': [{'file': 'i02_trineo.mp4', 'from': 0, 'to': 4*H}, {'file': 'i02_bench.mp4', 'from': 0, 'to': 4*H},
            {'file': 'i02_dl.mp4', 'from': 0, 'to': 3*H}, {'file': 'i02_du.mp4', 'from': 0, 'to': 3*H}, {'file': 'i02_stoh.mp4', 'from': 0, 'to': 2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('x02_outro', 0, 4.16)}
BEATS = [8, 6, 4,4,4,4, 6, 4,4,4,4, 6,6]
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
CLIPS = ['x02_trineo','x02_dl','x02_bench','x02_du','x02_stoh','x02_outro','x02_bpu','x02_hpc','x02_suic','i02_trineo','i02_bench','i02_dl','i02_du','i02_stoh']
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
        os.makedirs(J, exist_ok=True); json.dump(sc, open(J+'timeline02.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c12/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c12/st/x02_{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
