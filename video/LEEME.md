# Estándar de vídeo FNF-SEP · v1 (03/12/2026)

Formato aprobado con el entreno 028 (archivo final: FNF-SEP-028-v4.mp4).

## Imagen
- 1080×1920, 30 fps, H.264. Identidad: fondo casi negro, ámbar #f0a23b, burdeos #7d1d2c, Oswald + JetBrains Mono.
- Intro (12 tiempos): 5 planos a pantalla completa (3-3-2-2-2 tiempos), «ENTRENO Nº» entra de golpe en el tiempo 6 con fecha, duración y etiqueta. Sin nombres de ejercicio.
- Bloques: cabecera con nombre, formato, rondas y lista completa de ejercicios (6 tiempos; 8 si hay 4 o más ejercicios).
- Ejercicios: clip en ventana superior (recorte 1080×796 elegido por ejercicio) y panel inferior: cifra con cuenta, nombre tecleado con cursor, chips de carga y rondas, clave técnica tecleada. 6 tiempos cada uno.
- Claves (8 tiempos), cierre con CTA «FNF-SEP LAB» (8 tiempos) y tarjeta final con logo + «FNF-SEP» dorado metalizado con contorno pizarra (3,6 s).
- Color: gradación común a todos los clips (ver build de clips en el chat: eq + huesaturation + colorbalance + curves).

## Sonido
- Pista del usuario, cortes en el golpe (tempo detectado ~126 BPM; tramo desde 0:37,84).
- Cambio de bloque: barrido + golpe grave (la música baja 8 dB un instante).
- Intro: solo golpe al entrar el título. Ejercicios: tecleado suave sincronizado con el texto. Sin «ping».
- Final: la música frena como una cinta, rugido (archivo «Som da Pantera Negra», tramo 9,45–12,05 s) + logo.
- Volumen final ~-15,5 LUFS, picos < -0,8 dBFS.

## Piezas
- motor/: motor de vídeo (engine.js), lector de entrenos (parser.js), generador web (page.html + ui.js), arnés de render (render.html) y trabajo del 028 (render_job3.py). `python3 build.py` monta el HTML.
- audio/: mezcla (mix3.py) y efectos sintéticos originales (sfx.py).
- activos/: logo. El rugido y la pista musical NO se suben al repositorio (licencia sin confirmar): se guardan aparte y se pasan al montar cada vídeo.
Licencias: la pista y el rugido son del usuario; comprobar licencia antes de publicar.

## Cómo se monta (para cualquier sesión de Claude)
1. `cd video/motor && npm install && python3 build.py` → genera `dist/index.html` (generador web). `python3 build.py render.html render.html` → arnés de render.
2. Clips: transcodificar a H.264 1080 de ancho, 30 fps, con la gradación común (ffmpeg: eq=contrast=1.07:saturation=0.86:gamma=0.97, huesaturation=saturation=-0.25:colors=g, colorbalance, curves).
3. `render_job3.py` es el trabajo del 028: define recortes por ejercicio, tramos de cada clip y duraciones en tiempos de música (P = 0,4761 s). Las rutas son las de la sesión original: ajustarlas.
4. `video/audio/mix3.py`: mezcla música + efectos + rugido sobre la línea de tiempo que escribe el render. Máster: volume +7,8 dB, alimiter 0,66, AAC 256k.
