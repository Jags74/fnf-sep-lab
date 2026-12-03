# Instrucciones para Claude en este repositorio

- Propietario: Jorge (FNF-SEP). Responde y documenta siempre en **español de España**. Trabaja por fases: cierra una antes de abrir la siguiente. Crítica directa, sin rodeos.
- Identidad de marca: fondo casi negro, ámbar #f0a23b, burdeos #7d1d2c, tipografías Oswald + JetBrains Mono. Logo en `video/activos/fnf-sep-logo.png`. Frase: «La fatiga no se gestiona. Se diseña.»
- Vídeos de entreno: seguir **exactamente** el estándar de `video/LEEME.md` (aprobado con el entreno 028, versión v4). No cambiar sonido, tiempos ni formato sin que Jorge lo pida.
- No subir al repositorio clips de atletas, música ni el rugido (licencias y privacidad): se usan en la sesión y se entregan como archivo.
- El repositorio es público: nunca guardar aquí datos personales de atletas ni respuestas del formulario.

## LAB: cómo publicar un entreno nuevo
1. Valorar la rutina con Jorge (coherencia con FNF-SEP) y esperar su visto bueno explícito.
2. Añadir el entreno a `data/entrenos.json` con el mismo esquema (num, code FNF-SEP-AAAA-NNN, slug, titulo, tipo, fecha ISO, duracion, resumen, bloques[{titulo, formato, instrucciones[]}], claves{}, registro[], impresiones[]).
3. `python3 lab/build.py` y revisar la ficha en local.
4. Rama nueva, commit y propuesta de cambios; integrar solo con permiso de Jorge.
5. Entregar el mensaje de WhatsApp con el enlace `https://jags74.github.io/fnf-sep-lab/entreno/NNN/`.
- Las respuestas de atletas están en la hoja privada «FNF-SEP LAB · Respuestas de atletas» (Drive, carpeta FNF-SEP LAB). Leerlas para analizar, nunca copiarlas al repositorio.
