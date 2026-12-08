"""Detecta a área real do vídeo (a parte que se mexe) dentro de um template antigo.
Uso: python3 detectar_area.py video.mp4  -> imprime crop=w:h:x:y (ou nada se o vídeo já for limpo)"""
import json, subprocess, sys
import numpy as np

src = sys.argv[1]
info = json.loads(subprocess.run(
    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
     "-of", "json", src], capture_output=True, text=True).stdout)["streams"][0]
w, h = info["width"], info["height"]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "fps=2", "-f", "rawvideo",
                      "-pix_fmt", "gray", "-"], capture_output=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
std = f.std(axis=0)
rows = np.where(std.mean(axis=1) > 8)[0]
cols = np.where(std.mean(axis=0) > 8)[0]
if len(rows) == 0 or len(cols) == 0:
    sys.exit(0)
y0, y1 = rows.min() + 2, rows.max() - 2          # margem p/ não pegar borda do template
x0, x1 = 0, w - 1                                 # template antigo só ocupa em cima e embaixo
cw, ch = (x1 - x0 + 1) // 2 * 2, (y1 - y0 + 1) // 2 * 2
if cw * ch > 0.92 * w * h:                        # já é praticamente o vídeo inteiro
    sys.exit(0)
print(f"crop={cw}:{ch}:{x0}:{y0}")
