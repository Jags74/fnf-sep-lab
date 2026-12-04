"""Comprueba la coherencia de data/entrenos.json. Se ejecuta en cada `python3 lab/build.py`.

No bloquea la publicación: imprime avisos para revisarlos con Jorge antes de integrar.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAVES = ['Estímulo buscado', 'Orientación', 'Patrón dominante', 'Capacidades', 'Claves de ejecución', 'Ajustes que conservan el estímulo']
NO_EJ = re.compile(r'^(total|cargas? de referencia)\b', re.I)


def avisos(entrenos):
    out = []
    nums = [e.get('num') for e in entrenos]
    for n in {x for x in nums if nums.count(x) > 1}:
        out.append(f'{n}: número repetido')
    prev = None
    for e in entrenos:
        n = e.get('num', '???')
        a = lambda t: out.append(f'{n}: {t}')
        for k in ['num', 'code', 'slug', 'titulo', 'tipo', 'fecha', 'duracion', 'resumen', 'bloques']:
            if not e.get(k):
                a(f'falta «{k}»')
        if not re.fullmatch(r'\d{3}', n):
            a('número con formato distinto de NNN')
        try:
            f = date.fromisoformat(e.get('fecha', ''))
        except ValueError:
            a('fecha no ISO'); f = None
        if f and e.get('code') != f'FNF-SEP-{f.year}-{n}':
            a(f'código {e.get("code")} no cuadra con año y número')
        if f and e.get('slug') != f'{f.year}-{n}':
            a(f'slug {e.get("slug")} distinto de {f.year}-{n}')
        if prev and f and prev[1] and f < prev[1]:
            a(f'fecha anterior a la del {prev[0]}')
        prev = (n, f)
        if not re.match(r'^(≈?\d+(–\d+)? min|Abierta|Tiempo individual)$', e.get('duracion', '')):
            a(f'duración con formato libre: «{e.get("duracion")}»')
        c = e.get('claves') or {}
        if not c:
            a('sin claves ni adaptaciones')
        for k, v in c.items():
            if k not in CLAVES:
                a(f'clave desconocida «{k}»')
            if not v or any(not str(x).strip() or 'Según la sesión' in str(x) for x in v):
                a(f'clave «{k}» vacía o genérica')
        if c.get('Orientación') and c.get('Orientación') == c.get('Estímulo buscado'):
            a('Orientación repite el estímulo')
        if c and not c.get('Ajustes que conservan el estímulo'):
            a('sin adaptaciones')
        for b in e.get('bloques', []):
            ins = b.get('instrucciones') or []
            if not ins:
                a(f'bloque «{b.get("titulo")}» sin instrucciones')
            ejer = [x for x in ins if not NO_EJ.match(x.strip())]
            if len(ejer) > 6:
                a(f'bloque «{b.get("titulo")}» con {len(ejer)} líneas: el vídeo automático solo muestra 6')
        umbrales = set(re.findall(r'(?:técnica|calidad)[^"]{0,80}?(\d+)\s*/\s*10', json.dumps(e, ensure_ascii=False)))
        if umbrales and umbrales != {'7'}:
            a(f'umbral de técnica {"/".join(sorted(umbrales))}/10, distinto del 7/10 de los últimos entrenos (decidir con Jorge)')
        if e.get('reel') and not re.fullmatch(r'[\w-]{20,}', e['reel']):
            a('id de reel con formato raro')
    return out


if __name__ == '__main__':
    data = json.loads((ROOT / 'data/entrenos.json').read_text(encoding='utf-8'))['entrenos']
    av = avisos(data)
    print(f'validación: {len(data)} entrenos · {len(av)} avisos')
    for x in av:
        print('  ·', x)
    sys.exit(0)
