# pub.sh <id> <cover_s>: encodes the final video for the web and takes the cover frame
F=/home/claude/serie/render/$1.mp4; O=/home/claude/serie/publish/$1
ffmpeg -v error -y -i $F -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a copy -movflags +faststart $O.mp4
ffmpeg -v error -y -ss $2 -i $O.mp4 -frames:v 1 -q:v 2 $O.jpg
ls -la $O.mp4 $O.jpg; ffprobe -v error -show_entries format=duration -of csv=p=0 $O.mp4
