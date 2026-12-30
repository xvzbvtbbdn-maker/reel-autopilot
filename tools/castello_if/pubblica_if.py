"""Testi e coda YouTube di «Il prigioniero del Castello d'If» (nove puntate, 1-3/1/2027). TikTok e Instagram passano da
Buffer; YouTube da reel-autopilot. content-engine: un fatto concreto per piattaforma, niente copie; la domanda al pubblico
(formato deciso da Emmanuele con Gemini, 30/12) sta qui e non a voce."""
import json
import subprocess
import sys

TAGS = ["ilcontedimontecristo", "booktokitalia", "classici", "storie", "mistero"]
HT = " ".join("#" + t for t in TAGS)
SERIE = "Il prigioniero del Castello d'If"
CREDITO = "Liberamente ispirata a «Il conte di Montecristo» di Alexandre Dumas."
IA = "Voce e immagini create con l'IA."
EP = {
    1: dict(id="if01_nozze", at="2027-01-01T13:00:00+01:00",
            tt="Il giorno del mio matrimonio tre gendarmi sono venuti a prendermi. Nessuno mi ha detto perché. ⚓",
            ig=["Marsiglia, 1815. Ho diciannove anni, una nave da comandare e una sposa che si chiama Mercédès.",
                "In fondo al cortile due invitati parlano piano e guardano me. Un minuto dopo si spalanca la porta."],
            q="Tra il contabile e il pescatore, tu di chi non ti fideresti?",
            yt="Mi arrestano il giorno del mio matrimonio · Puntata 1",
            ytd="Marsiglia, 1815. Ho diciannove anni, sto sposando Mercédès e da ieri sono capitano. Poi entrano tre gendarmi e mi "
                "portano via dalla festa. Nessuno mi dice chi mi accusa."),
    2: dict(id="if02_buio", at="2027-01-01T18:30:00+01:00",
            tt="Quattordici anni in cella senza sapere perché. Poi, una notte, ho sentito un colpo dentro il muro. 🧱",
            ig=["Ho contato i giorni con una pietra sul muro. Poi i mesi, poi gli anni. Poi ho smesso.",
                "Una notte dalla crepa è sceso un filo di polvere: una pietra si era mossa, e non ero stato io."],
            q="Dall'altra parte può esserci chiunque. Tu busseresti?",
            yt="Dopo quattordici anni di cella, una pietra si muove · Puntata 2",
            ytd="Sono chiuso nel Castello d'If da quattordici anni e nessuno mi ha detto perché. Ho smesso di contare i giorni e di "
                "sperare. Poi, una notte, appoggio la mano al muro e sento un colpo."),
    3: dict(id="if03_muro", at="2027-01-01T23:30:00+01:00",
            tt="Ho scavato con un cucchiaio di stagno. Dal buio è uscita una mano, poi un vecchio con la barba bianca. 🕯️",
            ig=["Per settimane ho scavato con un cucchiaio, nascondendo la polvere sotto la paglia.",
                "Dietro la pietra c'era un vecchio che le guardie chiamano il prete pazzo. Gli ho raccontato la mia festa di nozze, "
                "e lui è rimasto zitto a lungo."],
            q="Ha scritto un libro su due camicie, con una penna fatta da un osso. Tu gli avresti creduto?",
            yt="Busso al muro della mia cella, e qualcuno risponde · Puntata 3",
            ytd="Scavo con un cucchiaio di stagno, un granello alla volta. Quando la pietra cede, dall'altra parte c'è un vecchio che "
                "voleva arrivare al mare e ha sbagliato i calcoli. Ascolta la mia storia e capisce chi mi ha mandato qui."),
    4: dict(id="if04_busta", at="2027-01-02T13:00:00+01:00",
            tt="Quattordici anni di prigione per un nome scritto su una busta. L'ha capito il vecchio della cella accanto. ✉️",
            ig=["«Chi voleva il tuo posto sulla nave? Chi voleva la tua donna?» Il vecchio mi ha fatto due domande, e in una sera ho capito.",
                "La terza risposta era sulla busta che il magistrato aveva bruciato davanti a me."],
            q="Dei tre, chi ha la colpa più grande?",
            yt="In prigione da quattordici anni per un nome su una busta · Puntata 4",
            ytd="Il vecchio prigioniero ragiona come un giudice. Mi fa due domande sulla mia festa di nozze, poi una sulla lettera che il "
                "magistrato ha bruciato. Alla fine so chi mi ha fatto sparire, e perché."),
    5: dict(id="if05_mappa", at="2027-01-02T18:30:00+01:00",
            tt="Il vecchio della cella accanto mi ha regalato un tesoro nascosto da trecento anni. 🗺️",
            ig=["Mi ha insegnato quattro lingue, la matematica, la storia. Poi una sera mi ha fatto alzare una pietra del pavimento.",
                "Sotto c'era una mappa mezza bruciata. E la mattina dopo, un sacco di tela che stanotte esce da qui."],
            q="Un tesoro su un'isola deserta, e tu sei in cella. Ci crederesti?",
            yt="Un vecchio prigioniero mi regala un tesoro · Puntata 5",
            ytd="Ogni notte striscio nel cunicolo fino al vecchio, e lui mi insegna tutto quello che sa. Poi mi affida una mappa: un "
                "cardinale, una grotta, un'isola che si chiama Montecristo. E io capisco come si esce da qui."),
    6: dict(id="if06_sacco", at="2027-01-02T23:30:00+01:00",
            tt="Per uscire dal Castello d'If mi sono cucito in un sacco. Non mi ero chiesto dove lo portano. 🌊",
            ig=["Il piano era semplice: mi lasciano sotto un po' di terra, aspetto che vadano via, e scavo.",
                "Poi ho sentito il sale, e sotto di me un rumore sempre più forte."],
            q="Tu ci saresti entrato, in quel sacco?",
            yt="Esco dal Castello d'If cucito in un sacco · Puntata 6",
            ytd="Mi sono messo al posto del mio amico, con il suo coltello in mano. Le guardie mi prendono per le spalle e per i piedi. "
                "Ma non mi portano dove pensavo io."),
    7: dict(id="if07_montecristo", at="2027-01-03T13:00:00+01:00",
            tt="Appena salvo ho chiesto solo una cosa: che anno è. Poi sono andato a cercare la grotta della mappa. 💰",
            ig=["Ho tagliato la tela, ho tagliato la corda e sono salito verso la luce di un lampo.",
                "Qualche mese dopo ero davanti alle rocce di Montecristo, con la mappa in mano."],
            q="Con quel forziere, tu torneresti a cercare i tre che ti hanno tradito?",
            yt="La mappa era vera: il tesoro di Montecristo · Puntata 7",
            ytd="Dal mare mi tira su una barca di contrabbandieri. Non dico chi sono. Quando passiamo davanti a un'isola deserta fingo di "
                "essermi fatto male, e resto da solo con la mappa del vecchio."),
    8: dict(id="if08_ritorno", at="2027-01-03T18:30:00+01:00",
            tt="I tre uomini che mi hanno fatto sparire mi stringono la mano. Una sola persona mi ha riconosciuto. 🎭",
            ig=["A Parigi mi chiamano Conte di Montecristo. Un banchiere, un procuratore e un generale ridono con me e mi invitano a cena.",
                "Sono gli stessi tre di quella festa. Nessuno mi guarda davvero. Lei sì."],
            q="Al suo posto, tu parleresti?",
            yt="Stringo la mano a chi mi ha tradito, e non lo sa · Puntata 8",
            ytd="Sono tornato ricco, con un altro nome. I tre uomini che mi hanno mandato in prigione sono in questa sala, e il generale "
                "mi presenta sua moglie."),
    9: dict(id="if09_anello", at="2027-01-03T23:30:00+01:00",
            tt="Tre uomini, tre segreti. Mi è bastato raccontare la verità su ognuno. 🗝️",
            ig=["Un banchiere, un procuratore, un generale. Non li ho toccati con un dito.",
                "Poi sono tornato al porto di Marsiglia, dove era cominciato tutto. Sul molo c'era qualcuno con la mano chiusa."],
            q="Li ha rovinati con la verità. Per te è vendetta o giustizia?",
            yt="Tre uomini mi hanno tradito: ecco la mia vendetta · Ultima puntata",
            ytd="Il banchiere, il procuratore e il generale avevano un segreto ciascuno. Io ho solo aspettato. Poi sono tornato al porto "
                "di Marsiglia, ventitré anni dopo la mia festa di nozze. Ultima puntata."),
}
FINE = 9


def testo(n, dove):
    e = EP[n]
    top = f"{SERIE} · Puntata {n}{', l\'ultima' if n == FINE else f' di {FINE}'} ⛓️" + ("" if n == 1 else " (le altre sono sul profilo)")
    segui = "Segui il profilo: la prossima storia comincia domani alle 13." if n == FINE else f"Segui il profilo per la puntata {n + 1}."
    if dove == "tiktok":
        return "\n".join([top, e["tt"], e["q"], segui, f"{CREDITO} {IA}", HT])
    return "\n\n".join([top, *e["ig"], e["q"], segui, f"{CREDITO} {IA}", HT])


def coda(n, dur):
    e = EP[n]
    return {"id": e["id"], "video": e["id"] + ".mp4", "cover": e["id"] + ".jpg", "duration_s": dur, "publish_at": e["at"],
            "approved": True, "platforms": ["youtube"],
            "youtube": {"title": e["yt"], "description": f"{e['ytd']}\n\n{SERIE} · puntata {n} di {FINE}.\n\n{CREDITO} Voce narrante "
                        f"e immagini generate con l'IA.\n\n{HT}", "tags": TAGS, "category_id": "24"},
            "tiktok": "via Buffer (programmato da Claude)", "instagram_note": "via Buffer (programmato da Claude)",
            "synthetic": True,
            "variant": {"cover": "A", "format": "short", "structure": "serie", "voce": "a3", "look": "v5hf-moderno",
                        "series": "castello_if", "episode": n, "method": "classici-prima-persona"}}


if __name__ == "__main__":
    which = [int(a) for a in sys.argv[1:] if a.isdigit()] or list(EP)
    for n in which:
        assert len(EP[n]["yt"]) <= 100, EP[n]["yt"]
        if "--coda" in sys.argv:
            d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                               f"/home/claude/serie/publish/{EP[n]['id']}.mp4"]))
            json.dump(coda(n, round(d, 2)), open(f"/home/claude/reel-autopilot/queue/{EP[n]['id']}.json", "w"),
                      ensure_ascii=False, indent=2)
        print(n, len(EP[n]["yt"]), "caratteri nel titolo"); print(testo(n, "tiktok")); print(); print(testo(n, "instagram")); print()
