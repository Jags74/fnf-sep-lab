import asyncio, base64, json, sys, os, pathlib
# Reel del 025 (pista fija a 86 BPM). Rutas de clips y salidas: las de la sesión original; ajustarlas.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c25/tc/'
def C(y, h=796): return {'x':0,'y':y,'w':1080,'h':h}
def M(file, a, b=None, y=0, rate=None):
    b = b if b is not None else a + B6
    seg = {'from':a,'to':b}
    if rate: seg['rate']=rate
    return {'file':file+'.mp4','crop':C(y),'segs':[seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_025.txt').read_text(),
  'media': {
    'Peso muerto': [M('dl', 0.5, y=450), M('dl', 5.0, y=450), M('dl', 9.5, y=450)],
    'Dominadas': M('barra', 2.4, y=100), 'Chest-to-bar': M('bpu', 5.6, y=150), 'Press de banca': M('banca', 0.4, y=500),
    'Flexiones en anillas': M('anillas', 2.0, y=200), 'Bar muscle': M('bmu', 3.6, y=0),
    'Carrera': [M('carrera', 5.0, y=450), M('carrera', 15.0, y=250)], 'Remo': M('remo', 1.0, y=550)},
  'intro': {'file':'bmu.mp4','segs':[{'file':'bmu.mp4','from':4.0,'to':4.0+4*H},{'file':'dl.mp4','from':9.3,'to':9.3+4*H},
            {'file':'bpu.mp4','from':7.4,'to':7.4+3*H},{'file':'carrera.mp4','from':15.4,'to':15.4+3*H},{'file':'anillas.mp4','from':4.0,'to':4.0+2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('carrera', 25.3, 25.3+6*Q, y=900)}
BEATS = [8, 6,4,4,4, 6,4,4,4,4, 6,4,4,4,4, 6,6]  # sin clip de flexiones diamante: esa escena no existe
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
FILES = [D+f+'.mp4' for f in ['dl','barra','bpu','banca','anillas','bmu','carrera','remo']] + ['/home/claude/logo_in/symbol.png']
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
        json.dump(sc, open('/home/claude/c25/job/timeline25.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c25/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c25/st/{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
