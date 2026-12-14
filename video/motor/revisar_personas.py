"""Revisión de personas en los clips reencuadrados: lista toda detección que no sea el atleta principal.
Uso: python3 revisar_personas.py [clip1,clip2]  (lee tc/*.mp4). Cada aviso se revisa a ojo: suelen ser brazos o máquinas."""
import sys, glob, os, numpy as np, subprocess, json
from ultralytics import YOLO
m = YOLO('/tmp/yolov8s.pt'); res = {}
for f in sorted(glob.glob('tc/*.mp4')) if len(sys.argv) < 2 else ['tc/' + a + '.mp4' for a in sys.argv[1].split(',')]:
    nm = os.path.basename(f)[:-4]
    w, h = map(int, subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f]).decode().split(','))
    raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','fps=15','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3); flags = []
    for i, fr in enumerate(F):
        r = m(fr, classes=[0], conf=0.25, imgsz=1088, verbose=False)[0]
        bs = [[float(v) for v in b] + [float(c)] for b, c in zip(r.boxes.xyxy, r.boxes.conf)]
        if len(bs) < 2: continue
        bs.sort(key=lambda b: -(b[2]-b[0])*(b[3]-b[1])); A = bs[0]
        for b in bs[1:]:
            ix = max(0, min(A[2], b[2]) - max(A[0], b[0])); iy = max(0, min(A[3], b[3]) - max(A[1], b[1]))
            inside = ix*iy / ((b[2]-b[0])*(b[3]-b[1]))
            if inside < 0.6: flags.append((round(i/15, 2), [int(v) for v in b[:4]], round(b[4], 2)))
    res[nm] = flags
    print(nm, len(F), 'fotogramas,', len(flags), 'detecciones ajenas', flags[:6])
json.dump(res, open('verify_' + (sys.argv[1] if len(sys.argv) > 1 else 'all') + '.json', 'w'))
