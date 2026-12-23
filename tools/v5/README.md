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
