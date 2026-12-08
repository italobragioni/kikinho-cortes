#!/usr/bin/env bash
# Uso: ./editar.sh entrada.mp4 saida.mp4 [template.png]
# Corta 0.1s no início e no fim, acelera 1.1x, espelha, aplica efeito leve
# e encaixa o vídeo na moldura do template (área 1080x1178 em y=540).
set -euo pipefail
IN="$1"; OUT="$2"; TPL="${3:-$(dirname "$0")/template.png}"; CAPA="${CAPA:-$(dirname "$0")/capa.png}"
FINAL="$OUT"; OUT="${OUT%.mp4}_semcapa.mp4"
FX=540; FW=1080; FH=1178
FONTE="$(dirname "$0")/fonte.ttf"; ARROBA="${ARROBA:-@kikinhosurtado}"   # moldura do template KIKINHO SURTADO
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
END=$(python3 -c "print(max(0.2, $DUR - 0.1))")
CROP=$(python3 "$(dirname "$0")/detectar_area.py" "$IN"); [ -n "$CROP" ] && CROP="${CROP},"; echo "area: ${CROP:-video inteiro}"
# Marcas d'água dos perfis do Italo (pasta marcas/): borra todas e põe o @ da Kikinho no lugar da principal
read CX CY CW CH < <(python3 -c "
import sys;c='${CROP%,}'
if c: w,h,x,y=c.split('=')[1].split(':');print(x,y,w,h)
else: import subprocess;o=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0','$IN'],capture_output=True,text=True).stdout.strip().split(',');print(0,0,o[0],o[1])")
MARCAS=$(python3 -I "$(dirname "$0")/achar_marca.py" "$IN" $CX $CY $CW $CH || true)
DELOGO=""; TXT="x=(w-text_w)/2:y=${FX}+${FH}-text_h-36"; FS=40
if [ "${MARCAS%% *}" = "MOVEL" ]; then echo "PULAR: marca ${MARCAS#MOVEL } se mexe no video"; exit 3; fi
# Tira todas as marcas achadas (todas de perfis do Italo); o @kikinhosurtado vai no lugar da primeira
PRIMEIRA=1; TODOS_DELOGO=""
while read -r MN MX MY MW MH MS; do
  [ -z "$MN" ] && continue
  echo "marca $MN em $MX,$MY (score $MS) -> removendo"
  eval "$(python3 -I "$(dirname "$0")/posicao_marca.py" $CW $CH $MX $MY $MW $MH $FW $FH $FX)"
  TODOS_DELOGO="${TODOS_DELOGO}${DELOGO}"
  if [ $PRIMEIRA = 1 ]; then PRIMEIRA=0; TXT1="$TXT"; FS1="$FS"; fi
done <<< "$MARCAS"
DELOGO="$TODOS_DELOGO"; [ $PRIMEIRA = 0 ] && { TXT="$TXT1"; FS="$FS1"; }
HAS_AUDIO=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$IN" | head -1)

VF="[0:v]trim=start=0.1:end=${END},setpts=(PTS-STARTPTS)/1.1,${CROP}${DELOGO}hflip,\
eq=contrast=1.06:saturation=1.15:brightness=0.01,\
scale=w=${FW}*1.03:h=${FH}*1.03:force_original_aspect_ratio=increase,\
crop=${FW}:${FH},setsar=1,fps=30[v];\
[1:v]scale=1080:1920,setsar=1[bg];[bg][v]overlay=0:${FX}:shortest=1,\
drawtext=fontfile=${FONTE}:text=${ARROBA}:fontsize=${FS}:fontcolor=white@0.85:\
shadowcolor=black@0.45:shadowx=2:shadowy=2:${TXT},format=yuv420p[out]"

if [ -n "$HAS_AUDIO" ]; then
  ffmpeg -y -v error -i "$IN" -loop 1 -i "$TPL" -filter_complex \
    "${VF};[0:a]atrim=start=0.1:end=${END},asetpts=PTS-STARTPTS,atempo=1.1[a]" \
    -map "[out]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 160k \
    -movflags +faststart "$OUT"
else
  ffmpeg -y -v error -i "$IN" -loop 1 -i "$TPL" -f lavfi -i anullsrc=r=48000:cl=stereo -filter_complex "$VF" \
    -map "[out]" -map 2:a -shortest -c:a aac -c:v libx264 -preset veryfast -crf 20 -movflags +faststart "$OUT"
fi
# Capa: 1 único frame (1/30 s) no início, o Instagram usa o 1º frame como capa padrão
if [ -f "$CAPA" ]; then
  ffmpeg -y -v error -i "$OUT" -loop 1 -framerate 30 -t 0.0334 -i "$CAPA" -f lavfi -t 0.0334 -i anullsrc=r=48000:cl=stereo -filter_complex \
    "[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,trim=end_frame=1,format=yuv420p[c];\
     [0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[c][2:a][0:v][a0]concat=n=2:v=1:a=1[v][a]" \
    -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 160k -movflags +faststart "$FINAL"
  rm -f "$OUT"
else
  mv "$OUT" "$FINAL"
fi
echo "ok: $FINAL"
