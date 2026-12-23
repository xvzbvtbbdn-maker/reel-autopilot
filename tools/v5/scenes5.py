"""Small helpers shared by the v5 reel specs (scene area 1080 x 1100, origin top-left)."""
import math

import props5 as P


def pk(ctx, i):
    """start of caption piece i, in seconds from the start of the beat."""
    return ctx.p[i] if i < len(ctx.p) else 99.0


def bob(ctx, ph=0.0, amp=6.0, per=1.7):
    return amp * math.sin(2 * math.pi * ctx.t / per + ph)


def ease(k):
    k = min(1.0, max(0.0, k))
    return 1 - (1 - k) ** 3


def slide(ctx, t0, a, b, dur=0.35):
    k = ease((ctx.u - t0) / dur) if ctx.u >= t0 else 0.0
    return a + (b - a) * k


def popin(ctx, t0, dur=0.28):
    """1.0 when t0 <= 0 (things on screen from the first frame), otherwise a springy 0 -> 1."""
    if t0 <= 0.0:
        return 1.0
    return ctx.pop(t0, dur)


def group(ctx, cx, cy, color, n=3, gap=118, size=104, s=1.0, alpha=1.0, t0=0.0, stagger=0.06):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * gap
        k = popin(ctx, t0 + i * stagger if t0 > 0 else 0.0)
        ctx.put(P.person(color, size), x, cy + bob(ctx, i * 0.9, 3.0), s * k, alpha=alpha)


def bars(ctx, cx, base_y, fracs, colors, w=96, hmax=360, gap=34, grow_t0=0.0, grow=0.45, frm=None):
    """bars standing on base_y; frm (optional) = starting heights for an animated change."""
    n = len(fracs)
    for i, (f, c) in enumerate(zip(fracs, colors)):
        if frm is not None:
            f0 = frm[i]
            k = ease((ctx.u - grow_t0) / grow) if ctx.u >= grow_t0 else 0.0
            f = f0 + (f - f0) * k
        elif grow_t0 > 0:
            k = ease((ctx.u - grow_t0) / grow) if ctx.u >= grow_t0 else 0.0
            f = f * k
        if f < 0.02:
            continue
        f = round(f, 2)
        im = P.bar(f, c, w, hmax)
        x = cx + (i - (n - 1) / 2) * (w + gap)
        ctx.put(im, x, base_y - im.height / 2)
