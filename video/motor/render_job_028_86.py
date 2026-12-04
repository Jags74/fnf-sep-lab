# Reel del 028 rehecho con la pista fija (86 BPM). Rutas de la sesión original: ajustarlas.
import asyncio, base64, json, sys
from playwright.async_api import async_playwright
H = 0.34873; Q = 2*H; P = Q; B6 = 4*Q; B2 = 2*Q  # pista fija a 86 BPM: ejercicio = 1 compás
D = '/home/claude/clips/tc/'
def C(y, h=796): return {'x':0,'y':y,'w':1080,'h':h}
def M(file, a, b=None, y=0, rate=None, fx=0):
    b = b if b is not None else a + B6
    seg = {'from':a,'to':b}
    if rate: seg['rate']=rate
    return {'file':file+'.mp4','crop':C(y),'segs':[seg],'fx':fx}
JOB = {'reel': True, 'logo': 'symbol.png',
  'media': {
    'SkiErg': M('09512147', .3, y=260), 'Curl de bíceps': M('d0b02830', .5, y=420), 'Extensión de tríceps': M('db645525', 4.0, y=200),
    'Empuje de trineo': M('b26e88fc', 7.0, 9.28, y=120, rate=2.28/B6), 'Press de pecho': M('d90f42c3', .3, y=60), 'Snatch': M('fbc33f23', 7.6, y=300),
    'Farmer': M('98207', .8, y=500), 'Remo sentado': M('1082940a', 14.0, y=160), 'Elevación de talones': M('470ce305', 14.0, y=880), 'Curl femoral': M('092acf08', 2.8, y=230)},
  'intro': {'file':'b26e88fc.mp4','segs':[{'file':'b26e88fc.mp4','from':7.0,'to':7.0+4*H},{'file':'fbc33f23.mp4','from':9.2,'to':9.2+4*H},{'file':'09512147.mp4','from':4.0,'to':4.0+3*H},{'file':'98207.mp4','from':3.0,'to':3.0+3*H},{'file':'092acf08.mp4','from':6.3,'to':6.3+2*H}]},
  'introStyle': 'montage', 'introTitleAt': 4*Q, 'introLabel': 'ENTRENO',
  'outro': M('98207', 3.7, 3.7+6*Q, y=600)}
BEATS = [8, 4,4,4,4, 4,4,4,4, 6,4,4,4,4, 6,6]  # cabecera con 4 ejercicios: 6 tiempos
JOB['durs'] = [round(x*Q,4) for x in BEATS] + [3.6]
FILES = [D+f+'.mp4' for f in ['09512147','d0b02830','db645525','b26e88fc','d90f42c3','fbc33f23','98207','1082940a','470ce305','092acf08']] + ['/home/claude/logo_in/symbol.png']
async def main(mode, full, out):
    JOB['full'] = full
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file:///home/claude/vid/dist/render.html')
        await pg.set_input_files('#f', FILES)
        await pg.wait_for_function("document.getElementById('st').textContent.includes('symbol.png')", timeout=120000)
        await pg.evaluate("job => setup(job)", JOB)
        sc = await pg.evaluate("() => TL.scenes.map(s => [s.kind, +s.start.toFixed(3), +s.dur.toFixed(3), s.kind==='exw' ? s.data.it.name : s.group, s.kind==='exw' ? (s.data.it.cue||'') : ''])")
        json.dump(sc, open('/home/claude/clips/timeline028b.json','w'))
        if mode == 'stills':
            for i,s in enumerate(sc):
                if s[0] in ('exw','intro','outro'):
                    d = await pg.evaluate("t => still(t)", s[1]+s[2]*0.5)
                    open(f'/home/claude/clips/st/{out}{i:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        else:
            d = await pg.evaluate("() => render()")
            open(out,'wb').write(base64.b64decode(d))
        print(len(sc), 'scenes', 'errors', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]=='full', sys.argv[3]))
