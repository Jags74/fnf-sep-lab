import asyncio, base64, json, sys, os, pathlib
# Reel del 029 (pista a 86 BPM). Rutas de clips y salidas: las de la sesión original; ajustarlas.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c29/tc/'
def C(y, h=796): return {'x':0,'y':y,'w':1080,'h':h}
def M(file, a, b=None, y=0, rate=None):
    b = b if b is not None else a + B6
    seg = {'from':a,'to':b}
    if rate: seg['rate']=rate
    return {'file':file+'.mp4','crop':C(y),'segs':[seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_029.txt').read_text(),
  'media': {
    'Remo': M('remo', 15.5, y=100), 'Goblet': M('goblet', 6.5, y=0), 'Flexiones': M('flexiones', .3, y=140),
    'SkiErg': M('skierg', .5, y=560), 'High pull': M('highpull', .8, y=560), 'Dominadas': M('dominadas', 4.5, y=40),
    'Curl martillo': M('curl', 2.5, y=150), 'Tríceps': M('triceps', 2.5, y=180), 'Elevaciones': M('laterales', 4.2, y=260)},
  'intro': {'file':'highpull.mp4','segs':[{'file':'highpull.mp4','from':.55,'to':.55+4*H},{'file':'dominadas.mp4','from':5.0,'to':5.0+4*H},
            {'file':'skierg.mp4','from':2.4,'to':2.4+3*H},{'file':'goblet.mp4','from':7.4,'to':7.4+3*H},{'file':'remo.mp4','from':16.6,'to':16.6+2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('remo', 24.0, 24.0+6*Q, y=100)}
BEATS = [8, 4,4,4,4, 4,4,4,4, 4,4,4,4, 6,6]
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
FILES = [D+f+'.mp4' for f in ['remo','goblet','flexiones','skierg','highpull','dominadas','curl','triceps','laterales']] + ['/home/claude/logo_in/symbol.png']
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
        json.dump(sc, open('/home/claude/c29/job/timeline29b.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c29/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c29/st/{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
