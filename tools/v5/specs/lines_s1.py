"""«Lo sconosciuto nelle foto», serie 1 (dal 27/12/2026). Testi scritti con Gemini (R18/R19 in «03»): la sua versione
della puntata 1 (foto per foto, «Ventidue anni. Sempre lì.», «stavolta guarda dritto in camera») unita alla prima frase
e alla scatola della bibbia; «per quando non ci sarò più» al posto di «per il funerale» (suo consiglio: niente «morte» o
«funerale» a voce), indizio che si capisce nella puntata 12.
| = pezzo di sottotitolo, ^ = parola chiave evidenziata."""

# ^ at the start of a piece = key piece: its last word gets the red box (hf5.boxed)

# 26/12/2026 (Emmanuele): every episode ends with the same closing block, so people know the story goes on and follow
# the profile: a beat of silence after the cliffhanger (spec gap_after), then «Se vuoi sapere <domanda>, segui il profilo
# per la puntata <N+1>.» over the end card «CONTINUA / PUNTATA N+1 / + Segui il profilo» (outro_card.py, render5 cards).
# The number is spoken in words and shown as a digit (spec caps). Puntata 12 will need its own ending.
NUM_IT = {2: "due", 3: "tre", 4: "quattro", 5: "cinque", 6: "sei", 7: "sette", 8: "otto", 9: "nove", 10: "dieci",
          11: "undici", 12: "dodici"}


def outro(question, nxt):
    """(spoken line, caption line) of the closing block before puntata nxt"""
    return (f"Se vuoi sapere {question}, | ^segui il profilo | per la puntata {NUM_IT[nxt]}.",
            f"Se vuoi sapere {question}, | ^segui il profilo | per la puntata {nxt}.")


S1E01 = {
    "hook": "^In ogni foto della mia vita c'è lo stesso sconosciuto. | ^Guarda lo sfondo.",
    "t1": "Mia madre se n'è andata due giorni fa. | Ci ha lasciato una scatola di foto. | Sopra, di suo pugno: | "
          "^per quando non ci sarò più.",
    "t2": "Il battesimo: lui è sulla porta della chiesa. | La comunione: sotto l'albero. | Il diploma: oltre la strada. | "
          "La laurea: dietro una colonna. | ^Con una macchina fotografica.",
    "t3": "Ventidue anni. | Sempre lì. | ^E nessuno di noi l'ha mai notato.",
    "t4": "Poi mia cugina mi manda le foto della veglia di stasera.",
    "cta": "Lui è sulla porta. | Più vicino che mai. | ^E stavolta guarda dritto in camera.",
}


# Puntata 2 «Guarda me» (25/12/2026): content-engine (ECC) + brand-voice, critica di Gemini integrata
# (ep02_content_engine.md). Idea unica: lo sconosciuto non guarda la festa, guarda Luca; alla comunione la madre guarda lui.
S1E02 = {
    "hook": "Ho ingrandito trenta foto di famiglia. | In nessuna lo sconosciuto guarda la festa. | ^Guarda me.",
    "t1": "Battesimo: guarda me, in braccio a mia madre. | Diploma: guarda me, dall'altra parte della strada. | "
          "Laurea: l'obiettivo è puntato su di me. | ^Solo su di me.",
    "t2": "Poi la comunione. | Lui guarda me, come sempre. | Ma in questa foto qualcuno guarda lui. | ^Mia madre.",
    "t3": "Ventidue anni di foto. | Mai indicato, mai nominato. | ^Chi era, lei lo sapeva.",
    "t4": "Stanotte ho svegliato mio padre e gli ho messo le foto davanti.",
    "cta": "Le ha guardate una per una. | Poi è diventato bianco. | ^«Buttale.»",
}

# closing blocks (26/12/2026): the question is the one the cliffhanger leaves open
S1E01["outro"], _c1 = outro("chi è", 2)
S1E02["outro"], _c2 = outro("perché", 3)
CAPS_S1E01, CAPS_S1E02 = {"outro": _c1}, {"outro": _c2}

# 27/12/2026 (Emmanuele: «si deve capire che sono puntate, che sono collegate»): from puntata 2 on, the episode opens
# with a reminder of the previous one, in the TV form «Nella puntata precedente: <una riga>», read over the last
# picture of the previous episode in black and white (spec shots «recap»); the hook follows in colour.
def recap(text):
    return f"Nella puntata precedente: | {text}"


S1E02 = {"recap": recap("lo stesso sconosciuto | in tutte le mie foto."), **S1E02}


# 27/12/2026 20:28 (Emmanuele: «un mini riassunto iniziale lascialo, giusto per far capire a chi guarda»): the recap
# stays but shrinks to its one line, without the label «Nella puntata precedente» (the «PUNTATA N» badge already says
# it is a continuation): under 2.5 s on the last picture of the previous episode in black and white, then the hook in
# colour. Puntata 2 keeps its take, cut before «lo» (takes/s1e02/out_vivace/s1e02__recap_mini.wav).
def mini_recap(text):
    return text


S1E02["recap"] = mini_recap("Lo stesso sconosciuto | in tutte le mie foto.")


# 27/12/2026 sera: puntate 3-5 con lo schema «La storia perfetta» (contenuti/serie_nuova/storia_perfetta_pdf.py): mini
# riassunto senza etichetta sull'ultima immagine della puntata prima, gancio = conseguenza del cliffhanger precedente,
# una sola svolta, cliffhanger a schermo, chiusura fissa. Testi con content-engine + brand-voice (voce di Luca).
# Critica di Gemini (ask_gemini, 27/12 ~20:40): logica ok, ganci reggono, mini riassunto chiaro; il neo nella 5 è
# anticipato -> il cliffhanger della 5 diventa «gli stessi occhi» (il neo resta per la 6). Correzione alla bibbia: la
# foto che il padre strappa nella 3 è quella che Luca ricompone nella 4. «R.» si dice «Erre» (sottotitolo «R.»).
S1E03 = {
    "recap": mini_recap("Ho mostrato le foto a mio padre: | «Buttale.»"),
    "hook": "Non le ho buttate. | ^Allora lui ha strappato un'altra foto.",
    "t1": "Era nell'album di mia madre. | Ha buttato i pezzi nel cestino | ed è uscito sbattendo la porta. | "
          "^Lui sa chi è quell'uomo.",
    "t2": "Quella notte ho aperto il cassetto | che lei chiudeva a chiave. | Dentro, decine di lettere mai spedite. | "
          "Tutte per la stessa persona: | ^«Per Erre.»",
    "t3": "La calligrafia è la sua. | Ognuna finisce allo stesso modo: | ^«Mi manchi ogni giorno.»",
    "t4": "Poi trovo una data che conosco bene. | ^Il giorno in cui sono nato.",
    "cta": "C'è scritto: «Oggi è nato tuo…» | ^Il resto è cancellato.",
}
S1E03["outro"], _c3 = outro("chi è Erre", 4)
CAPS_S1E03 = {"t2": S1E03["t2"].replace("«Per Erre.»", "«Per R.»"), "outro": _c3.replace("Erre", "R.")}

S1E04 = {
    "recap": mini_recap("Una lettera di mia madre: | «Oggi è nato tuo…»"),
    "hook": "La foto che mio padre ha strappato | l'ho ripresa dal cestino | ^e l'ho ricomposta.",
    "t1": "Una ragazza di sedici anni | in un letto d'ospedale. | Ho pensato a un'amica di mia madre. | "
          "Poi ho visto il foulard rosso. | ^È lei.",
    "t2": "In braccio ha un neonato. | ^Non sono io. | La data sul bordo: | ^diciassette anni prima di me.",
    "t3": "Mia madre non mi ha mai parlato | di un altro bambino. | Mio padre l'ha strappata davanti a me. | "
          "^Quindi lui sapeva.",
    "t4": "Poi l'ho girata.",
    "cta": "Dietro, la sua calligrafia: | ^«Erre, tre giorni.»",
}
S1E04["outro"], _c4 = outro("dov'è adesso quel bambino", 5)
CAPS_S1E04 = {"cta": "Dietro, la sua calligrafia: | ^«R., tre giorni.»", "outro": _c4}

S1E05 = {
    "recap": mini_recap("Dietro la foto strappata: | «Erre, tre giorni.»"),
    "hook": "Nella foto del mio battesimo | lo sconosciuto non è un uomo. | ^È un ragazzino.",
    "t1": "Fino a ieri avevo un sospetto. | Quel «tuo» nella lettera di mia madre. | "
          "^Quell'uomo poteva essere il mio vero padre.",
    "t2": "Ho messo in fila le sue foto. | Battesimo: niente barba. | Comunione: la prima barba. | "
          "^Laurea: la barba grigia.",
    "t3": "Al mio battesimo ha diciassette anni, non di più. | ^Non può essere mio padre.",
    "t4": "Allora ho ingrandito il suo viso | fino alla grana della carta.",
    "cta": "L'ho messo accanto a una foto di mia madre. | ^Hanno gli stessi occhi.",
}
S1E05["outro"], _c5 = outro("come si chiama", 6)
CAPS_S1E05 = {"recap": "Dietro la foto strappata: | «R., tre giorni.»", "outro": _c5}

# 27/12/2026 20:51 (Emmanuele: «la puntata 2 è praticamente uguale alla prima… e vale anche per gli episodi futuri»):
# REGOLA FISSA: ogni puntata mostra solo immagini nuove e niente elenchi delle foto già viste; l'unica immagine ripresa
# è l'ultima della puntata prima, nel mini riassunto in bianco e nero. Nella 2 è stato tolto t1 (battesimo-diploma-
# laurea); nella 5 si toglie t2 (battesimo-comunione-laurea): dal sospetto si passa subito ai diciassette anni.
del S1E05["t2"]

# 27/12/2026 21:04 (Emmanuele: «il gancio non deve essere buono, deve essere perfetto»): ganci riscritti con la griglia
# (ferma lo scroll in 1,5 s, fatto concreto nella prima immagine + un pezzo che manca, conseguenza del cliffhanger, al
# massimo 12 parole, ultima parola = colpo) e messi alla prova con Gemini (ask_gemini 27/12 ~21:08): 3 = 9/10 (la sua
# variante «davanti a noi» non regge: in cucina ci sono solo Luca e il padre), 4 = 10/10, 5 = 9/10 e «già» è la sua
# correzione per arrivare a 10 (non l'ha rivotata). Voti di un'altra IA, non dati: decide la permanenza vera.
S1E03["hook"] = "Non le ho buttate. | Lui ha strappato una foto di mia madre. | ^Davanti a me."
S1E03["t1"] = "Ha buttato i pezzi nel cestino | ed è uscito sbattendo la porta. | ^Lui sa chi è quell'uomo."
S1E04["hook"] = "In braccio a mia madre c'è un neonato. | ^Non sono io."
S1E04["t1"] = "È la foto che mio padre ha strappato: | l'ho ripresa dal cestino e ricomposta. | ^Mia madre ha sedici anni."
S1E04["t2"] = "In un letto d'ospedale, con il suo foulard rosso. | La data sul bordo: | ^diciassette anni prima di me."
S1E05["hook"] = "Al mio battesimo, | ^lo sconosciuto ha già diciassette anni."
S1E05["t3"] = "Diciassette anni. | ^Non può essere mio padre."


# 28/12/2026 01:10 — puntate 6-8 (29/12). content-engine + brand-voice, prova del gancio (5 domande), tre giri con Gemini
# (ask_gemini). Da lui: la bugia del padre scoperta nella 7 e il peso del padre in questa fase; ganci definitivi 9/8/10,
# poi nella 7 «Mi guarda» → «Quest'uomo mi guarda» (voce che indica il viso a schermo; non rivotato). Scelte di logica:
# - 6: lui c'è anche nella foto del liceo (la 1 dice «in ogni foto»), ma nel riflesso della vetrina, accanto al furgone:
#   è così che il furgone è suo; il sito con la sua foto lo conferma.
# - 7: «Mio padre mi ha giurato che quel giorno era sola» (bugia scoperta: nella foto lei lo tiene stretto).
# - 8: le visite si leggono sul registro (non è l'infermiera a raccontare i fatti altrui); «non aveva fratelli» e non «non
#   aveva nipoti», perché nella 1 c'è una cugina (dalla parte del padre).
S1E06 = {
    "recap": mini_recap("L'uomo delle mie foto | ha gli occhi di mia madre."),
    "hook": "Il suo nome è in una mia foto da tredici anni. | ^Scritto al contrario.",
    "t1": "Il mio primo giorno di liceo. | È l'unica foto in cui non lo trovavo. | Era nel riflesso della vetrina, | "
          "^accanto al suo furgone.",
    "t2": "L'ho girata: | ^«Restauri Fabbri.»",
    "t3": "Sul sito c'è la foto del proprietario. | È lui. | La Erre delle lettere di mia madre: | ^Riccardo.",
    "t4": "Ventidue anni sullo sfondo, | ^e stava a venti minuti da casa mia.",
    "cta": "Ci sono andato subito. | Sulla porta c'è un cartello: | «Chiuso per lutto.» | Sotto, una foto. | ^È mia madre.",
}
S1E06["outro"], _c6 = outro("cosa fa quando mi vede", 7)
CAPS_S1E06 = {"t3": S1E06["t3"].replace("La Erre delle", "La R. delle"), "outro": _c6}

S1E07 = {
    "recap": mini_recap("Lo sconosciuto delle mie foto | ha chiuso per lutto: per mia madre."),
    "hook": "Quest'uomo mi guarda da ventidue anni. | Gli ho detto il suo nome, | ^ed è scappato.",
    "t1": "L'avevo aspettato tre ore | davanti al laboratorio. | ^Correndo ha perso il portafoglio.",
    "t2": "Dentro, qualche spicciolo, | una tessera scaduta | ^e una foto.",
    "t3": "È l'unica in cui non è sullo sfondo. | È seduto sul letto di mia madre, | in ospedale. | ^E lei lo tiene stretto.",
    "t4": "Dietro c'è scritto: «L'ultima volta.» | La data è il giorno | ^in cui lei se n'è andata.",
    "cta": "Mio padre mi ha giurato | ^che quel giorno era sola.",
}
S1E07["outro"], _c7 = outro("cosa mi nasconde", 8)
CAPS_S1E07 = {"outro": _c7}

S1E08 = {
    "recap": mini_recap("Mio padre mi ha giurato | che quel giorno lei era sola."),
    "hook": "Sul registro dell'ospedale c'è un nipote. | ^Mia madre non aveva fratelli.",
    "t1": "La firma è la sua: Riccardo. | Ogni giorno, per due mesi, | ^quando io ero al lavoro.",
    "t2": "L'infermiera dice che con lui rideva. | L'ultimo giorno mia madre l'ha salutato | ^e ha chiesto carta e penna.",
    "t3": "Ha scritto per un'ora. | Sulla busta: | ^«Per Luca. Dopo.»",
    "t4": "Luca sono io. | ^Quella lettera non l'ho mai vista.",
    "cta": "L'infermiera ha smesso di sorridere. | ^«L'ha già ritirata suo padre.»",
}
S1E08["outro"], _c8 = outro("cosa c'era scritto", 9)
CAPS_S1E08 = {"outro": _c8}

# 28/12/2026 01:45: riassunti della 7 e della 8 accorciati (3,3 e 3,0 s erano troppi: il gancio deve arrivare entro 2,5 s)
S1E07["recap"] = mini_recap("Lo sconosciuto delle mie foto | è in lutto per mia madre.")
S1E08["recap"] = mini_recap("Mio padre giura | che mia madre era sola.")

# 28/12/2026 01:45: lettura di un revisore esterno (ecc:marketing-agent, che non conosce la serie), quattro correzioni:
# - 6, gancio: «Il nome dello sconosciuto» (con «Il suo nome» il gancio stava in piedi solo grazie al riassunto);
# - 7, gancio: «L'ho chiamato per nome» (italiano più naturale di «Gli ho detto il suo nome»); t2 senza l'inventario;
# - 8, t1: «dell'uomo delle mie foto» (chi arriva qui non sa chi è Riccardo; il nome si legge sul registro).
S1E06["hook"] = "Il nome dello sconosciuto è in una mia foto da tredici anni. | ^Scritto al contrario."
S1E07["hook"] = "Quest'uomo mi guarda da ventidue anni. | L'ho chiamato per nome | ^ed è scappato."
S1E07["t2"] = "Dentro, quasi niente. | ^Solo una foto."
S1E08["t1"] = "La firma è dell'uomo delle mie foto. | Ogni giorno, per due mesi, | ^quando io ero al lavoro."


# 28/12/2026 11:00 — puntate 9-11 (30/12). content-engine + brand-voice, prova del gancio. Due giri con Gemini (il terzo non
# è arrivato: servizio sovraccarico) e un revisore esterno che non conosce la serie. Da Gemini: «fratello» a metà della 11 e
# non nel gancio. Dal revisore: pronomi chiari all'ascolto (mia madre, mio padre, Riccardo), «ce l'ho messo io» con «nelle tue
# foto», via «dietro la macchina» (sembra un'auto). Scelte di logica:
# - 9: paga «cosa c'era scritto» (chiusura della 8) con l'unica riga salvata; il padre toglie il resto dal fuoco (si vede
#   nella 11, si spiega nella 12); il nome urlato di notte = la lite del 2010, quando Luca aveva undici anni.
# - 10: le foto le teneva la madre e le annotava per Riccardo («E tu c'eri»); lui sa dove abita Luca: lo segue da sempre.
# - 11: la ninna nanna (melodia nostra) come gancio; «tre giorni» paga il retro della foto della 4, la parola cancellata paga
#   la lettera della 3. La parola «fratello» arriva qui per la prima volta, letta in controluce.
S1E09 = {
    "recap": mini_recap("L'ultimo giorno mia madre | mi ha scritto una lettera."),
    "hook": "Mio padre ha bruciato l'ultima lettera di mia madre. | ^Era per me.",
    "t1": "L'ho trovato davanti al camino. | Non si è nemmeno girato. | ^«Di quell'uomo non dovevi sapere.»",
    "t2": "L'uomo che c'è in tutte le mie foto: | Riccardo. | Quel nome lo conoscevo già. | A undici anni, di notte, | "
          "^mio padre lo urlava a mia madre.",
    "t3": "Poi mio padre è uscito. | Nella cenere è rimasto un pezzo di carta. | ^Si legge ancora qualcosa.",
    "cta": "La calligrafia di mia madre: | ^«Quell'uomo, nelle tue foto, ce l'ho messo io.»",
}
S1E09["outro"], _c9 = outro("perché", 10)
CAPS_S1E09 = {"outro": _c9}

S1E10 = {
    "recap": mini_recap("Lo sconosciuto delle mie foto | ce l'ha messo mia madre."),
    "hook": "Qualcuno mi fotografa da quando sono nato. | ^Stamattina le foto erano sul mio zerbino.",
    "t1": "Ventisette foto, una all'anno. | L'asilo. | La prima bicicletta. | Stavolta lo sconosciuto non c'è: | ^le ha scattate lui.",
    "t2": "Le ho girate. | Dietro ognuna c'è la calligrafia di mia madre: | «Sei anni. Oggi ha nuotato da solo. | ^E tu c'eri.»",
    "t3": "Ogni anno lui scattava | ^e mia madre scriveva.",
    "cta": "Dietro l'ultima, però, ha scritto lui: | «Domani all'alba, al pontile. | ^Ti dico chi sono.»",
}
S1E10["outro"], _c10 = outro("chi è", 11)
CAPS_S1E10 = {"outro": _c10}

S1E11 = {
    "recap": mini_recap("«Domani all'alba, al pontile. | Ti dico chi sono.»"),
    "hook": "Lo sconosciuto delle mie foto | ^canta la ninna nanna di mia madre.",
    "t1": "Mia madre la cantava a lui, appena nato. | Per tre giorni. | ^Poi gliel'hanno portato via.",
    "t2": "Il giorno in cui sono nato gli ha scritto una lettera. | Una parola è cancellata. | In controluce si legge: | "
          "^«Oggi è nato tuo fratello.»",
    "t3": "Mio padre non doveva saperlo. | Così lei ha chiesto a Riccardo una cosa sola: | esserci nei giorni importanti. | ^Da lontano.",
    "cta": "Poi sento dei passi. | È mio padre. | ^In mano ha la lettera bruciata.",
}
S1E11["outro"], _c11 = outro("cosa c'è scritto", 12)
CAPS_S1E11 = {"outro": _c11}


# 28/12/2026 11:50 — voti di Gemini sui ganci definitivi: 9 = 9/10, 10 = 9/10, 11 = 8/10, 12 = 10/10 (pareri di un'altra IA,
# non dati). La 11 è riscritta: il fatto che non torna diventa esplicito («solo a me» / «anche a lui»).
S1E11["hook"] = "Lo sconosciuto canta la ninna nanna | ^che mia madre cantava solo a me."
S1E11["t1"] = "Mia madre la cantava anche a lui, appena nato. | Per tre giorni. | ^Poi gliel'hanno portato via."

# Puntata 12, l'ultima (31/12 13:00). Paga: cosa c'è scritto nella lettera (11), la scatola «per quando non ci sarò più» (1, si
# legge sul coperchio nel gancio), l'uomo sempre sulle porte (1-2: «Dovevo farti entrare»), lo sfondo (1: «Guarda lo sfondo»).
# Revisore esterno: «dove c'è lui» (parlato), «si è bruciato per salvare la lettera», chiusura senza «puntata uno» (confonde),
# un secondo di silenzio sulla foto prima della chiusura.
S1E12 = {
    "recap": mini_recap("Mio padre è al pontile | con la lettera bruciata."),
    "hook": "Mia madre mi ha lasciato un fratello | ^in una scatola di foto.",
    "t1": "Nella lettera c'è scritto: | «Nella scatola ho messo | solo le foto dove c'è lui. | ^Sapevo che lo avresti trovato.»",
    "t2": "Mio padre ha una mano fasciata. | Si è bruciato | ^per salvare la lettera.",
    "t3": "Poi ha guardato Riccardo. | Gli ha detto una cosa sola: | ^«Dovevo farti entrare.»",
    "t4": "Ho messo l'autoscatto. | Riccardo è andato di lato, come sempre. | Mio padre l'ha preso per un braccio | "
          "^e l'ha messo in mezzo.",
    "cta": "È la prima foto della mia vita | in cui mio fratello | ^non è sullo sfondo.",
    "outro": "La prossima storia comincia tra poco. | ^Segui il profilo | per non perderla.",
}
CAPS_S1E12 = {}
