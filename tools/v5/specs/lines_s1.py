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
