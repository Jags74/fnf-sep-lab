import asyncio, base64, json, sys, os, pathlib
# Reel del 023 (pista a 86 BPM). Rutas de clips y salidas: las de la sesión original; ajustarlas.
# Sin calentamiento. Front squat y squat clean con kettlebell (no había toma con mancuerna); clean & jerk del clip del 022; carrera del 024; dominadas y flexiones del 029.
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q  # pistas a 86 BPM: ejercicio = 1 compás
D = '/home/claude/c23/tc/'
def C(y, h=796): return {'x':0,'y':y,'w':1080,'h':h}
def M(file, a, b=None, y=0, rate=None):
    b = b if b is not None else a + B6
    seg = {'from':a,'to':b}
    if rate: seg['rate']=rate
    return {'file':file+'.mp4','crop':C(y),'segs':[seg]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (pathlib.Path(__file__).parent / 'entreno_023.txt').read_text(),
  'media': {
    'Snatch': M('snatch', 6.6, y=260), 'Front squat': M('kb', 20.15, y=440), 'Clean & jerk': M('cj', 14.2, y=230),
    'Squat clean': M('kb', 16.3, y=440), 'Devil press': M('devil', 3.9, 3.9+3.5, y=620, rate=round(3.5/B6,4)),
    'Carrera': M('carrera', 1.0, y=980), 'Dominadas': M('dominadas', 4.5, y=40), 'Flexiones': M('flexiones', .3, y=140)},
  'intro': {'file':'devil.mp4','segs':[{'file':'devil.mp4','from':6.3,'to':6.3+4*H},{'file':'snatch.mp4','from':7.6,'to':7.6+4*H},
            {'file':'kb.mp4','from':17.6,'to':17.6+3*H},{'file':'cj.mp4','from':15.3,'to':15.3+3*H},{'file':'dominadas.mp4','from':5.0,'to':5.0+2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('snatch', 23.5, 23.5+6*Q, y=380)}
BEATS = [8, 6,4,4,4,4,4,4, 4,4,4, 6,6]  # sin calentamiento
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
FILES = [D+f+'.mp4' for f in ['snatch','kb','cj','devil','carrera','dominadas','flexiones']] + ['/home/claude/logo_in/symbol.png']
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
        json.dump(sc, open('/home/claude/c23/job/timeline23.json','w'))
        if mode == 'stills':
            os.makedirs('/home/claude/c23/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.6 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t)
                open(f'/home/claude/c23/st/{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
