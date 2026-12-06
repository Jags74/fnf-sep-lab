import asyncio, base64, json, sys, os, pathlib
# Reel del 027 (pista fija a 86 BPM; ocho estaciones repartidas en dos bloques). Rutas de clips y salidas: las de la sesión original; ajustarlas.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c27/tc/'
def C(y, h=796): return {'x':0,'y':y,'w':1080,'h':h}
def M(file, a, b=None, y=0, rate=None):
    b = b if b is not None else a + B6
    seg = {'from':a,'to':b}
    if rate: seg['rate']=rate
    return {'file':file+'.mp4','crop':C(y),'segs':[seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_027.txt').read_text(),
  'media': {
    'Remo': M('remo', 2.5, y=250), 'SkiErg': M('skierg', 2.0, y=350), 'Carrera': M('carrera', 2.0, y=700),
    'Empuje pectoral': M('pectoral', 12.0, y=450), 'Extensión de cuádriceps': M('cuadriceps', 0.5, y=350), 'Jalón': M('jalon', 4.5, y=150),
    'Hip thrust': M('hipthrust', 4.0, y=750), 'Curl martillo': M('martillo', 2.0, y=400), 'Extensión de tríceps': M('triceps', 0.6, y=450),
    'Curl femoral': M('femoral', 0.0, 2.0, y=0, rate=2.0/B6)},
  'intro': {'file':'hipthrust.mp4','segs':[{'file':'hipthrust.mp4','from':5.5,'to':5.5+4*H},{'file':'skierg.mp4','from':3.0,'to':3.0+4*H},
            {'file':'carrera.mp4','from':4.0,'to':4.0+3*H},{'file':'martillo.mp4','from':3.0,'to':3.0+3*H},{'file':'jalon.mp4','from':6.0,'to':6.0+2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('sprint', 3.9, 3.9+6*Q, y=250)}
BEATS = [8, 4,4,4,4, 6,4,4,4, 6,4,4,4,4, 6,6]  # sin clip de sentadilla isométrica: esa escena no existe
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
FILES = [D+f+'.mp4' for f in ['remo','skierg','carrera','pectoral','cuadriceps','jalon','hipthrust','martillo','triceps','femoral','sprint']] + ['/home/claude/logo_in/symbol.png']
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
        json.dump(sc, open('/home/claude/c27/job/timeline27.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c27/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c27/st/{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
