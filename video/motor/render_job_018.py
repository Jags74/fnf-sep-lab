import asyncio, base64, json, sys, os, pathlib
# Reel del 018 (pista a 86 BPM). Rutas de clips y salidas: las de la sesión original; ajustarlas.
# Tomas reales en primer plano: row de Jorge (82580, otro tramo que el del 017 y el 021), extensiones de tríceps en polea
# de Jorge (clip del 027), SkiErg de Jorge (49653, fondo desenfocado: había gente detrás), remo sentado de otro atleta
# (clip del 008), assault bike de una atleta (53588) y empuje de pectoral de otra atleta (clip del 027, fondo
# desenfocado). Sin toma: curl de bíceps en polea, solo en la lista. Intro: SkiErg, tríceps (clip del 029), remo sentado,
# pectoral y assault bike. Cierre: remo sentado.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c12/tc/'; J = '/home/claude/c12/job/'
WIN = {'x': 0, 'y': 0, 'w': 1080, 'h': 796}
def M(file, a=0.0, b=None, rate=None):
    b = b if b is not None else a + B6
    seg = {'from': a, 'to': b}
    if rate: seg['rate'] = rate
    return {'file': file+'.mp4', 'crop': WIN, 'segs': [seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_018.txt').read_text(),
  'media': {
    'Row': M('x18_row'), 'Curl de bíceps': None, 'Extensiones de tríceps': M('x18_tri'),
    'SkiErg': M('x18_ski'), 'Remo sentado': M('x18_rs'), 'Assault bike': M('x18_bike'), 'Empuje de pectoral': M('x18_pec')},
  'intro': {'file': 'i18_ski.mp4', 'segs': [{'file': 'i18_ski.mp4', 'from': 0, 'to': 4*H}, {'file': 'i18_tri.mp4', 'from': 0, 'to': 4*H},
            {'file': 'i18_rs.mp4', 'from': 0, 'to': 3*H}, {'file': 'i18_pec.mp4', 'from': 0, 'to': 3*H}, {'file': 'i18_bike.mp4', 'from': 0, 'to': 2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('x18_outro', 0, 4.16)}
BEATS = [8, 4, 4,4, 4, 4,4, 4, 4,4, 6,6]
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
CLIPS = ['x18_row','x18_tri','x18_ski','x18_rs','x18_bike','x18_pec','x18_outro','i18_ski','i18_tri','i18_rs','i18_pec','i18_bike']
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
        os.makedirs(J, exist_ok=True); json.dump(sc, open(J+'timeline18.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c12/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c12/st/x18_{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
