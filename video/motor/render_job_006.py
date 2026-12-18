import asyncio, base64, json, sys, os, pathlib
# Reel del 006 (pista a 86 BPM). Rutas de clips y salidas: las de la sesión original; ajustarlas.
# Tomas reales en primer plano de los seis puestos: cuerda de combate de Jorge (81597, fondo desenfocado: había una
# persona detrás), trineo de una atleta (83162, xmax 545 para dejar fuera a la gente de la derecha), farmer carry de
# espaldas (98207), comba de Jorge (83170), complex con barra de Jorge (83157) y pull-ups de Jorge (79199, otro tramo que el del 009;
# el 83164 solo daba la cara desde abajo). Intro: cuerda, complex (83166, fondo desenfocado), sprint (83170), farmer y trineo.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c12/tc/'; J = '/home/claude/c12/job/'
WIN = {'x': 0, 'y': 0, 'w': 1080, 'h': 796}
def M(file, a=0.0, b=None, rate=None):
    b = b if b is not None else a + B6
    seg = {'from': a, 'to': b}
    if rate: seg['rate'] = rate
    return {'file': file+'.mp4', 'crop': WIN, 'segs': [seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_006.txt').read_text(),
  'media': {
    'Desplazamientos con cuerda': M('x06_cuerda'), 'Empuje de trineo': M('x06_trineo'), 'Farmer carry': M('x06_farmer'),
    'Saltos de comba': M('x06_comba'), 'Complex con barra': M('x06_complex'), 'Pull-ups': M('x06_pull')},
  'intro': {'file': 'i06_cuerda.mp4', 'segs': [{'file': 'i06_cuerda.mp4', 'from': 0, 'to': 4*H}, {'file': 'i06_complex.mp4', 'from': 0, 'to': 4*H},
            {'file': 'i06_sprint.mp4', 'from': 0, 'to': 3*H}, {'file': 'i06_farmer.mp4', 'from': 0, 'to': 3*H}, {'file': 'i06_trineo.mp4', 'from': 0, 'to': 2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('x06_outro', 0, 4.16)}
BEATS = [8, 6, 4,4,4,4,4,4, 6,6]
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
CLIPS = ['x06_cuerda','x06_trineo','x06_farmer','x06_comba','x06_complex','x06_pull','x06_outro','i06_cuerda','i06_complex','i06_sprint','i06_farmer','i06_trineo']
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
        os.makedirs(J, exist_ok=True); json.dump(sc, open(J+'timeline06.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c12/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c12/st/x06_{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
