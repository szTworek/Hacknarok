# Backend — Psychophysical State Analysis API

FastAPI szkielet z **zamockowanym** pipeline'm analizy wideo/audio/tekstu.
Cały scoring działa, ale wszystkie modele ML są placeholder'ami — zobacz sekcję [Known Mocks](#known-mocks).

## Setup

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Unix:
source .venv/bin/activate

pip install -r requirements.txt
```

## Run

**Przed pierwszym startem** wygeneruj seed dataset (45 dni historii):

```bash
python -m app.seed
```

Następnie uruchom serwer:

```bash
uvicorn app.main:app --reload
```

Serwer startuje na `http://localhost:8000`. Swagger UI: `http://localhost:8000/docs`.

## Endpointy

- `POST /api/analyze` — multipart `video` (webm), zwraca `{job_id, status}`.
- `GET  /api/status/{job_id}` — status analizy + wynik gdy `done`.
- `GET  /api/timeline` — cała historia (posortowana po dacie).
- `GET  /api/day/{date}` — pojedynczy dzień z pełnym breakdownem.

CORS pozwala na `http://localhost:3000`.

## Known Mocks

Wszystkie miejsca do podmiany na prawdziwe modele są oznaczone `# TODO: replace with real model`.

| Plik | Co jest mockiem | Cel implementacji |
|---|---|---|
| [app/pipeline/video_analysis.py](app/pipeline/video_analysis.py) | `analyze_video` zwraca losowe PERCLOS / blink / emocje | MediaPipe Face Mesh → EAR → PERCLOS; DeepFace → emotion distribution |
| [app/pipeline/audio_analysis.py](app/pipeline/audio_analysis.py) | `analyze_audio` zwraca losowe jitter / shimmer / arousal / valence | Librosa → jitter/shimmer/F0; Wav2Vec2 → arousal/valence |
| [app/pipeline/text_analysis.py](app/pipeline/text_analysis.py) | `analyze_text` zwraca losowe pauzy / fillery / sentiment | Whisper → transkrypcja; MentalRoBERTa → stress markers + sentiment |
| [app/pipeline/runner.py](app/pipeline/runner.py) | `# TODO: ffmpeg extract audio + frames` | ffmpeg ekstrakcja audio + klatek @ 5 FPS |
| [requirements.txt](requirements.txt) | brak torch/whisper/mediapipe itd. | dodać `torch, openai-whisper, mediapipe, deepface, librosa, transformers` |

## Co NIE jest mockiem

- [app/pipeline/scoring.py](app/pipeline/scoring.py) — realna heurystyczna logika (normalizacja + ważone sub-score).
- [app/pipeline/scoring_weights.py](app/pipeline/scoring_weights.py) — wagi/progi do tuningu.
- Storage, jobs, endpointy, seed — prawdziwa implementacja.

## Struktura

```
app/
├── main.py               FastAPI + CORS + 4 endpointy
├── models.py             Pydantic (ScoreRecord, RawFeatures, JobStatus)
├── storage.py            read/write ./data/scores.json (threading.Lock)
├── jobs.py               in-memory dict job_id → JobStatus
├── seed.py               generator 45 dni historii
└── pipeline/
    ├── runner.py         run_pipeline(video_path, job_id)
    ├── video_analysis.py MOCK
    ├── audio_analysis.py MOCK
    ├── text_analysis.py  MOCK
    ├── scoring.py        real aggregation logic
    └── scoring_weights.py tunable constants
```
