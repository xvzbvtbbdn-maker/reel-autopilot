# Motore video v5 (ricostruito il 23/12/2026)

Copia di sicurezza del motore dei reel di «Vito Spiega» (l'ambiente di lavoro è stato sostituito il 22/12 e gli
script sono andati persi: da qui si riparte in pochi minuti).

- `vito5.py`: Vito disegnato dalle misure del foglio delle pose (Drive, Vito_pose.png).
- `voice5.py`: sceglie le take della voce «vivace» (riconoscitore Parakeet + vivacità), accorcia le pause lunghe,
  sta nei 25-30 s e scrive voice.wav + timing.json.
- `render5.py`: sfondo illustrato (sfocato, zoom lento), scena, Vito, titolo, fonte, sottotitoli, musica ed effetti,
  -14 LUFS. `--test t1,t2` disegna solo i fotogrammi indicati.
- `asr_check.py`: riconoscitore sul video finito (musica compresa).
- `pdf5.py`: il PDF del giorno (strategia, storyboard, voti).
- `specs/`: testi e scene dei reel; `jobs_*.json` sono gli input di vivace.yml.

Servono: sherpa-onnx (modello parakeet-tdt-0.6b-v3-int8 e silero_vad dalle release GitHub di k2-fsa), librosa,
num2words, pyloudnorm, opencv, pillow, reportlab, ffmpeg con rubberband. Gli sfondi sono in Drive
(Progetti_Condivisi/Gemini_immagini). La voce di riferimento NON è in questo repository.

## Metodo HyperFrames (23/12/2026, dal video di @paglietta.spiega)

- `hf5.py`: il testo del reel diventa una pagina web (HyperFrames di HeyGen, open source, Apache-2.0) sopra
  l'immagine di `render5.py --base`: fonte in una riga, titolo del gancio, sottotitoli parola per parola (la parola
  detta si accende, le altre sono attenuate), parole chiave e numeri in un riquadro giallo, numeri grandi che
  salgono da zero, «parole tra virgolette» in corsivo serif. Righe tagliate per frase dove si legge meglio (mai dopo
  «a/di/il…», mai tra un numero e la sua unità). Tutto dentro l'area libera di TikTok, Reels e Shorts (y 288-1248,
  x 120-888, x ≤ 780 sotto y 840); `--check` lancia `hyperframes check`. Render su disco locale, poi copia.
- `render5.py`: scena al 76% centrata su x 504 (y 350); ogni taglio arriva 0,15 s prima della frase, con il picco
  del whoosh sul taglio e la coda sfumata prima della voce; pop/ding sulla parola nel riquadro giallo, quando è detta;
  effetti registrati CC0 da Openverse (`sfx_lib/`, ramo `sfx`, workflow `sfx.yml`), suoni scelti a mano nello spec
  (`sfx=[(battuta, pezzo, ritardo, suono, volume)]`).
- `verify_hf.py`: durata, volume, un fotogramma per battuta, avvisi del check, tagli contro picchi dei whoosh
  (`hyperframes measure events --map`), riconoscitore sul mix finale.
- `studio.py`: una cartella per reel (copione.md, voce/, composizione/, render/).
- `run_hf_all.sh`, `before_after.sh`, `swap_media.py`: rifare più reel, video «prima | dopo», sostituire video sul
  ramo media.
- HyperFrames: `npm i hyperframes gsap @fontsource/poppins @fontsource/instrument-serif` in /home/claude/hf, con
  DO_NOT_TRACK=1 e HYPERFRAMES_NO_TELEMETRY=1; serve Chrome (/usr/bin/google-chrome).

## Voce A (dal 27/12/2026: «PERFETTA BRAVISSIMO», prova 4)

- Voce sintetica scelta da Emmanuele (Qwen3-TTS VoiceDesign, nessuna voce reale). Campione come l'ha sentito:
  `voci/vito_a_ref_sentita.wav`; riferimento per il clone: `voci/vito_a_ref_pulita.wav` (stesso campione x1.2 fatto
  con PSOLA di Praat, più pulito del vocoder di fase).
- Take: `python3 jobs_a3.py specs/<reel>.py 4` prepara 4 lavori paralleli di vivace.yml (voce a3): per ogni frase 4
  take «precisa» + 4 «viva» (temperatura 0.85). Circa 20 minuti a reel.
- `voice5.py` con `voice="a3"` nello spec applica `VOICE_A3`: finitura come il campione, altezza 115.7 Hz (fascia
  −3/+3.5 semitoni), tra le take entro 0.025 dalla più somigliante al campione (Resemblyzer) sceglie la più vivace,
  niente stiramento se serve meno del 4% (ritmo naturale ~6.5-6.8 sillabe/s), pausa a ogni punteggiatura (0.24 s
  dopo virgola e due punti, 0.28 dopo . ? !), nessuna pausa a metà frase.
- Niente Seed-VC né equalizzazione di corrispondenza: rendevano la voce metallica e la pronuncia impastata.
- Con questo ritmo un reel di 25-30 s sta in circa 85-95 parole.

## Serie a puntate «L'eredità di nonno Ettore» (dal 27/12/2026)

- `cast5.py`: i personaggi della serie disegnati come Vito (Giulia gatta, Marco donnola, Sara coniglia, notaio Gufo,
  nonno Ettore tasso), mezzi busti con 6 espressioni; `sprops.py`: oggetti della storia (cornice, TV, chiave,
  cassaforte, busta, porta, orologio).
- Spec delle puntate: `specs/eNN_eredita.py`, testi in `specs/lines_serie.py`; `SPEC["sets"]` cambia lo sfondo a ogni
  battuta (render5). Bibbia della serie nel documento «01» su Drive (Progetti_Condivisi).
- Voce: `jobs_a3.py` (4 lavori paralleli), poi `voice5.py` con `voice="a3"`, `voice_target=40`.
- `voice5.norm_words`: «10.000» si legge diecimila (separatore delle migliaia), non «dieci virgola zero».

## Giallo medievale «Il veleno del re» (23/12/2026 sera, sostituisce la serie del nonno)

- Emmanuele: grafiche medievali fatte da Gemini, molti colpi di scena, gancio fortissimo, impostazione del video che
  cambia con l'argomento. Bibbia e richieste delle immagini (R15) nei documenti «01» e «02» su Drive; le immagini
  vanno in Gemini_immagini/veleno_del_re e qui in /home/claude/assets/veleno (stessi nomi).
- Modalità storia in `render5.py` (`story=True`): un'illustrazione a tutto schermo per battuta (`sets`), movimento di
  camera per battuta (`cam`: in, out, left, right, up, down, push), dissolvenza tra le immagini (`xfade`).
- Tema `medievale` (`theme="medievale"`): `medieval.py` fa la musica originale (liuto Karplus-Strong, bordone, tamburo
  a cornice, fuoco nel camino) e la grana con luce di candela; effetti di earshot (`sfx_medieval/spec.json`: tuono,
  campana, sussulto, battito, porta, monete, gong, timpano...); `hf5.py` usa Cinzel (titoli e sottotitoli),
  UnifrakturMaguntia, etichetta della puntata come nastro rosso con bordo d'oro, parole chiave su pergamena.
- Font: `fonts/` (SIL Open Font License, dal repository google/fonts).
