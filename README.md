# Reel autopilot

Pubblica da solo i reel di «Vito Spiega» su **YouTube Shorts** e **Instagram Reels** e ne raccoglie i numeri.
Gira gratis su GitHub Actions; le chiavi stanno solo nei Secrets del progetto.

| Cosa | Dove |
|---|---|
| Coda dei reel (testo, orario, approvato sì/no) | `queue/` |
| Video in attesa di pubblicazione | ramo `media` (servito da GitHub Pages) |
| Sito pubblico richiesto da Google (home, privacy, termini) | `site/`, copiato sul ramo `media` insieme ai video |
| Numeri di ogni reel | [`stats/README.md`](stats/README.md), `stats/history.csv` |
| Impostazioni | `autopilot.json` — `"mode": "auto"` (esce all'orario) oppure `"approval"` (aspetta l'ok); `"hold": true` in un reel lo ferma |

Automatismi (scheda **Actions**):

- **Pubblica reel (YouTube)** — carica i reel in anticipo, privati, e YouTube li rende pubblici da solo all'orario.
- **Instagram all'orario** — l'API di Instagram pubblica subito e non accetta un orario: il lavoro prepara il video qualche minuto prima, aspetta l'ora esatta e pubblica. Tocca solo ai reel con `"instagram"` in `"platforms"`; se lo stesso reel è già sul profilo non lo ripubblica. Prima di aggiungere `"instagram"` a un reel va tolto il suo post da Buffer: due uscite nello stesso minuto non si vedono tra loro. Un reel in ritardo di oltre 8 ore non esce da solo. Con `"dry_run": true` fa tutto tranne l'ultimo passo.
- **Numeri dei reel** — due volte al giorno salva i numeri di YouTube e di tutti i reel del profilo Instagram.
- **Controllo collegamenti** — su richiesta: verifica YouTube e Instagram senza pubblicare niente; l'esito va in [`stats/controllo.md`](stats/controllo.md).

Secrets richiesti: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `IG_TOKEN`.

`IG_TOKEN` è il token di Meta «API setup with Unified login» (comincia per `EAA`, non scade e non va rinnovato). Il numero dell'account Instagram sta in `autopilot.json` e non è un segreto.

Le attese lunghe stanno in due ambienti di GitHub (*Settings › Environments*): `attesa-12-ore` con *Wait timer* 720 e `attesa-4-ore` con *Wait timer* 240. Senza timer il lavoro aspetta da solo.

TikTok passa da Buffer: con un'app non approvata da TikTok l'API pubblica solo in privato.
