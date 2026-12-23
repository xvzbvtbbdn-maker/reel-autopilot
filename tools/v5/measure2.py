import json, numpy as np, cv2
from PIL import Image
IM = np.array(Image.open("/home/claude/vito_ref/Vito_pose.png").convert("RGB")).astype(int)
BG = np.array((246,244,255))
C = dict(OR=(245,130,40), CR=(255,248,238), TE=(20,150,140), YE=(255,210,63), LG=(40,40,70), WH=(255,255,255), INK=(24,14,56))
HX, HY, R = 159.5, 175.1, 69.5
def near(col, tol=30): return (np.abs(IM - np.array(col)).sum(2) <= tol)
def shadowish():
    # background darkened by the drop shadow: proportional to BG
    f = IM / BG
    return (np.ptp(f, axis=2) < 0.035) & (f.mean(2) > 0.35)
FIG = ~shadowish()
out = {}
# outline width along the horizontal through the centre, left side
row = IM[int(HY)]
xs = [x for x in range(int(HX-R-8), int(HX-R+4)) if row[x].sum() < 250]
out["outline_px"] = len(xs); print("outline on head-left:", xs)
# inner ear colour: most common non-orange non-ink colour inside left ear box
box = IM[95:150, 92:132].reshape(-1, 3)
vals, cnt = np.unique(box, axis=0, return_counts=True)
cands = [(c, tuple(v)) for v, c in zip(vals, cnt) if np.abs(v - C["OR"]).sum() > 40 and v.sum() > 150 and np.abs(v - BG).sum() > 40]
cands.sort(reverse=True); print("ear colours", cands[:4])
INNER = np.array(cands[0][1])
def tri_from_mask(mk):
    ys, xs = np.nonzero(mk)
    pts = np.c_[xs, ys].astype(np.float32)
    hull = cv2.convexHull(pts).reshape(-1, 2)
    best, bt = 0, None
    n = len(hull)
    for a in range(n):
        for b in range(a+1, n):
            for c in range(b+1, n):
                ar = abs(np.cross(hull[b]-hull[a], hull[c]-hull[a])) / 2
                if ar > best: best, bt = ar, (hull[a], hull[b], hull[c])
    return [[float(p[0]-HX), float(p[1]-HY)] for p in bt]
yy, xx = np.mgrid[0:IM.shape[0], 0:IM.shape[1]]
outside_head = (xx-HX)**2 + (yy-HY)**2 > (R+out["outline_px"]+0.5)**2
for side, x0, x1 in (("L", 75, 160), ("R", 160, 245)):
    reg = np.zeros(IM.shape[:2], bool); reg[70:175, x0:x1] = True
    ear = reg & outside_head & FIG & (yy < HY)
    out[f"ear_{side}"] = tri_from_mask(ear)
    inner = reg & (np.abs(IM - INNER).sum(2) < 30)
    out[f"ear_in_{side}"] = tri_from_mask(inner)
print("ears", out["ear_L"], out["ear_in_L"])
def bb(mk):
    ys, xs = np.nonzero(mk); return [float(xs.min()-HX), float(ys.min()-HY), float(xs.max()-HX), float(ys.max()-HY)]
cell = np.zeros(IM.shape[:2], bool); cell[60:430, 40:330] = True
te = near(C["TE"]) & cell
hood = te.copy(); hood[:, :118] = False; hood[:, 202:] = False
out["hoodie"] = bb(hood & (yy > 245) & (yy < 345))
out["q"] = bb(near(C["YE"], 60) & cell)
legs = near(C["LG"], 30) & cell & (yy > 300)
out["legs"] = bb(legs)
# split legs into two by x
ys, xs = np.nonzero(legs); mid = np.median(xs)
out["leg_L"] = bb(legs & (xx < mid)); out["leg_R"] = bb(legs & (xx >= mid))
wh = near(C["WH"], 8) & cell & (yy > 370)
ys, xs = np.nonzero(wh); mid = np.median(xs)
out["shoe_L"] = bb(wh & (xx < mid)); out["shoe_R"] = bb(wh & (xx >= mid))
tipm = near(C["CR"], 20) & cell & (xx > 250) & (yy > 280) & (yy < 340)
out["tail_tip"] = bb(tipm)
tailor = near(C["OR"], 30) & cell & (xx > 185) & (yy > 300) & (yy < 380)
out["tail"] = tri_from_mask(tailor)
hl = near(C["OR"], 30) & cell & (xx < 118) & (yy > 310) & (yy < 350)
hr = near(C["OR"], 30) & cell & (xx > 200) & (xx < 240) & (yy > 310) & (yy < 350)
out["hand_L_idle"] = bb(hl); out["hand_R_idle"] = bb(hr)
# limb width: teal pixels across the left arm at the middle height
arm = te & (xx < 125) & (yy > 270) & (yy < 320)
ys, xs = np.nonzero(arm); print("left arm teal rows sample", [(y, (xs[ys==y].min(), xs[ys==y].max())) for y in range(280, 312, 8)])
json.dump(out, open("/home/claude/v5/vito_model.json", "w"), indent=1)
for k, v in out.items(): print(k, v)
