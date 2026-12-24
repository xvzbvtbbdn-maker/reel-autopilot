"""Vito the storyteller for the story reels (24/12/2026): his bust in a round medallion (badge5) on the left just above
the captions (x 35-265, y 830-1060 on the frame: over bodies, not faces). One pose per sentence; on a change the bust
cross-fades and the medallion bounces a little; a slow breathing bob.
    NARR = Narrator(POSES, SPEC_work); def scene(key, u, ctx): NARR.scene(key, u, ctx)"""
import json
import math
import os

from PIL import Image

from badge5 import badge

VITO = "/home/claude/assets/veleno/vito/"


class Narrator:
    def __init__(self, poses, work, cx=150, cy=945, d=230):
        self.poses, self.work, self.cx, self.cy, self.d = poses, work, cx, cy, d
        self.sched = []

    def schedule(self):
        """[(time, pose)] over the whole film: each pose starts just before its sentence"""
        if not self.sched:
            tim = json.load(open(os.path.join(self.work, "timing.json")))
            for b in tim["beats"]:
                ps = self.poses[b["key"]]
                for i, p in enumerate(b["pieces"]):
                    self.sched.append((p["t0"] - 0.08, ps[min(i, len(ps) - 1)]))
        return self.sched

    def scene(self, key, u, ctx):
        sch = self.schedule()
        j = max([i for i, (t0, _) in enumerate(sch) if t0 <= ctx.t] or [0])
        pose, since = sch[j][1], ctx.t - sch[j][0]
        prev = sch[j - 1][1] if j > 0 and sch[j - 1][1] != pose else None
        k = min(1.0, max(0.0, since / 0.16))
        cy = self.cy + 2.5 * math.sin(2 * math.pi * ctx.t / 3.1)
        s = 1.0 + 0.06 * math.sin(math.pi * min(1.0, since / 0.30)) if prev and since < 0.30 else 1.0

        def put(p_, al):
            im = badge(VITO + f"vito_{p_}.png", self.d)
            if s != 1.0:
                im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            ctx.over.append((im, int(self.cx - im.width / 2), int(cy - im.height / 2), al, None, 0))

        if prev and k < 1:
            put(prev, 1.0)
            put(pose, k)
        else:
            put(pose, 1.0)
