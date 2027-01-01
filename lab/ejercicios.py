"""Enlaza los ejercicios de cada instrucción con su ficha (data/ejercicios.json)."""
import html, json, re
from pathlib import Path
DATOS = json.loads((Path(__file__).resolve().parent.parent / 'data/ejercicios.json').read_text(encoding='utf-8'))
FICHAS = DATOS['ejercicios']
for _f in FICHAS: _f['_rx'] = re.compile(_f['rx'], re.I)
E = lambda s: html.escape(str(s or ''), quote=True)
INTERNOS = ('rx', '_rx', 'solo', 'no')
publicas = lambda: {'fuente': DATOS['fuente'], 'ejercicios': [{k: v for k, v in f.items() if k not in INTERNOS} for f in FICHAS]}

FRASES = re.compile(r"assault bike|farmer carry|goblet squats?|flutter kicks|diamond push-ups(?: \(flexiones diamante\))?|flexiones diamante|burpees? (?:over the bar|sobre la barra|broad jump|pull-ups)|burpees? (?:con|\+) salto a pull-up|curls? (?:de bíceps )?martillo|curls? de bíceps femoral tumbado|curls? de isquiotibiales tumbado|(?:press|empujes) inclinados? de pectoral|jalón frontal en polea|jalones en polea frontal|(?:swings|balanceos) americanos|handstand push-ups|bar muscle-ups?|sentadillas búlgaras|aperturas de piernas \(abducción\)|cierres de piernas \(aducción\)|trabajo (?:cervical|de cuello)|walking lunge-thruster|empuje de trineo(?: corriendo)?|carrera con trineo|trineo corriendo|curls? de bíceps en polea|extensiones de tríceps en polea|tríceps francés de pie en polea|plancha con piernas extendidas|oblicuos rodilla-codo", re.I)

def ajusta(t, a, b):
    """Lleva el tramo a la expresión completa, sin cifras delante ni palabras a medias."""
    for m in FRASES.finditer(t):
        if m.start() <= a and b <= m.end(): return m.start(), m.end()
    while b < len(t) and (t[b].isalpha() or (t[b] == '-' and b + 1 < len(t) and t[b + 1].isalpha())): b += 1
    while a < b and (t[a].isdigit() or t[a] == ' '): a += 1
    return a, b

def tramos(num, texto):
    """Coincidencias sin solapes; gana la más larga."""
    t = texto.rstrip('.'); c = []
    for f in FICHAS:
        if (f['solo'] and num not in f['solo']) or num in f['no']: continue
        c += [(*ajusta(t, m.start(), m.end()), f['id'], m.start() - m.end()) for m in f['_rx'].finditer(t)]
    out = []
    for a, b, i, _ in sorted(c, key=lambda x: (x[0] - x[1], x[3], x[0])):
        if all(b <= x or a >= y for x, y, _ in out): out.append((a, b, i))
    return sorted(out)

def enlaza(num, texto, vistos):
    """HTML de la instrucción; enlaza la primera vez que sale cada ejercicio en el bloque."""
    out, p = '', 0
    for a, b, i in tramos(num, texto):
        if i in vistos: continue
        vistos.add(i); out += E(texto[p:a]) + f'<a class="ej" role="button" href="#ficha-{i}" data-ej="{i}">{E(texto[a:b])}</a>'; p = b
    return out + E(texto[p:])
