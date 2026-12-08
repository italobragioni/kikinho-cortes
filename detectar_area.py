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
# laterais: colunas lisas (fundo de cor única do template, ex.: perfil do Batman) ficam de fora
blk = f[:, y0:y1 + 1, :]
col_std = blk.transpose(2, 0, 1).reshape(w, -1).std(axis=1)
x0 = 0
while x0 < w // 4 and col_std[x0] < 4: x0 += 1
x1 = w - 1
while x1 > w * 3 // 4 and col_std[x1] < 4: x1 -= 1
if x0 > 0: x0 += 2                                # margem p/ não pegar a borda da caixa
if x1 < w - 1: x1 -= 2
cw, ch = (x1 - x0 + 1) // 2 * 2, (y1 - y0 + 1) // 2 * 2
if cw * ch > 0.92 * w * h:                        # já é praticamente o vídeo inteiro
    sys.exit(0)
x0 = x0 // 2 * 2
print(f"crop={cw}:{ch}:{x0}:{y0}")
