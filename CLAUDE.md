# Instrucciones para Claude en este repositorio

- Propietario: Jorge (FNF-SEP). Responde y documenta siempre en **español de España**. Trabaja por fases: cierra una antes de abrir la siguiente. Crítica directa, sin rodeos.
- Identidad de marca: fondo casi negro, ámbar #f0a23b, burdeos #7d1d2c, tipografías Oswald + JetBrains Mono. Logo en `video/activos/fnf-sep-logo.png`. Frase: «La fatiga no se gestiona. Se diseña.»
- Vídeos de entreno: seguir **exactamente** el estándar de `video/LEEME.md` (aprobado con el entreno 028, versión v4). No cambiar sonido, tiempos ni formato sin que Jorge lo pida. Música fija: «El camino de los guerreros» (remix del tema de Tyson) hasta que Jorge elija otra; si cambia, adaptar los tiempos al tempo de la nueva pista según `video/LEEME.md`. Solo tomas reales: nunca clips generados con IA en los reels.
- No subir al repositorio clips de atletas, música ni el rugido (licencias y privacidad): se usan en la sesión y se entregan como archivo.
- El repositorio es público: nunca guardar aquí datos personales de atletas ni respuestas del formulario.

## LAB: cómo publicar un entreno nuevo
1. Valorar la rutina con Jorge (coherencia con FNF-SEP) y esperar su visto bueno explícito.
2. Añadir el entreno a `data/entrenos.json` con el mismo esquema (num, code FNF-SEP-AAAA-NNN, slug, titulo, tipo, fecha ISO, duracion, resumen, bloques[{titulo, formato, instrucciones[]}], claves{}, registro[], impresiones[]).
3. `python3 lab/build.py` (ejecuta también `lab/validate.py`) y revisar la ficha en local. Los avisos de validación del entreno nuevo se resuelven con Jorge antes de integrar.
4. Rama nueva, commit y propuesta de cambios; integrar solo con permiso de Jorge.
5. Entregar el mensaje de WhatsApp con el enlace `https://jags74.github.io/fnf-sep-lab/entreno/NNN/`.
- Datos de atletas en publicaciones: solo agregados y solo de quienes marcaron el segundo consentimiento («acepta_investigacion» = Sí).
- Las respuestas de atletas están en la hoja privada «FNF-SEP LAB · Respuestas de atletas» (Drive, carpeta FNF-SEP LAB). Leerlas para analizar, nunca copiarlas al repositorio.

## LAB: reel oficial en la ficha
- El reel (estándar `video/LEEME.md`) no va al repositorio: se sube a Drive, carpeta «FNF-SEP LAB › Reels», compartido como «cualquiera con el enlace · lector» (aprobado por Jorge).
- El conector de Drive admite archivos de hasta ~7 MB: se sube una versión web a 720×1280, H.264 dos pasadas (~880 kb/s, preset slow) y AAC 96 kb/s, con `+faststart`. El original en alta calidad se entrega a Jorge como archivo para redes.
- En `data/entrenos.json`, añadir `"reel": "<id del archivo en Drive>"` al entreno y ejecutar `python3 lab/build.py`. Con `reel`, «Ver vídeo del entreno» reproduce el reel de Drive; sin él, el vídeo automático.
