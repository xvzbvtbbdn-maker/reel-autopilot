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


GREENBG = colors.HexColor("#E8F6EC")
REPO = "https://github.com/xvzbvtbbdn-maker/reel-autopilot"
SITE = "https://xvzbvtbbdn-maker.github.io/reel-autopilot/"


def check(text):
    """What Emmanuele must see on screen before moving on."""
    return box([P(f"<b>Controllo:</b> {text}", boxp)], GREENBG)


def linkbox(pairs):
    """Label + link on separate lines, so each link can be copied on its own."""
    flow = []
    for label, url in pairs:
        flow += [P(label, small), Paragraph(escape(url), mono), Spacer(1, 3)]
    return box(flow, colors.HexColor("#F3F3F3"), colors.HexColor("#DDDDDD"))


def part(title_text):
    return P(title_text, h2)


S = []
S += [P("Reel in automatico: guida passo passo", title),
      P("Test d'istinto · versione 2 (8 dicembre 2026) · dal Mac · circa 45 minuti", sub)]

S.append(box([P("<b>Come si usa</b>", boxp)] + bullets([
    "Fai le parti <b>nell'ordine</b>. Alla fine di ogni parte c'è un riquadro verde <b>Controllo</b>: se sullo "
    "schermo non vedi quello che dice, fermati e mandami una foto.",
    "Le parole in <b>grassetto</b> sono le scritte da cercare sullo schermo. Tra parentesi, in corsivo, c'è la "
    "scritta inglese, se la pagina è in inglese.",
    "Le chiavi <b>non vanno mai incollate in chat</b>: solo nei «Secrets» di GitHub (parte 7). Le password le "
    "scrivi solo tu.",
    "È tutto gratis. Se una pagina chiede una carta di credito, fermati e scrivimi.",
]), LAV))

# Parte 1
S.append(part("Parte 1 · GitHub: fatta"))
S.append(P(f"Il progetto <b>{REPO.replace('https://', '')}</b> esiste e il codice è caricato: non devi fare "
           "altro.", body))

# Parte 2
S.append(part("Parte 2 · GitHub Pages, la cartella pubblica (2 minuti)"))
S.append(P("Serve sia a Instagram, che prende i video da qui, sia a Google, che vuole vedere un sito con "
           "l'informativa sulla privacy (già pronta).", small))
S += steps([
    f"Apri <b>{REPO.replace('https://', '')}</b> e premi <b>Settings</b> (in alto, icona a ingranaggio).",
    "Nella colonna a sinistra premi <b>Pages</b>.",
    "Sotto <b>Build and deployment</b>, alla voce <b>Source</b>, scegli <b>Deploy from a branch</b>.",
    "Alla voce <b>Branch</b> ci sono due menu: nel primo (dice <i>None</i>) scegli <b>media</b>, nel secondo lascia "
    "<b>/ (root)</b>. Poi premi <b>Save</b>, il tasto accanto ai due menu.",
])
S.append(check(f"dopo 1-2 minuti ricarica la pagina: in alto compare <i>Your site is live at {SITE}</i>. "
               "Aprilo: vedi una pagina bianca con il titolo <b>Reel Autopilot</b>."))

# Parte 3
S.append(part("Parte 3 · Google: progetto e API (5 minuti)"))
S += steps([
    "Vai su <b>console.cloud.google.com</b> con l'account Google <b>del canale YouTube</b> (controlla la foto in "
    "alto a destra).",
    "In alto a sinistra, accanto a «Google Cloud», deve esserci il progetto <b>reel-autopilot</b>. Se non c'è: "
    "premi il nome del progetto › <b>Nuovo progetto</b> › nome <b>reel-autopilot</b> › <b>Crea</b>, poi "
    "selezionalo.",
    "Nella barra di ricerca in alto scrivi <b>YouTube Data API v3</b>, apri il risultato e premi <b>Abilita</b>. "
    "Se c'è scritto <b>Gestisci</b>, è già abilitata.",
    "Fai lo stesso con <b>YouTube Analytics API</b>.",
])
S.append(check("menu (le tre righe in alto a sinistra) › <b>API e servizi</b> › <b>API e servizi abilitati</b>: "
               "nell'elenco ci sono "
               "<b>YouTube Data API v3</b> e <b>YouTube Analytics API</b>."))

# Parte 4
S.append(part("Parte 4 · Google: rendere l'app permanente (5 minuti)"))
S.append(P("Finché l'app è «in test», la chiave di YouTube scade ogni 7 giorni. Per pubblicarla Google vuole "
           "prima tre link nella pagina Branding.", small))
S += steps([
    "Apri <b>Google Auth Platform</b> (scrivilo nella barra di ricerca in alto). Se vedi <b>Inizia</b>: nome app <b>Reel Autopilot</b>, la tua email, "
    "pubblico <b>Esterno</b>, di nuovo la tua email come contatto, spunta l'accordo › <b>Crea</b>.",
    ("A sinistra <b>Branding</b>. Nella sezione del dominio dell'app (<i>App domain</i>) incolla un link per "
     "casella:", linkbox([("Home page dell'applicazione", SITE),
                          ("Norme sulla privacy", SITE + "privacy.html"),
                          ("Termini di servizio", SITE + "terms.html")])),
    ("Sezione <b>Domini autorizzati</b> (<i>Authorized domains</i>) › <b>Aggiungi dominio</b> › scrivi:",
     code("xvzbvtbbdn-maker.github.io")),
    "Controlla che nei contatti dello sviluppatore ci sia la tua email. Il <b>logo lascialo vuoto</b>. In fondo "
    "premi <b>Salva</b>.",
    "A sinistra <b>Pubblico</b> › <b>Pubblica app</b> › <b>Conferma</b>.",
])
S.append(check("sotto <b>Stato di pubblicazione</b> c'è scritto <b>In produzione</b>. Se il tasto «Pubblica app» "
               "resta grigio, mandami una foto della pagina Branding."))

# Parte 5
S.append(part("Parte 5 · Google: le tre chiavi di YouTube (10 minuti)"))
S += steps([
    "Google Auth Platform › <b>Client</b> › <b>Crea client</b>. Tipo di applicazione: <b>Applicazione web</b>. "
    "Nome: <b>Reel Autopilot</b>.",
    ("In <b>URI di reindirizzamento autorizzati</b> premi <b>Aggiungi URI</b>, incolla questo indirizzo e premi "
     "<b>Crea</b>:", code("https://developers.google.com/oauthplayground")),
    "Si apre una finestra con <b>ID client</b> e <b>Client secret</b>. <b>Attenzione</b>: il Client secret si vede "
    "solo adesso. Prima di chiudere premi <b>Scarica JSON</b>, oppure copia i due valori in una nota del Mac.",
    "Apri <b>developers.google.com/oauthplayground</b>. In alto a destra premi l'<b>ingranaggio</b> › spunta "
    "<b>Use your own OAuth credentials</b> › incolla l'ID in <b>OAuth Client ID</b> e il secret in <b>OAuth Client "
    "secret</b> › <b>Close</b>.",
    "Nell'elenco a sinistra (<i>Step 1</i>) apri <b>YouTube Data API v3</b> e spunta le righe che finiscono con "
    "<b>youtube.readonly</b> e <b>youtube.upload</b>. Poi apri <b>YouTube Analytics API v2</b> e spunta quella che "
    "finisce con <b>yt-analytics.readonly</b>. Premi <b>Authorize APIs</b>.",
    "Scegli l'account. Se il canale ha un nome suo (account brand), scegli <b>il canale</b>, non il tuo nome.",
    "Google scrive <i>Google non ha verificato questa app</i>: è normale, l'app è tua. Premi <b>Avanzate</b> › "
    "<b>Vai a Reel Autopilot</b>, spunta tutte le autorizzazioni › <b>Continua</b>.",
    "Tornato su Playground (<i>Step 2</i>) premi <b>Exchange authorization code for tokens</b> e copia il "
    "<b>Refresh token</b> (di solito inizia con 1//).",
])
S.append(check("nella risposta a destra <b>non</b> deve esserci la riga <b>refresh_token_expires_in</b>. Se c'è, "
               "l'app è ancora «in test»: rifai la parte 4, aspetta un'ora e rifai i punti 5-8. Tieni da parte "
               "ID client, Client secret e Refresh token: servono nella parte 7."))
S.append(P("Se nell'elenco non trovi le tre righe: scrivile nella casella <i>Input your own scopes</i> "
           "separate da uno spazio (youtube.upload, youtube.readonly, yt-analytics.readonly, ciascuna preceduta da "
           "https://www.googleapis.com/auth/).", small))

# Parte 6
S.append(part("Parte 6 · Instagram (15 minuti)"))
S.append(P("Prima, dal telefono: l'Instagram della pagina deve essere <b>professionale</b> (Creator o Business) e "
           "<b>pubblico</b>.", body))
S += steps([
    "Vai su <b>developers.facebook.com</b> ed entra con Facebook. Se è la prima volta, registrati come "
    "sviluppatore (<i>Get Started</i>): è gratis.",
    "<b>Le mie app</b> (<i>My Apps</i>) › <b>Crea app</b> (<i>Create app</i>). Nome <b>Reel Autopilot</b>, la tua "
    "email › <b>Avanti</b>.",
    "Caso d'uso: <b>Gestisci messaggi e contenuti su Instagram</b> (<i>Manage messaging &amp; content on "
    "Instagram</i>) › <b>Avanti</b>. Portfolio aziendale: scegli di <b>non collegarne nessuno</b>. Vai avanti fino a "
    "<b>Crea app</b> (la password di Facebook la scrivi tu).",
    "Nella pagina dell'app, a sinistra: <b>Casi d'uso</b> (<i>Use cases</i>) › accanto al caso d'uso di Instagram "
    "premi <b>Personalizza</b> (<i>Customize</i>).",
    "A sinistra <b>Autorizzazioni e funzionalità</b> (<i>Permissions and features</i>): premi <b>Aggiungi</b> "
    "(<i>Add</i>) accanto a <b>instagram_business_content_publish</b> e accanto a "
    "<b>instagram_business_manage_insights</b>.",
    "A sinistra <b>Configurazione API con login di Instagram</b> (<i>API setup with Instagram login</i>) › sezione "
    "<b>Genera token di accesso</b> (<i>Generate access tokens</i>) › <b>Aggiungi account</b> (<i>Add account</i>) › "
    "entra con l'Instagram <b>della pagina</b> › autorizza › <b>Salva</b>.",
    "Accanto all'account compare <b>Genera token</b> (<i>Generate token</i>): premilo, rientra se lo chiede e "
    "copia il token (una stringa lunga).",
])
S.append(check("nella sezione dei token c'è il nome utente della pagina, e hai copiato il token intero."))
S.append(P("Se al punto 6 Meta dà un errore di ruolo (<i>Insufficient developer role</i>): <b>Ruoli dell'app</b> › "
           "<b>Ruoli</b> › <b>Aggiungi persone</b> › <b>Tester di Instagram</b> › nome della pagina. Poi su "
           "instagram.com › <b>Impostazioni</b> › <b>App e siti web</b> › <b>Inviti come tester</b> › <b>Accetta</b>, "
           "e rifai il punto 6. Se il menu di Meta è diverso da questo, mandami una foto.", small))

# Parte 7
part7 = [part("Parte 7 · Le chiavi su GitHub (5 minuti)"),
         P(f"Apri <b>{REPO.replace('https://', '')}</b> › <b>Settings</b> › a sinistra <b>Secrets and "
           "variables</b> › <b>Actions</b> › tasto verde <b>New repository secret</b>. In <b>Name</b> scrivi il nome "
           "esatto, in <b>Secret</b> incolla il valore, poi <b>Add secret</b>. Ripeti 5 volte:", body)]
rows = [["Name", "Secret (cosa incolli)"],
        ["YT_CLIENT_ID", "l'ID client (parte 5, punto 3)"],
        ["YT_CLIENT_SECRET", "il Client secret (parte 5, punto 3)"],
        ["YT_REFRESH_TOKEN", "il Refresh token (parte 5, punto 8)"],
        ["IG_TOKEN", "il token di Instagram (parte 6, punto 7)"],
        ["STATE_KEY", "una frase lunga inventata da te, almeno 30 caratteri. Serve al sistema per custodire il "
                      "token di Instagram quando lo rinnova; non devi ricordarla"]]
t = Table([[Paragraph(f"<b>{a}</b>" if i == 0 else escape(a), mono if (i and j == 0) else body)
            for j, a in enumerate(r)] for i, r in enumerate(rows)], colWidths=[48 * mm, 126 * mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), LAV), ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
S.append(KeepTogether(part7 + [t, Spacer(1, 4),
                               check("sotto <b>Repository secrets</b> ci sono i 5 nomi. I valori non si vedono più: "
                                     "è normale. Poi puoi cancellare la nota o il file JSON con le chiavi.")]))

# Parte 8
S.append(part("Parte 8 · La prova"))
S.append(P("Scrivimi «fatto». Lancio il <b>Controllo collegamenti</b>: legge il nome del canale, l'account Instagram "
           "e la cartella dei video, senza pubblicare niente. Se è tutto a posto, da lì i reel escono da soli alle "
           "18:30.", body))
S.append(Spacer(1, 6))
S.append(box([P("<b>Dove vedi i numeri</b>", boxp),
              P("Nel progetto su GitHub, cartella <b>stats</b>: una tabella con tutti i reel (visualizzazioni, "
                "visione media, % del video visto, like, commenti, condivisioni, salvataggi). Si apre anche dal "
                "telefono.", boxp)], GOLDBG))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Pop", 8.5)
    canvas.setFillColor(GREY)
    canvas.drawString(18 * mm, 10 * mm, "Reel autopilot · Test d'istinto · dicembre 2026")
    canvas.drawRightString(192 * mm, 10 * mm, f"pagina {doc.page}")
    canvas.restoreState()


out = "/home/claude/contenuti/guida_reel_automatici_v2.pdf"
doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                        bottomMargin=18 * mm, title="Reel in automatico: guida passo passo (v2)",
                        author="Claude per Emmanuele")
doc.build(S, onFirstPage=footer, onLaterPages=footer)
print(out)
