"""Real-ESRGAN general x4 v3 (SRVGGNetCompact, BSD-3, weights from the xinntao/Real-ESRGAN GitHub release) on CPU,
for Gemini's 756x1344 pictures: x4, then saved at 3x (2268x4032) so close-ups stay sharp.
python3 upscale5.py in.jpg out.jpg"""
import sys
import time

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

W8 = "/home/claude/ext/esrgan/realesr-general-x4v3.pth"


class SRVGGNetCompact(nn.Module):
    def __init__(self, nf=64, nc=32, up=4):
        super().__init__()
        self.up = up
        body = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(nc):
            body += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        body += [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]
        self.body = nn.ModuleList(body)
        self.ps = nn.PixelShuffle(up)

    def forward(self, x):
        o = x
        for m in self.body:
            o = m(o)
        return self.ps(o) + F.interpolate(x, scale_factor=self.up, mode="nearest")


def run(src, dst, keep=3.0, tile=400, pad=16):
    torch.set_num_threads(2)
    net = SRVGGNetCompact()
    net.load_state_dict(torch.load(W8, map_location="cpu", weights_only=True)["params"], strict=True)
    net.eval()
    img = cv2.imread(src, cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255.0
    h, w = img.shape[:2]
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    x = torch.from_numpy(np.ascontiguousarray(img.transpose(2, 0, 1)))[None]
    t0 = time.time()
    with torch.inference_mode():
        for y0 in range(0, h, tile):
            for x0 in range(0, w, tile):
                y1, x1 = min(h, y0 + tile), min(w, x0 + tile)
                ya, xa, yb, xb = max(0, y0 - pad), max(0, x0 - pad), min(h, y1 + pad), min(w, x1 + pad)
                o = net(x[:, :, ya:yb, xa:xb])[0].numpy().transpose(1, 2, 0)
                out[y0 * 4:y1 * 4, x0 * 4:x1 * 4] = o[(y0 - ya) * 4:(y1 - ya) * 4, (x0 - xa) * 4:(x1 - xa) * 4]
    out = np.clip(out * 255.0 + 0.5, 0, 255).astype(np.uint8)
    if keep != 4.0:
        out = cv2.resize(out, (int(w * keep), int(h * keep)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(dst, out[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"{dst}: {out.shape[1]}x{out.shape[0]} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
