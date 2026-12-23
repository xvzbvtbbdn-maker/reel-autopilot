#!/bin/bash
# side-by-side "PRIMA | DOPO" of a reel, with the new version's sound: before_after.sh old.mp4 new.mp4 out.mp4
old="$1"; new="$2"; out="$3"
font=/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf
ffmpeg -v error -y -i "$old" -i "$new" -filter_complex "
[0:v]fps=30,scale=540:960,tpad=stop_mode=clone:stop_duration=2,drawtext=fontfile=$font:text='PRIMA':fontsize=40:fontcolor=white:borderw=4:bordercolor=black:x=(w-tw)/2:y=24[a];
[1:v]fps=30,scale=540:960,drawtext=fontfile=$font:text='DOPO':fontsize=40:fontcolor=0xFFD23F:borderw=4:bordercolor=black:x=(w-tw)/2:y=24[b];
[a][b]hstack=inputs=2:shortest=1[v]" -map "[v]" -map 1:a -c:v libx264 -preset veryfast -crf 21 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -shortest -movflags +faststart "$out.tmp.mp4" && mv "$out.tmp.mp4" "$out"
