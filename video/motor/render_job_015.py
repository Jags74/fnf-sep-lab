import asyncio, base64, json, sys, os, pathlib
# Reel del 015 (pista a 86 BPM). Rutas de clips y salidas: las de la sesión original; ajustarlas.
# Tomas reales en primer plano: trineo de Jorge (74133) y de una atleta (81564, xmax 585 por una persona a la derecha),
# goblet squat de Jorge (clip del 029, otro tramo) y walking lunges de otro atleta (71931), estos dos con el fondo
# desenfocado (fondo 4.5): había gente detrás. Sin toma: back squat (el 81592 es front squat): solo en la lista.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c12/tc/'; J = '/home/claude/c12/job/'
WIN = {'x': 0, 'y': 0, 'w': 1080, 'h': 796}
def M(file, a=0.0, b=None, rate=None):
    b = b if b is not None else a + B6
    seg = {'from': a, 'to': b}
    if rate: seg['rate'] = rate
    return {'file': file+'.mp4', 'crop': WIN, 'segs': [seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_015.txt').read_text(),
  'media': {
    'Back squat': None, 'Carrera con trineo': [M('x15_sled1'), M('x15_sled2')], 'Goblet squat': M('x15_gob'),
    'Walking lunges': M('x15_lunge')},
  'intro': {'file': 'i15_sled.mp4', 'segs': [{'file': 'i15_sled.mp4', 'from': 0, 'to': 4*H}, {'file': 'i15_gob.mp4', 'from': 0, 'to': 4*H},
            {'file': 'i15_sledw.mp4', 'from': 0, 'to': 3*H}, {'file': 'i15_gob2.mp4', 'from': 0, 'to': 3*H}, {'file': 'i15_lunge.mp4', 'from': 0, 'to': 2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('x15_outro', 0, 4.16)}
BEATS = [8, 6, 4,4,4,4, 6,6]
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
CLIPS = ['x15_sled1','x15_sled2','x15_gob','x15_lunge','x15_outro','i15_sled','i15_gob','i15_sledw','i15_gob2','i15_lunge']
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
        os.makedirs(J, exist_ok=True); json.dump(sc, open(J+'timeline15.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c12/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c12/st/x15_{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
