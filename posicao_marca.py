"""Converte a posição da marca (no vídeo recortado) em filtros do ffmpeg.
Uso: python3 -I posicao_marca.py CW CH MX MY MW MH FW FH FX  -> linhas KEY='valor' para eval no shell"""
import sys
cw, ch, mx, my, mw, mh, fw, fh, fx = map(float, sys.argv[1:10])
px, py = 6, 4
x0, y0 = max(1, mx - px), max(1, my - py)
x1, y1 = min(cw - 2, mx + mw + px), min(ch - 2, my + mh + py)
s = max(fw * 1.03 / cw, fh * 1.03 / ch)            # mesma escala do "preencher"
ox, oy = (cw * s - fw) / 2, (ch * s - fh) / 2
cx = (cw - (mx + mw / 2)) * s - ox                   # espelhado (hflip)
cy = (my + mh / 2) * s - oy
print(f"DELOGO='delogo=x={x0:.0f}:y={y0:.0f}:w={x1 - x0:.0f}:h={y1 - y0:.0f},'")
print(f"TXT='x=max(20\\,min(w-text_w-20\\,{cx:.0f}-text_w/2)):y={fx + cy:.0f}-text_h/2'")
print(f"FS={max(26, min(44, round(mh * s * 1.15)))}")
