import asyncio, base64, json, sys, os, pathlib
# Reel del 008 (pista fija a 86 BPM, sin calentamiento). Rutas de clips y salidas: las de la sesión original; ajustarlas.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c08/tc/'
def C(y, h=796): return {'x':0,'y':y,'w':1080,'h':h}
def M(file, a, b=None, y=0, rate=None):
    b = b if b is not None else a + B6
    seg = {'from':a,'to':b}
    if rate: seg['rate']=rate
    return {'file':file+'.mp4','crop':C(y),'segs':[seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_008.txt').read_text(),
  'media': {
    'Trineo': M('trineo', 4.4, y=150), 'Burpees': M('burpee', 4.6, y=380), 'Snatch': M('snatchf', 10.5, y=400),
    'Empujes sentados': M('pressent', 0.0, y=500), 'Empujes inclinados': M('pressinc', 3.6, y=250),
    'Carrera': [M('carrera', 0.0, 2.1, y=600, rate=2.1/B6), M('carrera2', 0.9, 2.3, y=750, rate=1.4/B6)],
    'Remos sentados': M('remosent', 4.0, y=500), 'Jalones': M('jalon', 2.7, y=250)},
  'intro': {'file':'snatchm.mp4','segs':[{'file':'snatchm.mp4','from':0.4,'to':0.4+4*H},{'file':'burpee.mp4','from':5.0,'to':5.0+4*H},
            {'file':'trineo.mp4','from':6.0,'to':6.0+3*H},{'file':'skiergf.mp4','from':1.0,'to':1.0+3*H},{'file':'jalon.mp4','from':4.0,'to':4.0+2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('skierg', 31.1, 31.1+6*Q, y=150)}
BEATS = [8, 4,4,4,4, 6,4,4,4,4,4,4, 6,6]  # sin calentamiento (decisión de Jorge)
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
FILES = [D+f+'.mp4' for f in ['trineo','burpee','snatchf','snatchm','pressent','pressinc','carrera','carrera2','remosent','jalon','skierg','skiergf']] + ['/home/claude/logo_in/symbol.png']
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
        json.dump(sc, open('/home/claude/c08/job/timeline08.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c08/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c08/st/{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
