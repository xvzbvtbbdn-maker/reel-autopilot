import cv2, numpy as np, glob, sys, os
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
fs = sorted(glob.glob(d + "/t_*.png"))
ims = []
for f in fs:
    i = cv2.resize(cv2.imread(f), (252, 448), interpolation=cv2.INTER_AREA)
    cv2.putText(i, os.path.basename(f)[2:-4], (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2); ims.append(i)
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[k:k + cols]) for k in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
