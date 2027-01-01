import asyncio, base64, json, sys, os, pathlib
# Reel del 031 (86 BPM). Solo dos ejercicios: cada uno lleva varias tomas ya reencuadradas (encuadre_031.py), una cada 2 tiempos.
from playwright.async_api import async_playwright
Q = 0.69746; D = '/home/claude/v31/tc/'; R = pathlib.Path(__file__).parent
W = {'x':0,'y':0,'w':1080,'h':796}
def seg(f, beats): return {'file':f+'.mp4','from':0.0,'to':round(beats*Q,5)}
def M(*tomas): return {'file':tomas[0][0]+'.mp4','crop':W,'segs':[seg(*t) for t in tomas]}
JOB = {'reel': True, 'logo': 'symbol.png', 'text': (R/'entreno_031.txt').read_text(),
  'media': {'Carrera': M(('r1',2),('r2',2),('r3',2),('r4',2)),
            'Hang power clean': [M(('a1',2),('a2',2),('a3',2)), M(('b1',2),('b2',2)),
                                 M(('c1',2),('c2',2),('c3',2),('c4',2),('c5',1),('c6',3))]},
  'intro': {'file':'i1.mp4','segs':[seg('i1',2),seg('i2',2),seg('i3',1.5),seg('i4',1.5),seg('i5',1)]},
  'introStyle':'montage','introTitleAt':4*Q,'introLabel':'ENTRENO',
  'outro': M(('o1',2),('o2',3),('o3',3))}   # último levantamiento: empieza con el dedo en alto
BEATS = [8, 4,6,4, 4,8,12, 6,8]
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
FILES = [D+f+'.mp4' for f in 'i1 i2 i3 i4 i5 a1 a2 a3 b1 b2 r1 r2 r3 r4 c1 c2 c3 c4 c5 c6 o1 o2 o3'.split()] + ['/home/claude/v31/symbol.png']
async def main(mode, out):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(); pg.set_default_timeout(3000000); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto(f'file://{R}/dist/render.html'); await pg.set_input_files('#f', FILES)
        await pg.wait_for_function("document.getElementById('st').textContent.includes('symbol.png')")
        await pg.evaluate("job => setup(job)", JOB)
        sc = await pg.evaluate("() => TL.scenes.map(s => [s.kind, +s.start.toFixed(3), +s.dur.toFixed(3), s.kind==='exw' ? s.data.it.name : s.group, s.kind==='exw' ? (s.data.it.cue||'') : ''])")
        json.dump(sc, open('/home/claude/v31/timeline31.json','w'), ensure_ascii=False)
        if mode == 'stills':
            os.makedirs('/home/claude/v31/st', exist_ok=True)
            ts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [s[1]+s[2]*0.75 for s in sc]
            for i,t in enumerate(ts):
                d = await pg.evaluate("t => still(t)", t); open(f'/home/claude/v31/st/{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()"); open(out,'wb').write(base64.b64decode(d))
        print(sc, 'errores', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
