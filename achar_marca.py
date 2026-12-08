"""Procura as marcas d'água conhecidas (pasta marcas/) no vídeo.
Todas as marcas da pasta são de perfis do Italo; a rotina tira todas e põe o @kikinhosurtado.
Nome do arquivo: <prioridade>_<nome>.png (1 = marca do perfil de origem, 2 = marcas de repost).
Uso: python3 -I achar_marca.py video.mp4 X Y W H   (X Y W H = área do vídeo real, saída de detectar_area)
Imprime uma linha por marca achada: 'nome x y w h score' (escala do vídeo recortado),
ordenadas pela prioridade; ou 'MOVEL nome' se alguma marca se mexe (delogo fixo não resolve)."""
import glob, os, subprocess, sys
import numpy as np, cv2

src = sys.argv[1]; X, Y, W, H = map(int, sys.argv[2:6])
pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "marcas")
LIMIAR = 0.22
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                           capture_output=True, text=True).stdout)
frames = []
for t in np.linspace(0.5, max(0.6, dur - 0.5), 10):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1",
                          "-vf", f"crop={W}:{H}:{X}:{Y}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    if len(raw) == W * H:
        frames.append(cv2.Canny(np.frombuffer(raw, np.uint8).reshape(H, W), 60, 160))

achadas = []
for arq in sorted(glob.glob(os.path.join(pasta, "*.png"))):
    nome = os.path.basename(arq)[:-4]
    tpl = cv2.imread(arq, cv2.IMREAD_GRAYSCALE)
    if tpl.shape[0] >= H or tpl.shape[1] >= W: continue
    te = cv2.Canny(tpl, 60, 160)
    hits = []
    for fr in frames:
        r = cv2.matchTemplate(fr, te, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        if mx > LIMIAR: hits.append((mx, loc[0], loc[1]))
    if len(hits) < 2: continue                                   # precisa aparecer em pelo menos 2 frames
    # agrupa os acertos no mesmo lugar (até 25 px): marca parada
    grupos = []
    for h in sorted(hits, reverse=True):
        for g in grupos:
            if abs(g[0][1] - h[1]) <= 25 and abs(g[0][2] - h[2]) <= 25: g.append(h); break
        else: grupos.append([h])
    g = max(grupos, key=len)
    if len(g) >= 2 and len(g) >= 0.5 * len(hits) and g[0][0] > 0.35:
        mx, x, y = g[0]
        achadas.append((nome, x, y, tpl.shape[1], tpl.shape[0], round(mx, 2)))
    elif sum(1 for h in hits if h[0] > 0.55) >= 2:              # acertos fortes em lugares diferentes
        print("MOVEL", nome); sys.exit(0)
    if os.environ.get("DEBUG_MARCA"): print("#", nome, [(round(h[0], 2), h[1], h[2]) for h in hits], file=sys.stderr)

# duas marcas no mesmo lugar = a mais fraca é engano (ex.: @risadinhatv_ "achado" em cima do @florzinhasurtada365)
def sobrepoe(a, b):
    return a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]
ficam = []
for a in sorted(achadas, key=lambda a: -a[5]):
    if not any(sobrepoe(a, b) for b in ficam): ficam.append(a)
for a in sorted(ficam):                                          # ordem da prioridade (nome do arquivo)
    print(*a)
