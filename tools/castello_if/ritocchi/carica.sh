#!/bin/bash
# bash /tmp/carica.sh <spec> <secondo copertina> <n puntata>: video leggero, copertina, didascalie, ramo media, coda YouTube
bash /tmp/pub.sh $1 $2 && cp /home/claude/serie/publish/$1.mp4 /mnt/user-data/outputs/castello_if_puntata$3.mp4
cd /home/claude/contenuti/castello_if && python3 pubblica_if.py $3 --coda
cd /tmp/media_wt && git fetch -q origin media && git checkout -q --detach origin/media && cp /home/claude/serie/publish/$1.mp4 /home/claude/serie/publish/$1.jpg . && git add $1.mp4 $1.jpg && git commit -qm "Castello d'If $3: video e copertina" && git push -q origin HEAD:media 2>/dev/null
C=$(git rev-parse HEAD); git fetch -q origin media; [ "$C" = "$(git rev-parse origin/media)" ] && echo "MEDIA $C" || echo "ERRORE: media non aggiornato"
curl -sI https://raw.githubusercontent.com/xvzbvtbbdn-maker/reel-autopilot/$C/$1.mp4 | grep HTTP/2
cd /home/claude/reel-autopilot && git pull -q --rebase origin main; git add queue/$1.json && git commit -qm "In coda: Castello d'If, puntata $3" && git push -q origin HEAD:main; git log --oneline -1; python3 -c "import json;d=json.load(open('queue/$1.json'));print(d.get('publish_at') or d.get('when'))"
