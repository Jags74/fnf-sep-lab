"""Genera la web estática de FNF-SEP LAB a partir de data/entrenos.json.
Uso: python3 lab/build.py   (desde la raíz del repositorio)"""
import html, json, pathlib, re, shutil, datetime
R = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((R / 'data/entrenos.json').read_text(encoding='utf-8'))
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, str(R / 'lab')); import validate, ejercicios  # noqa: E402
AVISOS = validate.avisos(DATA['entrenos'])
CFG = json.loads((R / 'lab/config.json').read_text(encoding='utf-8'))
SITE = CFG['site_url'].rstrip('/') + '/'
V = datetime.datetime.now().strftime('%Y%m%d%H%M')
E = lambda s: html.escape(str(s or ''), quote=True)
WK = sorted(DATA['entrenos'], key=lambda e: e['num'], reverse=True)

def fecha(iso):
    try: y, m, d = iso.split('-'); return f'{d}/{m}/{y}'
    except ValueError: return iso

def dur_corta(e):
    m = re.search(r'≈?\d+(?:–\d+)?\s*min', e['duracion'] or '')
    return m.group(0) if m else (f"{e['duracion_min']} min" if e.get('duracion_min') else (e['duracion'] or '').split('·')[0].strip())

# --- recursos comunes ---
A = R / 'assets'; A.mkdir(exist_ok=True)
shutil.copy(R / 'lab/static/lab.css', A / 'lab.css'); shutil.copy(R / 'lab/static/lab.js', A / 'lab.js'); shutil.copy(R / 'lab/static/ejercicios.js', A / 'ejercicios.js')
(A / 'ejercicios.json').write_text(json.dumps(ejercicios.publicas(DATA['entrenos']), ensure_ascii=False), encoding='utf-8')
shutil.copy(R / 'video/activos/fnf-sep-logo.png', A / 'logo.png')
M = R / 'video/motor'
(A / 'video-engine.js').write_text('/* mp4-muxer 5.2.1 · MIT · (c) Vanilagy */\n' + (M / 'lib/mp4-muxer.min.js').read_text() + '\n' + (M / 'parser.js').read_text() + '\n' + (M / 'engine.js').read_text(), encoding='utf-8')
(R / '.nojekyll').write_text('')

def head(title, desc, url, base, extra=''):
    return f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="FNF-SEP LAB"><meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(url)}"><meta property="og:image" content="{SITE}assets/logo.png">
<meta name="twitter:card" content="summary"><meta name="theme-color" content="#08090b"><link rel="icon" href="{base}assets/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Oswald:wght@500;600;700&display=swap">
<link rel="stylesheet" href="{base}assets/lab.css?v={V}">{extra}
<script>window.LAB_CFG={json.dumps({'base': base, 'v': V, 'endpoint': CFG.get('endpoint', '')})};</script>
</head><body>'''

def top(base, back=False):
    b = f'<a class="back" href="{base}">← Todos los entrenos</a>' if back else ''
    return f'<header class="top"><div class="wrap"><a class="brand" href="{base}"><img src="{base}assets/logo.png" alt=""><span><b>FNF-SEP</b><br><span>LAB</span></span></a>{b}</div></header>'

FOOT = '<footer><div class="wrap">FNF-SEP LAB · Jorge Antonio García Sánchez · <b>La fatiga no se gestiona. Se diseña.</b></div></footer>'

# --- portada ---
last = WK[0]
items = ''.join(f'''<li class="item" data-tipo="{E(e['tipo'].lower())}" data-txt="{E(e['num'] + ' ' + e['titulo'] + ' ' + e['resumen'])}"><a href="entreno/{e['num']}/">
<span class="n">{e['num']}</span><span class="t">{E(e['titulo'])}</span><span class="ty">{E(e['tipo'])}</span><span class="m">{fecha(e['fecha'])} · {E(dur_corta(e))}</span></a></li>''' for e in WK)
index = head('FNF-SEP LAB · Entrenamientos del grupo', 'Entrenos FNF-SEP: estructura, vídeo y registro de cargas y sensaciones de cada sesión.', SITE, '') + top('') + f'''
<main>
<section class="hero"><div class="wrap">
  <span class="kicker">Último entreno · {fecha(last['fecha'])}</span>
  <div class="num">{last['num']}</div>
  <h1>{E(last['titulo'])}</h1>
  <p class="lead">{E(last['resumen'])}</p>
  <div class="chips"><span class="chip on">{E(dur_corta(last))}</span><span class="chip">{E(last['tipo'])}</span><span class="chip">{sum(len(b['instrucciones']) for b in last['bloques'])} pautas · {len(last['bloques'])} bloques</span></div>
  <div class="row"><a class="btn" href="entreno/{last['num']}/">Abrir el entreno</a><a class="btn ghost" href="entreno/{last['num']}/#valoracion">Dejar mi valoración</a></div>
</div></section>
<div class="wrap">
  <div class="tools"><input id="q" type="text" placeholder="Buscar por número, ejercicio o título" aria-label="Buscar entrenos">
    <div class="seg" role="group" aria-label="Tipo"><button type="button" data-t="todos" aria-pressed="true">Todos</button><button type="button" data-t="genuino" aria-pressed="false">Genuino</button><button type="button" data-t="short" aria-pressed="false">Short</button></div></div>
  <ul class="list" id="lista">{items}</ul>
  <p class="empty" id="vacio" hidden>No hay entrenos con ese filtro.</p>
</div>
</main>{FOOT}<script src="assets/lab.js?v={V}"></script></body></html>'''
(R / 'index.html').write_text(index, encoding='utf-8')

# --- fichas ---
LEVELS = ['Iniciación', 'Intermedio', 'Avanzado']
def picks(name, opts, req=False):
    return '<div class="pick">' + ''.join(f'<label><input type="radio" name="{name}" value="{E(o)}"{" required" if req and i == 0 else ""}><span>{E(o)}</span></label>' for i, o in enumerate(opts)) + '</div>'
def scale(name):
    return '<div class="pick scale">' + ''.join(f'<label><input type="radio" name="{name}" value="{i}"><span>{i}</span></label>' for i in range(1, 11)) + '</div>'
def _label(lab):
    km = re.search(r'\d\s*kg', lab); pre = lab[:km.start()] if km else lab
    for sep in ('+', ' y '):
        if sep in pre:
            tail = lab[pre.rfind(sep) + len(sep):]
            if not re.match(r'^\s*\d*\s*con\b', tail): lab = tail
            break
    lab = re.split(r'\s+(?:·|con|a|por)\s+|,\s*|\s+de\s+(?=[\d.,/]+\s*kg)|\s+[\d.,/]+\s*kg', lab.strip())[0]
    for _ in range(2): lab = re.sub(r'^(?:\d+(?:[.,/]\d+)*\s*(?:(?:m|cal|calorías|km|x|×)\b)?\s*(?:de\s+)?)', '', lab.strip()).strip(' .:+')
    lab = re.sub(r'^(?:un|una)\s+', '', lab, flags=re.I)
    lab = lab[:1].upper() + lab[1:60]
    ok = len(re.sub(r'[^A-Za-zÁÉÍÓÚáéíóúñÑ]', '', lab)) >= 3 and not re.search(r'\d', lab) and len(lab) <= 45 and not re.match(r'^(Aproximaci|Rondas|Cargas)', lab)
    return lab if ok else ''

def cargas(e):
    out, seen = [], set()
    for b in e['bloques']:
        for l in b['instrucciones']:
            if not re.search(r'\d\s*kg\b', l) or len(out) >= 8: continue
            lab = re.sub(r'^\d+\.\s+', '', l)
            if lab.startswith('Aproximaci'): continue
            mc = re.match(r'^([^:]{1,60}):\s*(\S.*)$', lab)
            if mc and re.match(r'^\d', mc.group(2)) and 'kg' in mc.group(2): cands = [mc.group(2), mc.group(1)]
            elif mc: cands = [mc.group(1)]
            else: cands = [lab]
            for c in cands:
                r = _label(c)
                if r:
                    if r.lower() not in seen: seen.add(r.lower()); out.append(r)
                    break
    return out

def pasos(n, b):
    vistos = set()
    return ''.join(f'<li>{ejercicios.enlaza(n, l, vistos)}</li>' for l in b['instrucciones'])

for e in WK:
    n = e['num']; url = f'{SITE}entreno/{n}/'; base = '../../'
    blocks = ''.join(f'''<article class="block"><header><h3>{E(b['titulo'])}</h3>{f'<span class="f">{E(b["formato"])}</span>' if b['formato'] else ''}</header>
<ol>{pasos(n, b)}</ol></article>''' for b in e['bloques'])
    order = ['Estímulo buscado', 'Orientación', 'Patrón dominante', 'Capacidades', 'Claves de ejecución', 'Ajustes que conservan el estímulo']
    keys = ''.join(f'<div class="key"><h3>{E(k)}</h3>' + (f'<p>{E(e["claves"][k][0])}</p>' if len(e['claves'][k]) == 1 else '<ul>' + ''.join(f'<li>{E(x)}</li>' for x in e['claves'][k]) + '</ul>') + '</div>' for k in order if k in e['claves'])
    reg = ''.join(('' if r["titulo"].strip().lower() == 'registro de referencia' else f'<h3>{E(r["titulo"])}</h3>') + ''.join(f'<p>{E(p)}</p>' for p in r['texto']) for r in e['registro'])
    prompt = ' '.join(e['impresiones']) or 'Cuenta qué cargas usaste, dónde te costó más y si tuviste que adaptar algo.'
    loads = ''.join(f'<div class="load"><label for="c{i}">{E(c)}</label><input id="c{i}" type="text" inputmode="decimal" data-label="{E(c)}" placeholder="kg"></div>' for i, c in enumerate(cargas(e)))
    desc = f"{e['resumen']} · {fecha(e['fecha'])} · {dur_corta(e)}"
    wkjson = json.dumps(e, ensure_ascii=False).replace('<', '\\u003c')
    reel = (e.get('reel') or '').strip()
    if reel:   # reel oficial alojado en Drive (carpeta FNF-SEP LAB › Reels, compartido con enlace)
        modal = f'''<div class="vid" id="video" data-reel="{E(reel)}" hidden role="dialog" aria-label="Vídeo del entreno"><button class="btn ghost x" id="vclose" type="button">Cerrar</button>
  <div class="reel"><iframe id="vframe" title="Reel del entreno {n}" allow="autoplay; fullscreen" allowfullscreen></iframe></div>
  <div class="ctl"><a class="btn" href="https://drive.google.com/uc?export=download&amp;id={E(reel)}" target="_blank" rel="noopener">Descargar MP4</a></div>
  <p class="st">Reel FNF-SEP · entreno {n}</p></div>'''
    else:
        modal = '''<div class="vid" id="video" hidden role="dialog" aria-label="Vídeo del entreno"><button class="btn ghost x" id="vclose" type="button">Cerrar</button>
  <canvas id="vcv" width="720" height="1280"></canvas>
  <div class="ctl"><button class="btn ghost" id="vplay" type="button">Pausa</button><input id="vscrub" type="range" min="0" max="60" step="0.01" value="0" aria-label="Posición"><button class="btn" id="vdl" type="button">Descargar MP4</button></div>
  <p class="st" id="vst"></p></div>'''
    page = head(f'Entreno {n} · {e["titulo"]} · FNF-SEP LAB', desc, url, base) + top(base, True) + f'''
<main>
<section class="hero"><div class="wrap">
  <span class="kicker">{E(e['code'])} · {fecha(e['fecha'])}</span>
  <div class="num">{n}</div>
  <h1>{E(e['titulo'])}</h1>
  <p class="lead">{E(e['resumen'])}</p>
  <div class="chips"><span class="chip on">{E(e['duracion'] or dur_corta(e))}</span><span class="chip">{E(e['tipo'])}</span></div>
  <div class="row"><button class="btn" id="ver-video" type="button">Ver vídeo del entreno</button><a class="btn ghost" href="#valoracion">Dejar mi valoración</a><button class="btn ghost" id="compartir" type="button">Compartir</button></div>
</div></section>
<div class="wrap">
  <section class="sec"><h2>Estructura</h2><p class="ejn">Toca un ejercicio subrayado para ver su ficha.</p><div class="blocks">{blocks}</div></section>
  {f'<section class="sec"><h2>Claves y adaptaciones</h2><div class="keys">{keys}</div></section>' if keys else ''}
  {f'<section class="sec"><details class="reg"><summary>Registro de referencia</summary>{reg}</details></section>' if reg else ''}
  <section class="sec" id="valoracion"><h2>Tu valoración</h2>
  <p class="lead" style="margin-bottom:18px">{E(prompt)}</p>
  <form class="f" id="form" novalidate>
    <div class="grid2">
      <label class="fld"><span>Nombre y apellidos *</span><input name="atleta" type="text" autocomplete="name" required maxlength="80"></label>
      <label class="fld"><span>Tu nivel</span><select name="nivel"><option value="">Prefiero no decirlo</option>{''.join(f'<option>{l}</option>' for l in LEVELS)}</select></label>
    </div>
    <fieldset><legend>¿Cómo lo completaste? *</legend>{picks('completado', ['Completo', 'Modificado', 'No terminado'])}</fieldset>
    <fieldset><legend>Esfuerzo global (RPE 1–10) *</legend>{scale('rpe')}</fieldset>
    <fieldset><legend>Calidad de tu técnica (1–10) *</legend>{scale('tecnica')}</fieldset>
    <fieldset><legend>¿Cómo lo sentiste?</legend>{picks('sensacion', ['Controlado', 'Dinámico', 'Exigente', 'Muy exigente'])}</fieldset>
    <fieldset><legend>¿Qué te limitó más?</legend>{picks('limitante', ['Ninguno', 'Piernas', 'Empuje', 'Tracción', 'Agarre', 'Cardio', 'Core'])}</fieldset>
    {f'<fieldset><legend>Cargas que usaste</legend><div class="loads">{loads}</div></fieldset>' if loads else ''}
    <label class="fld"><span>Otras cargas</span><input name="otras_cargas" type="text" placeholder="Ejercicio y carga, separados por punto y coma"></label>
    <details><summary class="fld" style="cursor:pointer;min-height:44px;display:flex;align-items:center"><span>Datos de tu reloj (opcional)</span></summary>
      <div class="grid4"><label class="fld"><span>Minutos</span><input name="duracion_min" type="number" inputmode="numeric" min="0" max="300"></label><label class="fld"><span>Rondas</span><input name="rondas" type="number" inputmode="numeric" min="0" max="200"></label><label class="fld"><span>kcal</span><input name="kcal" type="number" inputmode="numeric" min="0" max="3000"></label><label class="fld"><span>Metros</span><input name="metros" type="number" inputmode="numeric" min="0" max="50000"></label></div></details>
    <label class="fld"><span>Adaptaciones o cambios que hiciste</span><textarea name="variaciones" maxlength="1500" placeholder="Qué ejercicio cambiaste y por cuál"></textarea></label>
    <label class="fld"><span>Tus impresiones</span><textarea name="comentario" maxlength="3000" placeholder="Qué te costó, qué te gustó, qué cambiarías. Sin datos de salud ni lesiones."></textarea></label>
    <label class="consent"><input type="checkbox" name="acepta_servicio"><span>Acepto que FNF-SEP (Jorge Antonio García Sánchez) guarde esta valoración en una hoja privada para el seguimiento de mi entrenamiento. *</span></label>
    <label class="consent"><input type="checkbox" name="acepta_investigacion"><span>Acepto que se use sin mi nombre para analizar y mejorar el método FNF-SEP, también en publicaciones con datos agregados.</span></label>
    <p class="lead" style="font-size:13px">Solo el entrenador ve tus respuestas. Para consultarlas, corregirlas o borrarlas, pídeselo directamente. Este dispositivo recuerda tu nombre y nivel para la próxima vez. No escribas aquí datos de salud, dolores ni lesiones: si algo te molesta, coméntalo con el entrenador en persona.</p>
    <div class="hp" aria-hidden="true"><label>Web <input name="web" type="text" tabindex="-1" autocomplete="off"></label></div>
    <div class="row"><button class="btn" type="submit">Enviar mi valoración</button></div>
    <p class="msg" id="fmsg" hidden role="status"></p>
    {f'<p class="lead" style="font-size:14px">¿Prefieres el LAB anterior? <a href="{E(e["url_antigua"])}">Abrir este entreno allí</a>.</p>' if e.get('url_antigua') and not CFG.get('endpoint') else ''}
  </form></section>
</div>
</main>
{modal}
<script type="application/json" id="wk">{wkjson}</script>
{FOOT}<script src="{base}assets/lab.js?v={V}"></script><script src="{base}assets/ejercicios.js?v={V}"></script></body></html>'''
    d = R / 'entreno' / n; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(page, encoding='utf-8')
print('portada + %d fichas · v%s · formulario %s' % (len(WK), V, 'CONECTADO' if CFG.get('endpoint') else 'pendiente'))
print('validación: %d avisos (detalle: python3 lab/validate.py)' % len(AVISOS))
