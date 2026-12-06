import asyncio, base64, json, sys, os, pathlib
# Reel del 022 (pista a 86 BPM). Rutas de clips y salidas: las de la sesión original; ajustarlas.
# Clips reutilizados: trineo y press inclinado del 008, carrera del 025, sprint del 027.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c22/tc/'
def C(y, h=796): return {'x':0,'y':y,'w':1080,'h':h}
def M(file, a, b=None, y=0, rate=None):
    b = b if b is not None else a + B6
    seg = {'from':a,'to':b}
    if rate: seg['rate']=rate
    return {'file':file+'.mp4','crop':C(y),'segs':[seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_022.txt').read_text(),
  'media': {
    'Empuje de trineo': M('trineo', 2.6, y=250), 'Carrera': M('carrera', 19.0, y=350), 'Press inclinado': M('pressinc2', 8.6, y=400),
    'Clean': M('cj', 3.4, y=250), 'Chin-ups': M('chinup', 4.2, y=100), 'Sprint': M('sprint', 4.4, y=300)},
  'intro': {'file':'cj.mp4','segs':[{'file':'cj.mp4','from':6.4,'to':6.4+4*H},{'file':'chinup.mp4','from':8.6,'to':8.6+4*H},
            {'file':'trineo.mp4','from':5.0,'to':5.0+3*H},{'file':'sprint.mp4','from':5.6,'to':5.6+3*H},{'file':'pressinc2.mp4','from':9.6,'to':9.6+2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('chinup', 13.9, 13.9+6*Q, y=300)}
BEATS = [8, 6,4,4,4,4,4,4, 6,6]  # sin calentamiento
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
FILES = [D+f+'.mp4' for f in ['trineo','carrera','pressinc2','cj','chinup','sprint']] + ['/home/claude/logo_in/symbol.png']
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
        json.dump(sc, open('/home/claude/c22/job/timeline22.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c22/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c22/st/{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
