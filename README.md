# Reel autopilot

Pubblica da solo i reel di «Test d'istinto» su **YouTube Shorts** e **Instagram Reels** e ne raccoglie i numeri.
Gira gratis su GitHub Actions; le chiavi stanno solo nei Secrets del progetto.

| Cosa | Dove |
|---|---|
| Coda dei reel (testo, orario, approvato sì/no) | `queue/` |
| Video in attesa di pubblicazione | ramo `media` (servito da GitHub Pages) |
| Sito pubblico richiesto da Google (home, privacy, termini) | `site/`, copiato sul ramo `media` insieme ai video |
| Numeri di ogni reel | [`stats/README.md`](stats/README.md), `stats/history.csv` |
| Impostazioni | `autopilot.json` — `"mode": "auto"` (esce all'orario) oppure `"approval"` (aspetta l'ok); `"hold": true` in un reel lo ferma |

Automatismi (scheda **Actions**):

- **Pubblica reel** — ogni 30 minuti pubblica i reel arrivati al loro orario (tranne quelli fermati con `"hold": true`).
- **Numeri dei reel** — alle 06:20 e alle 18:20 salva i numeri di YouTube e Instagram.
- **Rinnovo token Instagram** — ogni notte controlla il token (dura 60 giorni): lo rinnova ogni 6 giorni e lo conserva cifrato in `state/`.
- **Controllo collegamenti** — su richiesta: verifica YouTube, Instagram e la chiave senza pubblicare niente; l'esito va in [`stats/controllo.md`](stats/controllo.md).

Secrets richiesti: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `IG_TOKEN`, `STATE_KEY`.

TikTok si pubblica a mano dal telefono: con un'app non approvata da TikTok l'API pubblica solo in privato.
