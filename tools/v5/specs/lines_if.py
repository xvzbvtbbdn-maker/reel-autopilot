"""«Il prigioniero del Castello d'If» (serie 2, da 1/1/2027): i nove testi. Base: Gemini, documento «05_Storia_01_Castello_If»
(30/12/2026); revisione di Claude lo stesso giorno. Liberamente ispirata a «Il conte di Montecristo» di Alexandre Dumas
(pubblico dominio). Formato deciso da Emmanuele con Gemini: circa un minuto, prima persona, soggettiva.

Cosa cambia rispetto alla bozza di Gemini, e perche':
- gancio: un solo fatto che non torna, entro 4 secondi (quelli della bozza arrivavano al punto dopo 6-15 s);
- riassunto di 2 s dalla puntata 2 e chiusura fissa «segui il profilo per la puntata N» (richieste di Emmanuele, 26-27/12);
  la domanda al pubblico passa nella didascalia;
- ogni puntata sta in piedi da sola: su TikTok e Instagram le puntate 1 e 2 della serie prima tengono di piu' delle altre;
- niente «morto», «funebre», «seppellire vivo», «sangue»; 1838-1815 = ventitre' anni (la bozza diceva ventiquattro);
- quattro svolte prese dal romanzo che mancavano: il cunicolo sbagliato di Faria, la mano sinistra, il nome sulla busta
  (il padre del magistrato), Mercedes moglie del pescatore; e l'anello della puntata 1 torna nell'ultima.

Voti di Gemini ai ganci (30/12, pareri di un'altra IA): 9 8 8 9 8 9 9 7 8; l'8 e il 9 riscritti dopo il voto.
Dopo la lettura critica (ecc:marketing-agent, 30/12): un solo nome a voce, Mercedes; gli altri sono «il contabile», «il
pescatore», «il magistrato», «il vecchio», cosi' chi arriva a meta' serie capisce; il coltello, l'isola e l'anello hanno un perche'.

«Cunicolo» il riconoscitore lo sente sempre «cicolo» (16 letture su 16): al suo posto «dentro il muro» e «il buco nel muro».

| separa i sottotitoli, ^ e' la parola/frase con l'accento. I nomi francesi sono scritti come si pronunciano (TTS) e
CAPS_IF li rimette giusti sullo schermo."""

SERIE = "Il prigioniero del Castello d'If"


def outro(cosa, n):
    return f"Se vuoi sapere {cosa}, | ^segui il profilo | per la puntata {n}."


IF01 = {
    "hook": "È il giorno del mio matrimonio. | ^Tra un minuto mi arrestano.",
    "t1": "Marsiglia, milleottocentoquindici. | Ho diciannove anni, | e da ieri sono il capitano | ^della nave più bella del porto.",
    "t2": "Lei si chiama Mersedès. | Mi guarda come se al mondo | ^ci fossimo solo noi due.",
    "t3": "Ma in fondo al cortile | due invitati stanno in disparte: | il contabile della mia nave | e un pescatore, vecchio amico di lei. | Parlano piano, | ^e guardano me.",
    "t4": "Poi la porta si spalanca. | Entrano tre gendarmi. | Il primo non chiede chi sono: | ^mi punta il dito contro.",
    "t5": "Sento il ferro freddo sui polsi. | Chiedo che cosa ho fatto. | Chiedo almeno chi mi accusa. | ^Nessuno mi risponde.",
    "t6": "Mersedès grida il mio nome. | Qualcuno la tiene ferma per le spalle. | ^È il pescatore.",
    "t7": "La sera sono davanti a un magistrato. | Ha in mano una lettera che portavo con me, | ancora chiusa. | "
          "Legge il nome sulla busta, | diventa bianco, | ^e la brucia.",
    "cta": "Nessun processo. | Nessuna spiegazione. | Mi caricano su una barca, con le catene ai polsi. | "
           "E dal buio del mare | esce una fortezza di pietra. | ^Da lì non è mai scappato nessuno.",
    "outro": outro("quanto ci resto", "due"),
}

IF02 = {
    "recap": "Mi hanno arrestato | il giorno del mio matrimonio.",
    "hook": "Sono chiuso qui da quattordici anni. | ^E nessuno mi ha detto perché.",
    "t1": "Il primo giorno batto i pugni sul portone. | Grido che è un errore. | ^Non viene nessuno.",
    "t2": "Allora mi metto a contare. | Prima i giorni, con una pietra sul muro. | Poi i mesi. | Poi gli anni. | "
          "^Poi smetto di contare.",
    "t3": "Una mattina di pioggia | c'è un uomo che mi guarda da una pozzanghera. | Ha la barba incolta | "
          "e gli occhi vuoti. | ^Sono io.",
    "t4": "La notte resto alla finestra, tra le sbarre. | Laggiù, oltre il mare, c'è Mersedès. | "
          "Mi chiedo se mi aspetta ancora, | ^o se le hanno detto che non esisto più.",
    "t5": "Poi, una notte, smetto di sperare. | Appoggio la mano al muro | ^e sento qualcosa.",
    "t6": "Un colpo. | Poi un altro. | Sempre lo stesso ritmo. | Dalla crepa scende un filo di polvere.",
    "t7": "Non sono i topi. | Non è il mare. | Una pietra si è mossa, | ^e l'ha spinta qualcuno dall'altra parte.",
    "cta": "Qualcuno sta scavando verso la mia cella. | Può essere un amico. | Può essere una guardia. | "
           "Alzo la mano per bussare, | ^e mi fermo.",
    "outro": outro("chi c'è dietro quel muro", "tre"),
}

IF03 = {
    "recap": "Qualcuno sta scavando | verso la mia cella.",
    "hook": "Busso tre volte al muro della mia cella. | ^E qualcuno mi risponde.",
    "t1": "Da quella notte scavo anch'io. | Con un cucchiaio di stagno, | un granello alla volta. | "
          "^La polvere la nascondo sotto la paglia.",
    "t2": "Quando sento i passi della guardia | mi siedo davanti al buco | e trattengo il fiato. | Lo spioncino si apre. | "
          "Un occhio mi cerca. | ^Si richiude.",
    "t3": "Passano settimane. | Poi una notte la pietra si muove | sotto le mie mani. | La sfilo piano. | ^Dietro c'è solo buio.",
    "t4": "Dal buio esce una luce. | Poi una mano. | Poi un vecchio con la barba bianca, | "
          "^che mi guarda come se aspettasse me.",
    "t5": "Ha scavato per anni | per arrivare al mare. | Ha sbagliato i calcoli, | ^ed è arrivato nella mia cella.",
    "t6": "Le guardie lo chiamano il prete pazzo. | Ma lui ha scritto un libro intero | su due camicie, | "
          "^con una penna fatta da un osso.",
    "t7": "Gli racconto tutto: | la festa, i gendarmi, la lettera bruciata. | Lui mi ascolta fino alla fine, | "
          "poi resta zitto a lungo.",
    "cta": "E mi punta il dito contro. | «Chi ti ha mandato qui | ^era alla tua festa.»",
    "outro": outro("chi è stato", "quattro"),
}

IF04 = {
    "recap": "Chi mi ha mandato in prigione | era alla mia festa di nozze.",
    "hook": "Sono in prigione da quattordici anni | ^per un nome su una busta.",
    "t1": "Me lo fa capire il vecchio della cella accanto. | Ragiona come un giudice. | Mi fa due domande. | "
          "La prima: | ^chi voleva il tuo posto sulla nave?",
    "t2": "Il contabile. | Mi sorrideva sempre. | Se io sparivo, | ^il capitano diventava lui.",
    "t3": "La seconda: | chi voleva la tua donna? | Il pescatore. | Quel giorno teneva Mersedès per le spalle, | "
          "^e non la lasciava.",
    "t4": "Ripenso alla lettera che mi accusava: | nessuna firma, scrittura storta. | «Mano sinistra», dice il vecchio. | "
          "^«Per non farsi riconoscere.»",
    "t5": "Ma una lettera così | non basta per tutti questi anni di cella. | Serve un terzo uomo. | ^Il magistrato.",
    "t6": "«Sulla busta che ha bruciato | che nome c'era?» | Glielo dico. | Il vecchio chiude gli occhi. | ^«È suo padre.»",
    "t7": "Quel nome gli rovinava la carriera. | Così ha bruciato la busta, | ^e ha fatto sparire me.",
    "cta": "Stringo i pugni. | Il vecchio mi guarda, | e si pente di avermelo detto. | "
           "«Ti ho messo in testa | una cosa che prima non c'era.» | ^La vendetta.",
    "outro": outro("come esco da qui", "cinque"),
}

IF05 = {
    "recap": "So chi mi ha tradito, | ma sono chiuso in una cella.",
    "hook": "Un vecchio prigioniero mi ha regalato un tesoro. | ^Ma siamo in cella tutti e due.",
    "t1": "Ogni notte passo dentro il muro, | fino alla sua cella. | Mi insegna quattro lingue, | la matematica, la storia, | "
          "^e come si sta in mezzo ai potenti.",
    "t2": "Sono entrato qui che ero un ragazzo. | Adesso, quando parlo, | ^non mi riconosco.",
    "t3": "Poi una sera il vecchio cade. | Lo sdraio sulla paglia. | Respira sempre più piano, | ma vuole dirmi una cosa.",
    "t4": "Mi fa alzare una pietra del pavimento. | Sotto c'è un foglio mezzo bruciato. | ^È una mappa.",
    "t5": "Trecento anni fa | un cardinale nascose la sua fortuna | in una grotta, | su un'isola dove non vive nessuno. | "
          "^Montecristo.",
    "t6": "«Se esci di qui, è tua.» | Mi stringe la mano. | Poi, piano piano, | ^la lascia andare.",
    "t7": "La mattina le guardie lo cuciono | in un sacco di tela | e lo lasciano lì. | ^Stanotte lo porteranno fuori.",
    "cta": "Fuori. | Aspetto quella parola da quattordici anni. | Guardo il sacco. | Guardo il buco nel muro. | "
           "^E capisco come si esce da qui.",
    "outro": outro("se funziona", "sei"),
}

IF06 = {
    "recap": "C'è un solo modo | per uscire da questa prigione.",
    "hook": "Sono cucito dentro un sacco. | ^Le guardie credono che io sia un altro.",
    "t1": "Ho portato il mio amico nel mio letto, | girato verso il muro, | come se fossi io che dormo. | "
          "Poi mi sono cucito dentro al suo posto, | ^con il suo coltello in mano.",
    "t2": "Sento i passi. | Mi prendono per le spalle e per i piedi. | «Pesa, per essere un vecchio così magro.» | "
          "^Smetto di respirare.",
    "t3": "Scendono le scale. | Il piano è semplice: | mi lasciano sotto un po' di terra, | aspetto che vadano via, | "
          "^e scavo.",
    "t4": "Ma sento il vento. | Sento il sale. | E sotto di me un rumore | sempre più forte. | ^È il mare.",
    "t5": "Mi legano qualcosa ai piedi. | È freddo. | È pesantissimo. | ^Una palla di ferro.",
    "t6": "Solo adesso capisco. | Al Castello d'If non c'è un cimitero. | ^C'è il mare.",
    "t7": "Mi fanno dondolare. | «Uno.» | «Due.» | ^«Tre.»",
    "cta": "Cado per un tempo che non finisce. | Poi l'acqua, gelida, | e il ferro che mi tira giù. | "
           "Ho un coltello, | ^e aria per trenta secondi.",
    "outro": outro("se ne esco", "sette"),
}

IF07 = {
    "recap": "Mi hanno buttato in mare, | chiuso in un sacco.",
    "hook": "Sono sott'acqua, | con una palla di ferro ai piedi. | ^E ho finito l'aria.",
    "t1": "Taglio la tela. | Taglio la corda. | Salgo verso la luce di un lampo, | ^e respiro.",
    "t2": "Nuoto tutta la notte. | All'alba una barca di contrabbandieri mi tira su. | "
          "Loro mi chiedono come mi chiamo. | ^Io chiedo che anno è.",
    "t3": "È la prima volta in quattordici anni | che ho il sole sulla faccia. | ^Non riesco a tenere gli occhi aperti.",
    "t4": "Dopo qualche mese passiamo davanti a un'isola deserta. | Fingo di essermi fatto male, | e mi lasciano lì per qualche giorno. | "
          "^Montecristo.",
    "t5": "Apro la mappa davanti alle rocce. | Le linee combaciano. | Finiscono davanti a un masso | "
          "^grande come una porta.",
    "t6": "Lo sposto con un tronco. | Dietro c'è una grotta. | Scavo dove dice la mappa, | ^e il ferro batte sul legno.",
    "cta": "Un forziere. | Spacco la serratura, | alzo il coperchio, | e la grotta diventa d'oro. | "
           "Adesso sono l'uomo più ricco di Francia. | ^E loro credono che io non esista più.",
    "outro": outro("da chi comincio", "otto"),
}

IF08 = {
    "recap": "Ho trovato un tesoro, | e nessuno sa che sono vivo.",
    "hook": "Stringo la mano all'uomo che mi ha fatto sparire. | ^Non ha idea di chi sono.",
    "t1": "Il ragazzo di Marsiglia non c'è più. | Nello specchio vedo un uomo vestito di nero, | "
          "che sorride senza allegria. | Mi faccio chiamare | ^il Conte di Montecristo.",
    "t2": "Stasera, a Parigi, | i tre che mi hanno tradito | sono in questa sala. | "
          "Il contabile adesso è un banchiere. | ^Uno dei più ricchi della città.",
    "t3": "Il magistrato è il procuratore del re. | È lui che decide | chi finisce in prigione. | ^Con me ci ha messo cinque minuti.",
    "t4": "E il pescatore è un generale, | pieno di medaglie. | ^«Le presento mia moglie», mi dice.",
    "t5": "Lei si volta. | Ha ancora la croce d'oro al collo. | ^È Mersedès.",
    "t6": "Loro tre ridono con me, | mi invitano a cena, | mi chiamano amico. | ^E nessuno mi guarda davvero.",
    "t7": "Lei sì. | Il ventaglio le cade di mano. | Non dice una parola. | ^Le tremano solo le labbra.",
    "cta": "È l'unica al mondo che mi ha riconosciuto. | E domani comincia la mia vendetta: | ^contro suo marito.",
    "outro": "Se vuoi sapere come va a finire, | ^segui il profilo | per l'ultima puntata.",
}

IF09 = {
    "recap": "Nessuno mi ha riconosciuto. | Tranne Mersedès.",
    "hook": "Tre uomini mi hanno tradito. | ^Li ho rovinati senza toccarli con un dito.",
    "t1": "Mi è bastata la verità. | Tre segreti, | ^uno per ciascuno.",
    "t2": "Il banchiere rischiava i soldi degli altri. | L'ho solo lasciato fare. | In un mese | ^la sua cassaforte era vuota.",
    "t3": "Il procuratore faceva sparire la gente. | In tribunale, davanti a tutti, | è venuto fuori il suo segreto. | "
          "^Adesso l'accusato è lui.",
    "t4": "E un giornale ha raccontato | come il generale si era preso le medaglie: | tradendo chi si fidava di lui. | "
          "^Come con me.",
    "t5": "Pensavo che mi sarebbe bastato. | Invece quella notte, | in una casa piena d'oro, | "
          "^mi sono sentito di nuovo in cella.",
    "t6": "Così sono tornato dove tutto era cominciato: | il porto di Marsiglia, | ^ventitré anni dopo quella festa.",
    "t7": "Sul molo c'era Mersedès. | Aveva lasciato tutto. | Ha aperto la mano, senza dire niente. | "
          "^Dentro c'era il nostro anello.",
    "cta": "Quegli anni non me li ridà nessuno. | Ma la nave è pronta, | il mare è aperto, | "
           "^e questa volta nessuno mi ferma.",
    "outro": "La prossima storia comincia domani. | ^Segui il profilo | per non perderla.",
}

EPS = {1: IF01, 2: IF02, 3: IF03, 4: IF04, 5: IF05, 6: IF06, 7: IF07, 8: IF08, 9: IF09}

# sullo schermo i nomi giusti
NOMI = {"Mersedès": "Mercédès", "milleottocentoquindici": "1815"}


def caps(n):
    """solo le battute in cui lo schermo e' diverso dalla voce"""
    out = {}
    for k, v in EPS[n].items():
        w = v
        for a, b in NOMI.items():
            w = w.replace(a, b)
        if w != v:
            out[k] = w
    return out


if __name__ == "__main__":
    import re
    for n, e in EPS.items():
        w = {k: len(re.sub(r"[|^«»]", " ", v).split()) for k, v in e.items()}
        tot = sum(w.values())
        print(n, tot, "parole, circa %.0f s" % (tot / 3.2), "gancio", w["hook"], w)
