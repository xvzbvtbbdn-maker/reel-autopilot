"""HyperFrames layer (23/12/2026, from the @paglietta.spiega method): the reel's text is written as a web page —
source pill, hook title, word-by-word captions (spoken word lit, the rest dimmed), key words in a yellow box,
numbers that count up, «quoted» words in an italic serif — over the picture rendered by render5 (--base), with the
final mix as audio. HyperFrames (HeyGen, open source) renders the page to the final MP4 with headless Chrome.

python3 hf5.py <spec.py> [--check] [--start s --end s] [--out file.mp4]
needs <work>/base.mp4 (render5 --base), <work>/mix.wav and <work>/timing.json.
"""
import html
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice5 import norm_words  # noqa: E402
from render5 import CAP_Y, PILL_Y, TITLE_Y, film_end  # noqa: E402

HF = "/home/claude/hf"
FONTS = {
    "pop800": HF + "/node_modules/@fontsource/poppins/files/poppins-latin-800-normal.woff2",
    "pop700": HF + "/node_modules/@fontsource/poppins/files/poppins-latin-700-normal.woff2",
    "serif_i": HF + "/node_modules/@fontsource/instrument-serif/files/instrument-serif-latin-400-italic.woff2",
}
GSAP = HF + "/node_modules/gsap/dist/gsap.min.js"
ENV = dict(os.environ, DO_NOT_TRACK="1", HYPERFRAMES_NO_TELEMETRY="1")


def load_spec(path):
    sp = importlib.util.spec_from_file_location("spec", path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m.SPEC


NUM = re.compile(r"^([«(]?)([$€]?)(\d+(?:[.,]\d+)?)(%|\s?\$|\s?€)?([.,:;?!»)]*)$")


def tokens_of(cap):
    """caption text -> tokens; keeps «quoted words» and numbers with their symbols together."""
    out = []
    for raw in cap.split():
        out.append(raw)
    return out


def token_time(piece, words):
    """time at which each caption token is spoken: tokens are matched to the recognised spoken words in order (the
    next piece's first word can start exactly where this piece ends, so the window is tried strict first)."""
    toks = tokens_of(piece["cap"])
    need = [max(1, len(norm_words(tk))) for tk in toks]
    lo = piece["t0"] - (0.005 if piece.get("split_start") else 0.05)
    for hi in (piece["t1"] - 0.005, piece["t1"] + 0.05):
        spoken = [w for w in words if lo <= w["t0"] <= hi]
        if len(spoken) == sum(need):
            times, k = [], 0
            for n in need:
                times.append(spoken[k]["t0"]); k += n
            return toks, times
    d = max(0.2, piece["t1"] - piece["t0"])                  # fall back: spread over the piece
    return toks, [piece["t0"] + d * i / max(1, len(toks)) for i in range(len(toks))]


def is_num(tok):
    m = NUM.match(tok)
    return bool(m and m.group(3))


def num_value(num):
    """'1.200' -> (1200, 0) (Italian thousands), '2,5' -> (2.5, 1), '242' -> (242, 0)."""
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", num):
        return float(num.replace(".", "")), 0
    if "," in num or "." in num:
        a, b = re.split(r"[.,]", num)
        return float(a + "." + b), len(b)
    return float(num), 0


def counts_up(tok, prev):
    """only big amounts run up from zero: money, percentages, values from 100 up (not years); never the second
    number of «11 su 12», which would read «11 su 8» on the way."""
    m = NUM.match(tok)
    if not m or not m.group(3):
        return False
    if prev and prev.strip("«»,.").lower() in ("su", "di", "e"):
        return False
    v, dec = num_value(m.group(3))
    money = bool(m.group(2)) or bool(m.group(4) and m.group(4).strip() in ("$", "€"))
    pct = bool(m.group(4) and m.group(4).strip() == "%")
    year = dec == 0 and 1900 <= v <= 2099 and not money and not pct
    return money or pct or (v >= 100 and not year)


def boxed(tokens, punch, n_piece=None):
    """which tokens get the yellow box: numbers always; on a «punch» piece also the last word (all, if the whole
    piece is 1-2 words: a long piece cut into lines boxes only its very last word)."""
    box = [bool(NUM.match(t)) for t in tokens]
    if punch and not any(box):
        if (n_piece or len(tokens)) <= 2:
            box = [True] * len(tokens)
        else:
            box[-1] = True
    return box


def floor_s(n_words):
    return 0.75 * (0.5 + 0.3 * n_words)


CAP_FONT = 60
CAP_X0, CAP_X1 = 120, 780      # caption box: inside every platform's safe area (TikTok's rail starts at 780)
MAXW = CAP_X1 - CAP_X0 - 10    # px of text on one line (the 10 px stroke sticks out by 5 px each side)
BOX_PAD = 20                   # a yellow box adds 8 px padding and 2 px margin on each side
_FONT = None
# 23/12/2026: the look follows the subject («cambiare in base all'argomento anche l'impostazione del video»)
THEMES = {
    "medievale": dict(
        fonts={"cinzel": "/home/claude/fonts/Cinzel[wght].ttf", "fraktur": "/home/claude/fonts/UnifrakturMaguntia-Book.ttf"},
        measure=("/home/claude/fonts/Cinzel[wght].ttf", b"Bold"), title_measure=("/home/claude/fonts/Cinzel[wght].ttf", b"Black"),
        box_ink="#2a1606",
        css='''
@font-face { font-family: "Cinzel"; font-weight: 400 900; src: url(assets/cinzel.ttf) format("truetype"); }
@font-face { font-family: "Fraktur"; src: url(assets/fraktur.ttf) format("truetype"); }
.pill { top: 282px; padding: 7px 26px 6px; border-radius: 6px; background: linear-gradient(#8b2323, #5c1212);
  color: #f6e7c1; font: 700 30px/1.25 "Cinzel"; letter-spacing: 1.5px; border: 3px solid #d8b25a;
  box-shadow: 0 4px 0 rgba(20, 8, 2, .55), 0 0 18px rgba(0, 0, 0, .45); }
#title div { font-family: "Cinzel"; font-weight: 900; color: #f6e7c1; letter-spacing: 0;
  -webkit-text-stroke: 8px #241104; text-shadow: 0 0 2px #241104, 0 6px 0 rgba(26, 12, 3, .6), 0 0 28px rgba(255, 168, 60, .38); }
#title .t2 { color: #ecb94c; }
.cap { font: 700 64px/1.2 "Cinzel"; letter-spacing: 0; color: #f6e7c1; }
.w { -webkit-text-stroke: var(--sw) #1c0d03; text-shadow: 0 4px 14px rgba(0, 0, 0, .75), 0 0 16px rgba(255, 150, 50, .22); }
.w.box::before { background: linear-gradient(#f4e2b4, #d6b36f); border-radius: 5px; border: 2px solid #6e4614;
  box-shadow: 0 5px 0 rgba(36, 16, 4, .62); }
.w.serif { font-family: "Fraktur"; font-style: normal; font-weight: 400; font-size: 1.1em; }
'''),
}
THEMES["moderno"] = dict(             # 25/12/2026: modern story series («Lo sconosciuto nelle foto»): clean sans, red key words
    fonts={"inter": "/home/claude/fonts/dl/Inter.ttf"},
    measure=("/home/claude/fonts/dl/Inter.ttf", b"ExtraBold"), title_measure=("/home/claude/fonts/dl/Inter.ttf", b"Black"),
    box_ink="#ffffff",
    css='''
@font-face { font-family: "Inter"; font-weight: 100 900; src: url(assets/inter.ttf) format("truetype"); }
.pill { top: 286px; padding: 6px 22px; border-radius: 6px; background: rgba(8, 10, 16, .72); color: #f2f2f2;
  font: 700 30px/1.25 "Inter"; letter-spacing: .5px; border-left: 5px solid #e0322f; }
#title div { font-family: "Inter"; font-weight: 900; color: #ffffff; letter-spacing: -1.5px;
  -webkit-text-stroke: 8px #07080c; text-shadow: 0 0 2px #07080c, 0 6px 0 rgba(0, 0, 0, .55), 0 0 26px rgba(0, 0, 0, .55); }
#title .t2 { color: #ff4a3d; }
.cap { font: 800 64px/1.18 "Inter"; letter-spacing: -0.5px; color: #ffffff; }
.w { -webkit-text-stroke: var(--sw) #06070b; text-shadow: 0 4px 14px rgba(0, 0, 0, .8); }
.w.box::before { background: #e0322f; border-radius: 8px; box-shadow: 0 5px 0 rgba(0, 0, 0, .55); }
''')
THEME = None


def text_w(t):
    global _FONT
    if _FONT is None:
        from PIL import ImageFont
        if THEME:
            path, var = THEMES[THEME]["measure"]
            _FONT = ImageFont.truetype(path, 64)
            _FONT.set_variation_by_name(var)
        else:
            _FONT = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", CAP_FONT)
    w = 0.0
    for k, tok in enumerate(t.split()):
        f = 0.86 if ("«" in tok or "»" in tok) else 1.0     # «quoted» words are in the narrower italic serif
        w += _FONT.getlength(tok + (" " if k < len(t.split()) - 1 else "")) * 1.04 * f
    return w


WEAK = set("""a ad al allo alla ai agli alle all' da dal dallo dalla dai dagli dalle dall' di d' del dello della dei
degli delle dell' in nel nello nella nei negli nelle nell' su sul sullo sulla sui sugli sulle sull' con col per tra fra
il lo la i gli le l' un uno una un' e ed o od ma che se non ci si mi ti vi ne chi cui come quanto quanti
più meno molto molti molta molte tanto tanti tanta tante poco pochi poca poche ogni questo questa questi queste quel
quella quelli quelle quello quale quali tutto tutti tutta tutte suo sua suoi sue mio mia tuo tua""".split())


def n_boxes(toks, punch, last):
    """yellow boxes on a line: its numbers, or (punch piece without numbers) the piece's last word if the line has it."""
    k = sum(1 for t in toks if NUM.match(t))
    return k if k else (1 if punch and last else 0)


def line_w(toks, punch=False, last=True):
    return text_w(" ".join(toks)) + BOX_PAD * n_boxes(toks, punch, last)


def split_long(p, words):
    """a piece wider than one line is cut into the fewest one-line groups; among those cuts, the one with the fewest
    lines ending on «a/di/il…», then the fewest one-word groups, then the longest shortest group on screen, then the
    most even widths."""
    toks = p["cap"].split()
    if line_w(toks, p["punch"]) <= MAXW or len(toks) < 2:
        return [p]
    _, times = token_time(p, words)
    n = len(toks)
    best = None
    for mask in range(1 << (n - 1)):                   # every way to cut n tokens into contiguous groups
        cuts = [k for k in range(1, n) if mask >> (k - 1) & 1]
        bounds = [0] + cuts + [n]
        groups = [" ".join(toks[a:b]) for a, b in zip(bounds, bounds[1:])]
        widths = [line_w(toks[a:b], p["punch"], b == n) for a, b in zip(bounds, bounds[1:])]
        if max(widths) > MAXW and any(b - a > 1 for a, b, w in zip(bounds, bounds[1:], widths) if w > MAXW):
            continue
        starts = [times[a] for a in bounds[:-1]] + [p["t1"]]
        durs = [b - a for a, b in zip(starts, starts[1:])]
        singles = sum(1 for a, b in zip(bounds, bounds[1:]) if b - a == 1)
        dangling = sum(1 for b in bounds[1:-1] if toks[b - 1].lower().strip("«»,") in WEAK)   # «tieni a | mente»
        score = (len(groups), dangling, singles, -min(durs), max(widths) - min(widths))
        if best is None or score < best[0]:
            best = (score, bounds)
    bounds = best[1]
    out = []
    for gi, (a, b) in enumerate(zip(bounds, bounds[1:])):
        q = dict(p, cap=" ".join(toks[a:b]), n_piece=n)
        if gi > 0:
            q["t0"], q["split_start"] = times[a], True
        if gi < len(bounds) - 2:
            q["t1"], q["split_end"], q["punch"] = times[b], True, False
        out.append(q)
    return out


GOOD_BREAK = (",", ":", ";", "?", "!", ".")


def best_lines(toks, times, box, t_end, piece_end):
    """the best way to cut one sentence into one-line caption groups. Each group costs 4; a break costs nothing at
    punctuation or where the script itself broke the line, 0.5 after a comma, 3 elsewhere, 6 more after «a/di/il…»,
    4 more right after a number («15 | dollari»); one-word groups cost 2; then time on screen and even widths."""
    n = len(toks)
    wcache = {}

    def width(a, b):
        if (a, b) not in wcache:
            wcache[(a, b)] = text_w(" ".join(toks[a:b])) + BOX_PAD * sum(box[a:b])
        return wcache[(a, b)]

    def brk_cost(b):
        prev = toks[b - 1]
        bare = prev.rstrip("»")
        if bare.endswith((".", "?", "!", ":", ";")) or piece_end[b - 1]:
            c = 0.0
        elif bare.endswith(","):
            c = 0.5
        else:
            c = 4.0
        if prev.lower().strip("«»") in WEAK:        # «più,» ends a phrase: only a bare «più» binds forward
            c += 8
        if NUM.match(prev) and not bare.endswith((",", ".", ":", ";", "?", "!")):
            c += 4
        return c
    best = None
    for mask in range(1 << (n - 1)):
        bounds = [0] + [k for k in range(1, n) if mask >> (k - 1) & 1] + [n]
        spans = list(zip(bounds, bounds[1:]))
        if any(width(a, b) > MAXW and b - a > 1 for a, b in spans):
            continue
        starts = [times[a] for a, _ in spans] + [t_end]
        durs = [y - x for x, y in zip(starts, starts[1:])]
        singles = sum(1 for a, b in spans if b - a == 1) if n > 1 else 0
        ws = [width(a, b) for a, b in spans]
        cost = (4 * len(spans) + sum(brk_cost(b) for b in bounds[1:-1]) + 1.5 * singles - 3 * min(1.0, min(durs))
                + 0.002 * (max(ws) - min(ws)))
        if best is None or cost < best[0]:
            best = (cost, spans)
    return best[1]


def chunks(beats, words):
    """caption groups: each beat's words, with their spoken times and yellow boxes, are cut into sentences (. ? !)
    and each sentence into the best one-line groups, wherever the script's own line breaks were."""
    out = []
    for bi, b in enumerate(beats):
        toks, times, box, pend = [], [], [], []
        for p in b["pieces"]:
            t_, ti_ = token_time(p, words)
            toks += t_; times += ti_; box += boxed(t_, p["punch"])
            pend += [False] * (len(t_) - 1) + [True]
        for k in range(1, len(times)):                         # times never go backwards
            times[k] = max(times[k], times[k - 1] + 0.02)
        nxt = beats[bi + 1]["t0"] if bi + 1 < len(beats) else None
        sents, a = [], 0
        for k, tk in enumerate(toks):
            if tk.rstrip("»").endswith((".", "?", "!")) or k == len(toks) - 1:
                sents.append((a, k + 1)); a = k + 1
        for si, (a, z) in enumerate(sents):
            t_end = times[sents[si + 1][0]] if si + 1 < len(sents) else (nxt if nxt is not None else times[z - 1] + 2.0)
            for ga, gz in best_lines(toks[a:z], times[a:z], box[a:z], t_end, pend[a:z]):
                out.append({"cap": " ".join(toks[a + ga:a + gz]), "toks": toks[a + ga:a + gz],
                            "times": times[a + ga:a + gz], "box": box[a + ga:a + gz], "t0": times[a + ga]})
    return out


def last_group_t0(timing):
    """when the reel's last caption group appears (the film must hold it at least 2 s)."""
    beats = timing["beats"]
    words = [w for b in beats for w in b["words"]]
    return chunks(beats, words)[-1]["t0"]


def title_size(lines, width=760, hi=76, lo=46):
    from PIL import ImageFont
    for size in range(hi, lo - 1, -2):
        if THEME:
            path, var = THEMES[THEME]["title_measure"]
            f = ImageFont.truetype(path, size)
            f.set_variation_by_name(var)
        else:
            f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", size)
        if max(f.getlength(t) * 1.05 for t in lines) + 2 * 9 <= width:
            return size
    return lo


def build(spec_path):
    global THEME, _FONT
    S = load_spec(spec_path)
    THEME, _FONT = (S.get("theme") if S.get("theme") in THEMES else None), None
    work = S["work"]
    tim = json.load(open(os.path.join(work, "timing.json")))
    dur = film_end(tim)
    proj = os.path.join(work, "hf")
    os.makedirs(os.path.join(proj, "assets"), exist_ok=True)
    for name, src in (("base.mp4", os.path.join(work, "base.mp4")), ("mix.wav", os.path.join(work, "mix.wav")),
                      ("gsap.min.js", GSAP)):
        shutil.copyfile(src, os.path.join(proj, "assets", name))
    for k, f in FONTS.items():
        shutil.copyfile(f, os.path.join(proj, "assets", k + ".woff2"))
    for k, f in (THEMES[THEME]["fonts"].items() if THEME else ()):
        shutil.copyfile(f, os.path.join(proj, "assets", k + os.path.splitext(f)[1]))
    beats = tim["beats"]
    words = [w for b in beats for w in b["words"]]
    pieces = chunks(beats, words)
    hook = beats[0]
    caps_html, js = [], []
    for i, p in enumerate(pieces):
        toks, times, box = p["toks"], p["times"], p["box"]
        spans = []
        cnt = [counts_up(tk, toks[j - 1] if j else "") for j, tk in enumerate(toks)]
        for j, (tk, bx) in enumerate(zip(toks, box)):
            cls = ["w"]
            if bx:
                cls.append("box")
            if tk.startswith("«") or tk.endswith("»") or "«" in tk:
                cls.append("serif")
            inner = html.escape(tk)
            if cnt[j]:
                pre, cur, num, suf, tail = NUM.match(tk).groups()
                v, dec = num_value(num)
                inner = (f'{html.escape(pre + cur)}<span class="num" data-to="{v}" data-dec="{dec}">0</span>'
                         f'{html.escape((suf or "") + tail)}')
            spans.append(f'<span id="w{i}_{j}" class="{" ".join(cls)}"><span class="tx">{inner}</span></span>')
        caps_html.append(f'<div id="c{i}" class="cap">{" ".join(spans)}</div>')
        show = max(0.1, p["t0"] - 0.06) if i == 0 else max(0.1, p["t0"] - 0.06)
        hide = (pieces[i + 1]["t0"] - 0.06) if i + 1 < len(pieces) else None
        js.append(f'tl.set("#c{i}", {{opacity: 1}}, {show:.3f});')
        if hide is not None:
            js.append(f'tl.set("#c{i}", {{opacity: 0}}, {hide:.3f});')
        js.append(f'tl.fromTo("#c{i}", {{scale: 0.86}}, {{scale: 1, duration: 0.16, ease: "back.out(2.2)"}}, '
                  f'{show:.3f});')
        for j, t in enumerate(times):
            dim = 0.0 if is_num(toks[j]) else 0.4      # a number appears only when it is said
            at = max(show, t - 0.03)
            js.append(f'tl.fromTo("#w{i}_{j}", {{opacity: {dim}, scale: 0.94}}, {{opacity: 1, scale: 1, '
                      f'duration: 0.12, ease: "power2.out"}}, {at:.3f});')
            if box[j]:
                js.append(f'tl.fromTo("#w{i}_{j}", {{"--bo": 0, "--bx": 0.6}}, {{"--bo": 1, "--bx": 1, '
                          f'duration: 0.14, ease: "back.out(2)"}}, {at:.3f});')
                ink = THEMES[THEME]["box_ink"] if THEME else "#1b1238"
                js.append(f'tl.fromTo("#w{i}_{j}", {{color: "{"#f6e7c1" if THEME else "#ffffff"}", "--sw": "10px"}}, {{color: "{ink}", '
                          f'"--sw": "0px", duration: 0.08}}, {at:.3f});')
            if cnt[j]:
                js.append(f'countUp("#w{i}_{j} .num", {at:.3f}, 0.45);')
    title1, title2 = (html.escape(x) for x in S["title"])
    tsize = title_size(S["title"])
    src = html.escape(S.get("src_screen") or S["src"])
    # 27/12/2026 (Emmanuele: «si deve capire che sono puntate, che sono collegate»): a series gets a big badge,
    # red «PUNTATA N» + the series name, for the whole video; it pops in big at the start, then settles
    series = S.get("series")
    if series:
        pill = (f'<div class="pill series"><span class="ep">PUNTATA {series[1]}</span>'
                f'<span class="st">{html.escape(series[0].upper())}</span></div>')
        js.insert(0, 'tl.fromTo(".pill.series", { opacity: 0, scale: 0.55 }, '
                     '{ opacity: 1, scale: 1.12, duration: 0.45, ease: "back.out(2.2)" }, 0.06);\n'
                     'tl.to(".pill.series", { scale: 1, duration: 0.5, ease: "power2.inOut" }, 2.0);')
    else:
        pill = f'<div class="pill">{src}</div>'
    accent = S.get("accent", "#FFD23F")
    page = f'''<!doctype html>
<html><head><meta charset="utf-8">
<style>
@font-face {{ font-family: "Pop"; font-weight: 800; src: url(assets/pop800.woff2) format("woff2"); }}
@font-face {{ font-family: "Pop"; font-weight: 700; src: url(assets/pop700.woff2) format("woff2"); }}
@font-face {{ font-family: "SerifI"; font-style: italic; src: url(assets/serif_i.woff2) format("woff2"); }}
html, body {{ margin: 0; padding: 0; background: #000; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
#base {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
.pill {{ position: absolute; top: 296px; left: 504px; translate: -50% 0; width: max-content; max-width: 740px;
  box-sizing: border-box; padding: 5px 22px;
  border-radius: 24px; background: rgba(20, 12, 40, .68); color: #ece8ff; font: 700 28px/1.25 "Pop";
  text-align: center; letter-spacing: .2px; }}
#title {{ position: absolute; top: {TITLE_Y}px; left: 124px; width: 760px; text-align: center; }}
#title div {{ font: 800 {tsize}px/1.06 "Pop"; color: #fff; letter-spacing: -1px;
  text-shadow: 0 0 2px #120a2a, 0 6px 0 rgba(14, 8, 34, .55), 0 0 22px rgba(10, 6, 30, .55);
  -webkit-text-stroke: 9px #120a2a; paint-order: stroke fill; }}
#title .t2 {{ color: {accent}; }}
.cap {{ position: absolute; left: {CAP_X0}px; width: {CAP_X1 - CAP_X0}px; bottom: 682px; transform-origin: 50% 100%;
  text-align: center; opacity: 0;
  font: 800 {CAP_FONT}px/1.2 "Pop"; color: #fff; letter-spacing: -.5px; }}
.w {{ display: inline-block; vertical-align: top; position: relative; opacity: .4; --sw: 10px;
  -webkit-text-stroke: var(--sw) #0c0720; paint-order: stroke fill; text-shadow: 0 5px 14px rgba(8, 4, 24, .6); }}
.w.box {{ isolation: isolate; padding: 0 8px; margin: 0 2px; text-shadow: none; --bo: 0; --bx: .6; }}
.w .tx {{ position: relative; z-index: 1; }}
.w.box::before {{ content: ""; position: absolute; left: 0; right: 0; top: 7px; bottom: 5px; z-index: 0;
  background: #FFD23F; border-radius: 14px; box-shadow: 0 6px 0 rgba(12, 6, 30, .55);
  opacity: var(--bo); transform: scaleX(var(--bx)); }}
.w.serif {{ font-family: "SerifI"; font-style: italic; font-weight: 400; font-size: 1.12em; letter-spacing: 0; }}
{THEMES[THEME]["css"] if THEME else ""}
.pill.series {{ top: 262px; padding: 0; display: flex; align-items: stretch; max-width: none; overflow: hidden;
  border: 0; border-radius: 10px; background: rgba(8, 10, 16, .80); transform-origin: 50% 0;
  box-shadow: 0 6px 18px rgba(0, 0, 0, .45); }}
.pill.series .ep {{ background: #e0322f; color: #fff; font: 900 42px/1 "Inter", sans-serif; letter-spacing: .5px;
  padding: 13px 18px 11px; }}
.pill.series .st {{ display: flex; align-items: center; padding: 0 20px; color: #f2f2f2;
  font: 800 24px/1 "Inter", sans-serif; letter-spacing: 2px; }}
</style>
<script src="assets/gsap.min.js"></script>
</head>
<body>
<div id="root" data-composition-id="root" data-width="1080" data-height="1920" data-start="0" data-duration="{dur}">
  <video id="base" class="clip" data-start="0" data-duration="{dur}" src="assets/base.mp4" muted playsinline></video>
  <audio id="mix" data-start="0" data-duration="{dur}" src="assets/mix.wav" data-volume="1"></audio>
  {pill}
  <div id="title"><div class="t1">{title1}</div><div class="t2">{title2}</div></div>
  {"".join(caps_html)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
function countUp(sel, t0, d) {{
  document.querySelectorAll(sel).forEach(el => {{
    const to = parseFloat(el.dataset.to), dec = parseInt(el.dataset.dec || "0");
    const o = {{ v: 0 }};
    tl.to(o, {{ v: to, duration: d, ease: "power3.out", onUpdate: () => {{
      el.textContent = dec ? o.v.toFixed(dec).replace(".", ",") : Math.round(o.v).toLocaleString("it-IT"); }} }}, t0);
  }});
}}
tl.to("#title", {{ opacity: 0, y: -24, duration: 0.25, ease: "power2.in" }}, {min(hook["t1"], dur - 0.3):.3f});
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script>
</body></html>
'''
    open(os.path.join(proj, "index.html"), "w").write(page)
    return proj, dur


def hf(*args):
    return subprocess.run(["npx", "hyperframes", *args], cwd=HF, env=ENV, capture_output=True, text=True)


def main():
    a = sys.argv[1:]
    spec = a[0]
    S = load_spec(spec)
    proj, dur = build(spec)
    if "--check" in a:
        r = hf("check", proj)
        print(r.stdout[-3000:], r.stderr[-2000:])
    out = a[a.index("--out") + 1] if "--out" in a else os.path.join(S["out_dir"], S["file"] + ".mp4")
    local = os.path.join(S["work"], "hf_render")            # frames are written next to the output: keep them on
    os.makedirs(local, exist_ok=True)                        # the local disk, not on the synced outputs folder
    part = os.path.join(local, S["file"] + ".part.mp4")
    args = ["render", proj, "-o", part, "--fps", "30", "--quality", "delivery", "--workers", "2", "--quiet"]
    if "--start" in a:
        args += ["--start", a[a.index("--start") + 1]]
    if "--end" in a:
        args += ["--end", a[a.index("--end") + 1]]
    r = hf(*args)
    if r.returncode != 0 or not os.path.exists(part):
        print(r.stdout[-4000:], r.stderr[-4000:])
        sys.exit(1)
    mixed = os.path.join(local, S["file"] + ".mix.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", part, "-i", os.path.join(S["work"], "mix.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", mixed], check=True)
    os.remove(part)
    shutil.copyfile(mixed, out + ".tmp.mp4")
    os.replace(out + ".tmp.mp4", out)
    os.remove(mixed)
    print(out)


if __name__ == "__main__":
    main()
