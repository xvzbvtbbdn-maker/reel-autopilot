"""Daily PDF for Emmanuele (rebuilt 23/12/2026): strategy, storyboard and ratings of the day's reels, following the
master prompt's eight points. python3 pdf5.py <content.py>  ->  writes the PDF named in the content module."""
import importlib.util
import json
import os
import subprocess
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

G = "/usr/share/fonts/truetype/google-fonts/"
D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Pop", G + "Poppins-Regular.ttf"))
pdfmetrics.registerFont(TTFont("PopM", G + "Poppins-Medium.ttf"))
pdfmetrics.registerFont(TTFont("PopB", G + "Poppins-Bold.ttf"))
pdfmetrics.registerFont(TTFont("PopI", G + "Poppins-Italic.ttf"))
pdfmetrics.registerFont(TTFont("DV", D + "DejaVuSans.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily  # noqa: E402
registerFontFamily("Pop", normal="Pop", bold="PopB", italic="PopI", boldItalic="PopB")

INK = colors.HexColor("#1b1238")
TEAL = colors.HexColor("#14968c")
ORANGE = colors.HexColor("#f58228")
SOFT = colors.HexColor("#f4f1fb")
LINE = colors.HexColor("#d9d3ea")

ST = {
    "h1": ParagraphStyle("h1", fontName="PopB", fontSize=19, leading=24, textColor=INK, spaceAfter=2),
    "sub": ParagraphStyle("sub", fontName="PopM", fontSize=10.5, leading=14, textColor=TEAL, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="PopB", fontSize=15, leading=19, textColor=INK, spaceBefore=4, spaceAfter=2),
    "h3": ParagraphStyle("h3", fontName="PopB", fontSize=11.5, leading=15, textColor=ORANGE, spaceBefore=9,
                         spaceAfter=3),
    "p": ParagraphStyle("p", fontName="Pop", fontSize=9.6, leading=13.6, textColor=INK, alignment=TA_LEFT,
                        spaceAfter=4),
    "b": ParagraphStyle("b", fontName="Pop", fontSize=9.6, leading=13.4, textColor=INK, leftIndent=12,
                        bulletIndent=2, spaceAfter=2),
    "c": ParagraphStyle("c", fontName="Pop", fontSize=8.3, leading=11, textColor=INK),
    "cb": ParagraphStyle("cb", fontName="PopB", fontSize=8.3, leading=11, textColor=INK),
    "cap": ParagraphStyle("cap", fontName="Pop", fontSize=7.8, leading=10, textColor=colors.HexColor("#5a5275"),
                          alignment=1),
    "note": ParagraphStyle("note", fontName="PopI", fontSize=8, leading=10.5, textColor=colors.HexColor("#5a5275")),
}


def P(t, s="p"):
    return Paragraph(t, ST[s])


def bullets(items):
    return [Paragraph(t, ST["b"], bulletText="•") for t in items]


def fmt(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def frame(video, t, out, w=360):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf",
                    f"scale={w}:-2", "-q:v", "3", out], check=True)
    return out


def table(rows, widths, head=True, zebra=True, valign="TOP"):
    t = Table(rows, colWidths=widths, repeatRows=1 if head else 0)
    sty = [("VALIGN", (0, 0), (-1, -1), valign), ("GRID", (0, 0), (-1, -1), 0.4, LINE),
           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
           ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]
    if head:
        sty += [("BACKGROUND", (0, 0), (-1, 0), INK), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
    if zebra:
        for i in range(1 if head else 0, len(rows)):
            if i % 2 == 0:
                sty.append(("BACKGROUND", (0, i), (-1, i), SOFT))
    t.setStyle(TableStyle(sty))
    return t


def hdr(t):
    return Paragraph(t, ParagraphStyle("th", parent=ST["cb"], textColor=colors.white))


def reel_section(R, tmp):
    tim = json.load(open(R["timing"]))
    dur = R.get("duration") or tim["duration"]
    out = [P(R["title"], "h2"),
           P(f"Esce {R['when']} · durata {fmt(dur)} s · voce «vivace»", "sub"),
           P("1. Strategia virale", "h3"), P(R["strategy"]),
           P("2. Durata ideale", "h3"), P(R["duration_text"].replace("{dur}", fmt(dur))),
           P("3. Storyboard secondo per secondo", "h3"),
           P("Il gancio, inquadratura per inquadratura (un pezzo di frase = un'inquadratura):", "p")]
    hook = tim["beats"][0]
    cells, caps = [], []
    for i, pc in enumerate(hook["pieces"]):
        tm = min(pc["t1"] - 0.05, pc["t0"] + 0.55) if i else 0.0
        img = frame(R["video"], tm, os.path.join(tmp, f"{R['id']}_hook{i}.jpg"))
        cells.append(Image(img, width=38 * mm, height=38 * mm * 16 / 9))
        caps.append(P(f"{fmt(pc['t0'] if i else 0.0)}-{fmt(pc['t1'])} s · «{pc['text']}»", "cap"))
    out.append(table([cells, caps], [56 * mm] * len(cells), head=False, zebra=False, valign="MIDDLE"))
    out.append(Spacer(1, 5))
    rows = [[hdr("Scena"), hdr("Secondi"), hdr("Voce (pezzo per pezzo)"), hdr("Immagini e azione"), hdr("Audio")]]
    for b in tim["beats"]:
        voice = "<br/>".join(
            (f"{fmt(p['t0'])}-{fmt(p['t1'])} <b>«{p['text']}»</b>" if p["punch"] else
             f"{fmt(p['t0'])}-{fmt(p['t1'])} «{p['text']}»") for p in b["pieces"])
        audio = []
        if b is not tim["beats"][0]:
            audio.append(f"{fmt(max(0, b['t0'] - 0.18))} s: whoosh di passaggio")
        for p in b["pieces"]:
            if p["punch"] and not any(ch.isdigit() for ch in p["cap"]):
                audio.append(f"{fmt(p['t0'])} s: pop su «{p['text'].split()[0]}»")
        audio.append("musica sotto la voce")
        rows.append([P(R["scene_names"][b["key"]], "c"), P(f"{fmt(b['t0'])}-{fmt(b['t1'])}", "c"), P(voice, "c"),
                     P(R["scenes"][b["key"]], "c"), P("<br/>".join(audio), "c")])
    out.append(table(rows, [20 * mm, 17 * mm, 45 * mm, 62 * mm, 30 * mm]))
    out.append(P("I pezzi in grassetto sono i colpi: sottotitolo giallo e, se non ci sono numeri, un pop. "
                 "I sottotitoli in basso seguono la voce pezzo per pezzo, con i numeri in cifre.", "note"))
    out += [P("4. Indicazioni per ogni scena", "h3"), P("Sono nella colonna «Immagini e azione»; in più:")]
    out += bullets(R["indications"])
    out += [P("5. Montaggio", "h3")] + bullets(R["editing"])
    out += [P("6. Gancio e finale", "h3"), P(R["hook_final"])]
    cover = frame(R["video"], R["cover_s"], os.path.join(tmp, f"{R['id']}_cover.jpg"), 300)
    cap_txt = R["caption"].replace("\n", "<br/>")
    right = [P("<b>Caption (TikTok e Instagram)</b>", "c"), P(cap_txt, "c"), Spacer(1, 5),
             P(f"<b>Titolo YouTube Shorts:</b> {R['yt_title']}", "c"),
             P(f"<b>Hashtag:</b> {R['hashtags']} (5, tutti pertinenti)", "c"),
             P(f"<b>Copertina:</b> il fotogramma a {fmt(R['cover_s'])} s (a sinistra). {R['cover_why']}", "c"),
             Spacer(1, 3)] + [Paragraph(t, ST["c"], bulletText="•") for t in R["publish"]]
    out += [KeepTogether([P("7. Caption, titolo e hashtag", "h3"),
                          table([[Image(cover, width=40 * mm, height=40 * mm * 16 / 9), right]], [46 * mm, 128 * mm],
                                head=False, zebra=False)])]
    rows = [[hdr("Criterio"), hdr("Voto"), hdr("Perché")]]
    for k, v, why in R["ratings"]:
        rows.append([P(k, "c"), P(f"{fmt(v, 1 if v % 1 else 0)}/10", "cb"), P(why, "c")])
    out += [KeepTogether([P("8. Valutazione critica", "h3"), table(rows, [42 * mm, 18 * mm, 114 * mm])]),
            P("Cosa era debole e cosa ho cambiato prima della consegna", "h3")] + bullets(R["changed"])
    out += [P("Cosa resta debole (onestamente)", "h3")] + bullets(R["weak"])
    return out


def build(content_path):
    sp = importlib.util.spec_from_file_location("content", content_path)
    C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
    tmp = "/home/claude/v5/pdf_tmp"; os.makedirs(tmp, exist_ok=True)
    story = [P(C.TITLE, "h1"), P(C.SUBTITLE, "sub"), P("In breve", "h3")] + bullets(C.SUMMARY)
    rows = [[hdr("Criterio")] + [hdr(r["short"]) for r in C.REELS]]
    for i, (k, _, _) in enumerate(C.REELS[0]["ratings"]):
        rows.append([P(k, "c")] + [P(fmt(r["ratings"][i][1], 1 if r["ratings"][i][1] % 1 else 0), "c")
                                   for r in C.REELS])
    story += [P("Voti dopo le modifiche (1-10)", "h3"), table(rows, [70 * mm] + [40 * mm] * len(C.REELS)),
              Spacer(1, 4), P(C.HONEST)]
    if getattr(C, "NUMBERS", None):
        nr = C.NUMBERS["rows"]
        rows = [[hdr(x) for x in nr[0]]] + [[P(x, "c") for x in r] for r in nr[1:]]
        story += [P(C.NUMBERS["title"], "h3"), table(rows, [36 * mm, 26 * mm, 40 * mm, 36 * mm, 18 * mm])]
        story += [P(C.NUMBERS["note"], "p")]
    for R in C.REELS:
        story += [PageBreak()] + reel_section(R, tmp)

    def deco(canvas, doc):
        canvas.saveState()
        canvas.setFont("Pop", 7.5)
        canvas.setFillColor(colors.HexColor("#7a7396"))
        canvas.drawString(16 * mm, 9 * mm, C.FOOTER)
        canvas.drawRightString(A4[0] - 16 * mm, 9 * mm, f"pagina {doc.page}")
        canvas.restoreState()
    doc = SimpleDocTemplate(C.OUT, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=14 * mm,
                            bottomMargin=16 * mm, title=C.TITLE, author="Claude per Emmanuele")
    doc.build(story, onFirstPage=deco, onLaterPages=deco)
    print(C.OUT)


if __name__ == "__main__":
    build(sys.argv[1])
