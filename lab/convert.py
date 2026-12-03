"""Convierte la exportación de LAB (ChatGPT) en datos públicos de entrenos.
Las respuestas de atletas NO se escriben aquí: van a la hoja privada de Drive."""
import json, re, sys, unicodedata
SRC = sys.argv[1]; OUT = sys.argv[2]
MESES = {'ENE':1,'FEB':2,'MAR':3,'ABR':4,'MAY':5,'JUN':6,'JUL':7,'AGO':8,'SEP':9,'OCT':10,'NOV':11,'DIC':12}

def iso(d):
    d = d.strip()
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', d)
    if m: return m.group(0)
    m = re.match(r'(\d{1,2})\s+([A-Z]{3})\s+(\d{4})', d.upper())
    if m: return f"{m.group(3)}-{MESES[m.group(2)]:02d}-{int(m.group(1)):02d}"
    return d

def is_header(line):
    s = line.strip().rstrip(':')
    letters = [c for c in s if c.isalpha()]
    return len(letters) >= 4 and all(not c.islower() for c in letters) and len(s) < 90

def cap(s):
    s = s.strip()
    return s[:1].upper() + s[1:].lower() if s.isupper() else s

def split_header(h):
    h = h.strip().rstrip(':')
    parts = [p.strip() for p in re.split(r'\s+·\s+', h, maxsplit=1)]
    title = cap(parts[0]).replace('Bloque unico', 'Bloque único')
    fmt = parts[1] if len(parts) > 1 else ''
    if fmt and not re.match(r'^\d+\s*(RFT|RONDAS)$', fmt) and fmt.isupper(): fmt = cap(fmt)
    elif fmt: fmt = fmt.replace('RONDAS', 'rondas')
    fix = lambda x: x.replace('fnf-sep', 'FNF-SEP').replace('Skierg', 'SkiErg').replace('skierg', 'SkiErg')
    return fix(title), fix(fmt)

REG = re.compile(r'^(REGISTRO|CARGAS UTILIZADAS|VOLUMEN|LECTURA FNF)', re.I)
IMP = re.compile(r'^(TUS IMPRESIONES|IMPRESIONES)', re.I)

def restructure(lines):
    """Separa las líneas de «Sesión del día» en bloques, registro e impresiones."""
    blocks, registro, impresiones = [], [], []
    cur = None; mode = None
    for raw in lines:
        l = raw.strip()
        if not l: continue
        if is_header(l):
            if l.startswith('FNF-SEP ·'): mode = None; continue
            if REG.match(l): mode = 'reg'; registro.append({'titulo': (cap(l.split(' · ')[0]) if not l.upper().startswith('REGISTRO') else 'Registro de referencia').replace('fnf-sep', 'FNF-SEP'), 'texto': []}); continue
            if IMP.match(l): mode = 'imp'; continue
            t, f = split_header(l); cur = {'titulo': t, 'formato': f, 'instrucciones': []}; blocks.append(cur); mode = 'blk'; continue
        l = re.sub(r'^[•·\-]\s*', '', l)
        if mode == 'blk':
            if re.match(r'^\d+\s*(RFT|rondas?)\s*:?$', l, re.I) and not cur['formato']: cur['formato'] = l.rstrip(':'); continue
            cur['instrucciones'].append(l)
        elif mode == 'reg': registro[-1]['texto'].append(l)
        elif mode == 'imp': impresiones.append(l)
    return blocks, registro, impresiones

def clean_claves(cl, resumen):
    out = {}
    for c in cl:
        t = c['titulo']; tx = [x for x in c.get('texto', []) if x and x.strip()]
        if not tx: continue
        if t == 'Orientación' and tx[0].strip() == (resumen or '').strip(): continue
        if t == 'Estímulo buscado' and tx[0].strip() == (resumen or '').strip(): continue
        if t == 'Patrón dominante' and tx[0].strip() == 'Según la sesión': continue
        out[t] = tx
    return out

data = json.load(open(SRC, encoding='utf-8'))
items = []
for e in data['entrenos_publicados']:
    num = e['code'].split('-')[-1]
    bloques = e['bloques']; registro = []; impresiones = []
    if len(bloques) == 1 and bloques[0]['titulo'] == 'Entrenamiento':
        bloques, registro, impresiones = restructure(bloques[0]['instrucciones'])
    claves = clean_claves(e.get('claves_y_adaptaciones', []), e.get('resumen'))
    items.append({
        'num': num, 'code': e['code'], 'slug': e['slug'], 'titulo': e['title'], 'tipo': e['type'],
        'fecha': iso(e['source_date']), 'duracion': e.get('duracion_en_ficha') or '', 'duracion_min': e.get('duracion_minutos'),
        'resumen': e.get('resumen', ''), 'bloques': bloques, 'claves': claves, 'registro': registro, 'impresiones': impresiones,
        'url_antigua': e.get('url', ''), 'version': e.get('current_version', 1)})
items.sort(key=lambda x: x['num'])
json.dump({'generado': data.get('exportado_el'), 'entrenos': items}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(items), 'entrenos')
for it in items[-8:]:
    print(it['num'], it['titulo'][:40], '| bloques:', [(b['titulo'], b['formato'], len(b['instrucciones'])) for b in it['bloques']], '| reg:', [r['titulo'] for r in it['registro']], '| imp:', len(it['impresiones']))
