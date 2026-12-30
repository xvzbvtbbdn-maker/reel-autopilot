# via la cornice di carta: 16 px ai lati, 28 sopra e sotto (stesso rapporto 9:16), poi di nuovo 756x1344; e la griglia per misurare i punti
import cv2,glob,sys,numpy as np
D='/home/claude/assets/castello_if/'; ep=sys.argv[1]; ims=[]
for f in sorted(glob.glob(D+f'orig/{ep}_*.jpg')):
    a=cv2.imread(f); h,w=a.shape[:2]; c=a[28:h-28,16:w-16]; c=cv2.resize(c,(756,1344),interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(D+f.split('/')[-1],c,[cv2.IMWRITE_JPEG_QUALITY,97])
    a=c.copy()
    for x in range(0,756,100): cv2.line(a,(x,0),(x,1343),(0,255,255),1); cv2.putText(a,str(x),(x+2,16),0,0.55,(0,255,0),2)
    for y in range(0,1344,100): cv2.line(a,(0,y),(755,y),(0,255,255),1); cv2.putText(a,str(y),(2,y+16),0,0.55,(0,255,0),2)
    ims.append(cv2.resize(a,(504,896),interpolation=cv2.INTER_AREA)); print(f.split('/')[-1],(w,h))
cv2.imwrite(f'/tmp/g4/{ep}_a.jpg',np.hstack(ims[:5]),[cv2.IMWRITE_JPEG_QUALITY,88]); cv2.imwrite(f'/tmp/g4/{ep}_b.jpg',np.hstack(ims[5:]),[cv2.IMWRITE_JPEG_QUALITY,88])
