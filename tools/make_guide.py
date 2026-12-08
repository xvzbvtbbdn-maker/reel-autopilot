"""Builds the Italian setup guide (PDF) for Emmanuele."""
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

GF = "/usr/share/fonts/truetype/google-fonts/"
pdfmetrics.registerFont(TTFont("Pop", GF + "Poppins-Regular.ttf"))
pdfmetrics.registerFont(TTFont("PopM", GF + "Poppins-Medium.ttf"))
pdfmetrics.registerFont(TTFont("PopB", GF + "Poppins-Bold.ttf"))
pdfmetrics.registerFont(TTFont("PopI", GF + "Poppins-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Mono", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))
pdfmetrics.registerFontFamily("Pop", normal="Pop", bold="PopB", italic="PopI", boldItalic="PopB")

PURPLE = colors.HexColor("#4B2A8F")
LAV = colors.HexColor("#EFE9FB")
GOLDBG = colors.HexColor("#FFF6DB")
REDBG = colors.HexColor("#FDECEC")
GREY = colors.HexColor("#555555")

body = ParagraphStyle("body", fontName="Pop", fontSize=11, leading=15.5, alignment=TA_LEFT, spaceAfter=3)
small = ParagraphStyle("small", parent=body, fontSize=10, leading=13.5, textColor=GREY)
title = ParagraphStyle("title", fontName="PopB", fontSize=21, leading=26, textColor=PURPLE, spaceAfter=2)
sub = ParagraphStyle("sub", fontName="Pop", fontSize=11, leading=15, textColor=GREY, spaceAfter=10)
h2 = ParagraphStyle("h2", fontName="PopB", fontSize=14.5, leading=19, textColor=PURPLE, spaceBefore=12, spaceAfter=4)
step = ParagraphStyle("step", parent=body, leftIndent=20, firstLineIndent=-20, spaceAfter=4)
mono = ParagraphStyle("mono", fontName="Mono", fontSize=9.5, leading=13.5, textColor=colors.black)
boxp = ParagraphStyle("boxp", parent=body, spaceAfter=2)


def P(text, style=body):
    return Paragraph(text, style)


def box(paragraphs, bg, border=None):
    t = Table([[paragraphs]], colWidths=[174 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.8, border or bg),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def code(text):
    return box([Paragraph(escape(text), mono)], colors.HexColor("#F3F3F3"), colors.HexColor("#DDDDDD"))


def steps(items):
    out = []
    for i, it in enumerate(items, 1):
        if isinstance(it, tuple):
            out.append(KeepTogether([P(f"<b>{i}.</b>  {it[0]}", step), it[1], Spacer(1, 3)]))
        else:
            out.append(P(f"<b>{i}.</b>  {it}", step))
    return out


def bullets(items, style=boxp):
    return [Paragraph(f"•  {t}", ParagraphStyle("b", parent=style, leftIndent=12, firstLineIndent=-12))
            for t in items]


S = []
S += [P("Reel in automatico: guida di configurazione", title),
      P("Test d'istinto · si fa una volta sola · circa un'ora, meglio dal Mac", sub)]

S.append(box([P("<b>Come funzionerà</b>", boxp)] + bullets([
    "Ogni mattina preparo il reel e lo metto in coda per le 18:30. Ti mando come sempre video, copertina e testo.",
    "Alle 18:30 il reel esce da solo su <b>YouTube Shorts</b> e <b>Instagram Reels</b>. Se uno non ti convince, "
    "scrivimi «stop» prima di quell'ora e non esce.",
    "Due volte al giorno il sistema salva i numeri di ogni reel (visualizzazioni, tempo medio di visione, "
    "condivisioni, salvataggi). Io li leggo ogni mattina prima di fare il reel nuovo.",
    "<b>TikTok</b> lo carichi tu dal telefono, con il file e il testo che ti mando: TikTok permette di pubblicare "
    "in pubblico solo alle app che ha approvato.",
]), LAV))
S.append(Spacer(1, 6))
S.append(box([P("<b>Regole d'oro</b>", boxp)] + bullets([
    "Le chiavi <b>non vanno mai incollate in chat</b>: solo nei «Secrets» di GitHub (parte 4). Lì nessuno le vede, "
    "nemmeno io.",
    "Le password le scrivi solo tu, nelle pagine ufficiali di GitHub, Google e Meta.",
    "È tutto gratis. Se una pagina ti chiede una carta di credito, fermati e scrivimi.",
]), REDBG))

# Parte 1
S.append(P("Parte 1 · GitHub (10 minuti) — da fare per prima", h2))
S += steps([
    "Vai su <b>github.com</b> e crea un account gratuito (<i>Sign up</i>). Il progetto sarà pubblico: se vuoi restare "
    "anonimo, scegli un nome utente senza il tuo nome (per esempio <i>testdistinto-lab</i>).",
    "In alto a destra premi <b>+</b> › <b>New repository</b>.",
    "Repository name: <b>reel-autopilot</b> · visibilità <b>Public</b> · spunta <b>Add a README file</b> · premi "
    "<b>Create repository</b>.",
    "Mandami in chat il link del progetto (per esempio github.com/testdistinto-lab/reel-autopilot). Lo collego a "
    "Claude e ci carico il codice; se serve un tuo permesso, ti dico esattamente cosa premere.",
])
S.append(P("Perché pubblico: Instagram vuole prendere il video da un indirizzo pubblico, e per i progetti pubblici "
           "GitHub fa girare gli automatismi gratis e senza limiti. Le chiavi restano segrete anche in un progetto "
           "pubblico.", small))

# Parte 2
S.append(P("Parte 2 · YouTube (20 minuti)", h2))
S += steps([
    "Vai su <b>console.cloud.google.com</b> ed entra con l'account Google del canale. In alto apri il selettore dei "
    "progetti › <b>Nuovo progetto</b> › nome <b>reel-autopilot</b> › <b>Crea</b>.",
    "Menu › <b>API e servizi</b> › <b>Libreria</b>: cerca <b>YouTube Data API v3</b> › <b>Abilita</b>. Torna alla "
    "Libreria, cerca <b>YouTube Analytics API</b> › <b>Abilita</b>.",
    "Menu › <b>Google Auth Platform</b> (può chiamarsi «Schermata consenso OAuth») › <b>Inizia</b>: nome app "
    "<b>Reel Autopilot</b>, la tua email, pubblico <b>Esterno</b>, accetta e crea.",
    "Sezione <b>Pubblico</b> (Audience) › <b>Pubblica app</b> › conferma. Deve risultare <b>In produzione</b>: se "
    "resta «In test», la chiave di YouTube scade dopo 7 giorni.",
    ("Sezione <b>Client</b> › <b>Crea client</b> › tipo <b>Applicazione web</b> › in <b>URI di reindirizzamento "
     "autorizzati</b> aggiungi questo indirizzo, poi <b>Crea</b>. Tieni aperta la finestra con <b>ID client</b> e "
     "<b>Client secret</b>.", code("https://developers.google.com/oauthplayground")),
    "Apri <b>developers.google.com/oauthplayground</b> › ingranaggio in alto a destra › spunta <b>Use your own "
    "OAuth credentials</b> › incolla ID client e Client secret › chiudi l'ingranaggio.",
    ("A sinistra, nella casella <b>Input your own scopes</b>, incolla questa riga e premi <b>Authorize APIs</b>:",
     code("https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly "
          "https://www.googleapis.com/auth/yt-analytics.readonly")),
    "Scegli l'account del canale. Google scriverà che <b>non ha verificato l'app</b>: è normale, l'app è tua. Premi "
    "<b>Avanzate</b> › <b>Vai a Reel Autopilot</b> e consenti tutto.",
    "Premi <b>Exchange authorization code for tokens</b> e copia il <b>Refresh token</b>. Controllo: se nella risposta "
    "c'è la riga <b>refresh_token_expires_in</b>, Google considera l'app ancora «in test» (il cambio può richiedere "
    "qualche ora): aspetta e rifai i punti 7-9.",
])

# Parte 3
S.append(P("Parte 3 · Instagram (15 minuti)", h2))
S.append(P("Serve un Instagram <b>professionale</b> (Creator o Business) e <b>pubblico</b>.", body))
S += steps([
    "Vai su <b>developers.facebook.com</b>, entra con Facebook (se non hai un account, crealo) e registrati come "
    "sviluppatore: è gratis.",
    "<b>Le mie app</b> › <b>Crea app</b> › nome <b>Reel Autopilot</b> › caso d'uso <b>Gestisci messaggi e contenuti su "
    "Instagram</b> (in inglese: <i>Manage messaging &amp; content on Instagram</i>). Se chiede un portfolio aziendale, "
    "scegli di non collegarne nessuno.",
    "Nel caso d'uso apri <b>Autorizzazioni</b> (Permissions) e aggiungi <b>instagram_business_content_publish</b> e "
    "<b>instagram_business_manage_insights</b>.",
    "Apri <b>Configurazione API con login di Instagram</b> (API setup with Instagram login) › <b>Genera token di "
    "accesso</b> › <b>Aggiungi account</b> › entra con l'Instagram della pagina › autorizza › copia il <b>token</b>.",
])
S.append(P("Se al punto 4 Meta dà un errore di ruolo (per esempio <i>Insufficient developer role</i>): <b>Ruoli "
           "dell'app</b> › <b>Ruoli</b> › <b>Aggiungi persone</b> › <b>Tester di Instagram</b> › il nome della pagina. "
           "Poi, dal computer, su instagram.com › <b>Impostazioni</b> › <b>App e siti web</b> (Apps and websites) › "
           "<b>Inviti come tester</b> (Tester invites) › <b>Accetta</b>, e rifai il punto 4.", small))

# Parte 4
part4 = [P("Parte 4 · Le chiavi su GitHub (5 minuti)", h2),
         P("Nel progetto su GitHub: <b>Settings</b> › <b>Secrets and variables</b> › <b>Actions</b> › <b>New "
           "repository secret</b>. Creane 5, con questi nomi esatti:", body)]
rows = [["Nome", "Cosa incolli"],
        ["YT_CLIENT_ID", "l'ID client (parte 2, punto 5)"],
        ["YT_CLIENT_SECRET", "il Client secret (parte 2, punto 5)"],
        ["YT_REFRESH_TOKEN", "il Refresh token (parte 2, punto 9)"],
        ["IG_TOKEN", "il token di Instagram (parte 3, punto 4)"],
        ["STATE_KEY", "una frase lunga inventata da te, almeno 30 caratteri. Serve al sistema per custodire il token "
                      "di Instagram quando lo rinnova da solo; non devi ricordarla"]]
t = Table([[Paragraph(f"<b>{a}</b>" if i == 0 else escape(a), mono if (i and j == 0) else body)
            for j, a in enumerate(r)] for i, r in enumerate(rows)], colWidths=[48 * mm, 126 * mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), LAV), ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
S.append(KeepTogether(part4 + [t]))

# Parte 5-6
S.append(P("Parte 5 · La cartella dei video (2 minuti) — quando ti scrivo che il codice è caricato", h2))
S.append(P("Nel progetto: <b>Settings</b> › <b>Pages</b> › <b>Build and deployment</b> › Source <b>Deploy from a "
           "branch</b> › Branch <b>media</b>, cartella <b>/ (root)</b> › <b>Save</b>.", body))
S.append(P("Parte 6 · La prova", h2))
S.append(P("Scrivimi «fatto». Lancio il <b>Controllo collegamenti</b>: legge il nome del canale e dell'account "
           "Instagram senza pubblicare niente. Se è tutto a posto, il primo reel esce alle 18:30 e controlliamo "
           "insieme che sia uscito bene.", body))
S.append(Spacer(1, 6))
S.append(box([P("<b>Dove vedi i numeri</b>", boxp),
              P("Nel progetto su GitHub, cartella <b>stats</b>: una tabella con tutti i reel (visualizzazioni, "
                "visione media, % del video visto, like, commenti, condivisioni, salvataggi). Si apre anche dal "
                "telefono. Se qualcosa non va, mandami uno screenshot senza chiavi visibili.", boxp)], GOLDBG))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Pop", 8.5)
    canvas.setFillColor(GREY)
    canvas.drawString(18 * mm, 10 * mm, "Reel autopilot · Test d'istinto · dicembre 2026")
    canvas.drawRightString(192 * mm, 10 * mm, f"pagina {doc.page}")
    canvas.restoreState()


out = "/home/claude/contenuti/guida_reel_automatici.pdf"
doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                        bottomMargin=18 * mm, title="Reel in automatico: guida di configurazione",
                        author="Claude per Emmanuele")
doc.build(S, onFirstPage=footer, onLaterPages=footer)
print(out)
