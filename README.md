# FNF-SEP LAB

App de entrenamientos del grupo FNF-SEP: cada entreno publicado, su vídeo y el registro de cargas, esfuerzo y sensaciones de los atletas.

## Estado (03/12/2026)
- ✅ **Estándar de vídeo v1** cerrado con el entreno 028 → [`video/`](video/LEEME.md)
- ✅ **Generador web** (texto del entreno → vídeo MP4 vertical) → [`generador/`](generador/)
- ✅ **LAB v1**: portada con los 28 entrenos migrados, ficha de cada entreno con «Ver vídeo», compartir y formulario de valoración → [jags74.github.io/fnf-sep-lab](https://jags74.github.io/fnf-sep-lab/)
- ⏳ Conectar el formulario a la hoja privada de respuestas (Apps Script en `backend/Code.gs`)

## Estructura
- `data/entrenos.json` — los entrenos publicados (fuente de la web). Sin datos de atletas.
- `lab/` — `convert.py` (importa la exportación antigua), `build.py` (genera la web), `config.json` (URL del receptor de respuestas), `static/` (estilo y lógica).
- `index.html`, `entreno/NNN/`, `assets/` — web generada por `python3 lab/build.py`. No editar a mano.
- `backend/Code.gs` — receptor de valoraciones para Google Apps Script (las respuestas viven en una hoja privada de Drive, nunca en este repositorio).
- `video/` — motor de vídeo, mezcla de audio, activos y reglas del estándar.
- `generador/` — generador web de vídeo.

Marca, método y contenidos: © Jorge Antonio García Sánchez · FNF-SEP. «La fatiga no se gestiona. Se diseña.»

## Fichas de ejercicios
- `data/ejercicios.json`: fichas (músculos, claves, error típico, adaptaciones) y la expresión `rx` que reconoce cada ejercicio en las instrucciones.
- `lab/build.py` enlaza cada ejercicio la primera vez que aparece en un bloque. Si un entreno nuevo trae un movimiento sin ficha, hay que añadirlo a ese archivo.
- Músculos y material: [MoveKit](https://movekit.com), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), traducidos y adaptados. Conserva la atribución.
