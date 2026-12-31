#!/bin/bash
# bash /tmp/finale.sh <spec senza .py> <cartella corta>: volume, 40 fotogrammi, riconoscitore sul video finito
cd /home/claude/v5; F=/home/claude/serie/render/$1.mp4; ls -la $F; ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of default=nw=1 $F | tr '\n' ' '; echo
ffmpeg -nostats -hide_banner -i $F -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
rm -rf /tmp/$2; mkdir -p /tmp/$2; python3 - "$F" "$2" <<'P'
import sys,subprocess
f,d2=sys.argv[1],sys.argv[2]; d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
for i in range(40):
    t=0.05+i*(d-0.15)/39; subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf','scale=360:-1',f'/tmp/{d2}/t_{t:05.2f}.png'])
P
python3 /tmp/sheet.py /tmp/$2 /tmp/$2.jpg 10
python3 asr_check.py specs/$1.py $F 2>&1 | tail -13
