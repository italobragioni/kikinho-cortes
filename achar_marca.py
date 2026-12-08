"""Procura a marca d'água @florzinhasurtada365 (página do Italo) no vídeo.
Uso: python3 -I achar_marca.py video.mp4 X Y W H   (X Y W H = área do vídeo real, saída de detectar_area)
Imprime 'x y w h score' na escala do vídeo real recortado, ou nada se não achar."""
import subprocess, sys, os
import numpy as np, cv2

src = sys.argv[1]; X, Y, W, H = map(int, sys.argv[2:6])
tpl = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), "marca_florzinha.png"), cv2.IMREAD_GRAYSCALE)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                           capture_output=True, text=True).stdout)
best = []
for t in np.linspace(0.5, max(0.6, dur - 0.5), 6):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1",
                          "-vf", f"crop={W}:{H}:{X}:{Y}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    if len(raw) != W * H: continue
    fr = np.frombuffer(raw, np.uint8).reshape(H, W)
    for s in (0.8, 0.9, 1.0, 1.1, 1.25):                      # tamanhos diferentes da marca
        tp = cv2.resize(tpl, None, fx=s, fy=s)
        if tp.shape[0] >= H or tp.shape[1] >= W: continue
        r = cv2.matchTemplate(cv2.Canny(fr, 60, 160), cv2.Canny(tp, 60, 160), cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        best.append((mx, loc[0], loc[1], tp.shape[1], tp.shape[0]))
if not best: sys.exit(0)
best.sort(reverse=True)
top = [b for b in best if b[0] > 0.30]
if len(top) < 2: sys.exit(0)                                 # precisa aparecer em pelo menos 2 frames
mx, x, y, w, h = top[0]
print(x, y, w, h, round(mx, 2))
