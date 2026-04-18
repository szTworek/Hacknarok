# Psychophysical Analysis System - Backend

FastAPI backend for analyzing psychophysical states from 2-minute video recordings.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate seed data (IMPORTANT - run before first start):**
   ```bash
   python -m app.seed
   ```
   This creates 45 days of realistic historical data in `data/scores.json`.

3. **Start the server:**
   ```bash
   uvicorn main:app --reload
   ```
   
   Server will run on http://localhost:8000

## API Endpoints

- `GET /` - Health check
- `POST /api/analyze` - Upload video for analysis (multipart/form-data)
- `GET /api/status/{job_id}` - Check analysis job status
- `GET /api/timeline` - Get all score records
- `GET /api/day/{date}` - Get detailed record for specific date (YYYY-MM-DD)

## Project Structure

```
backend/
├── main.py                          # Entry point (imports app.main)
├── requirements.txt                 # Python dependencies
├── app/
│   ├── main.py                      # FastAPI app with endpoints
│   ├── models.py                    # Pydantic data models
│   ├── storage.py                   # JSON file persistence
│   ├── jobs.py                      # In-memory job tracking
│   ├── seed.py                      # Seed data generator
│   └── pipeline/
│       ├── video_analysis.py        # MOCK: Video feature extraction
│       ├── audio_analysis.py        # MOCK: Audio feature extraction
│       ├── text_analysis.py         # MOCK: Text feature extraction
│       ├── scoring.py               # REAL: Score aggregation logic
│       └── runner.py                # Pipeline orchestrator
├── data/
│   └── scores.json                  # Persisted score records
└── recordings/
    └── {timestamp}.webm             # Uploaded video files
```

## Known Mocks - Implementation Roadmap

The following files contain mock implementations that should be replaced with real ML models:

### 1. `app/pipeline/video_analysis.py`
**Function:** `analyze_video(frames_dir)`
- **Current:** Returns random values, sleeps 1.5s
- **TODO:** Implement real video analysis:
  - Use **MediaPipe Face Mesh** to detect facial landmarks
  - Calculate **Eye Aspect Ratio (EAR)** from landmarks
  - Compute **PERCLOS** (percentage of eye closure) from EAR time series
  - Count **blinks** from EAR peaks
  - Use **DeepFace** for emotion distribution (neutral, sad, fear, anger, happy)
- **Input:** Path to directory with extracted frames at 5 FPS
- **Output:** `{perclos: float, blink_rate: float, emotion_distribution: dict}`

### 2. `app/pipeline/audio_analysis.py`
**Function:** `analyze_audio(audio_path)`
- **Current:** Returns random values, sleeps 1.8s
- **TODO:** Implement real audio analysis:
  - Use **Librosa** to extract acoustic features:
    - **Jitter** (pitch perturbation)
    - **Shimmer** (amplitude perturbation)
    - **F0 variance** (fundamental frequency variation)
  - Estimate **speech rate** (words per minute)
  - Use **Wav2Vec2** or similar for arousal/valence prediction
- **Input:** Path to extracted audio file (WAV format)
- **Output:** `{jitter: float, shimmer: float, f0_variance: float, speech_rate_wpm: float, arousal: float, valence: float}`

### 3. `app/pipeline/text_analysis.py`
**Function:** `analyze_text(transcript)`
- **Current:** Returns random values, sleeps 1.2s
- **TODO:** Implement real text analysis:
  - Use **OpenAI Whisper** to transcribe audio to text
  - Analyze transcript for:
    - **Pause ratio** (silence time / speech time)
    - **Filler count** (um, uh, like, you know, etc.)
    - **Stress markers** (negative words, uncertainty, repetitions)
  - Use **MentalRoBERTa** or similar for sentiment analysis
- **Input:** Transcribed text from audio
- **Output:** `{pause_ratio: float, filler_count: int, stress_markers: float, sentiment: float}`

### 4. `app/pipeline/runner.py`
**Lines 28-32:** Audio/frame extraction
- **Current:** Skipped, passes `None` to analysis functions
- **TODO:** Implement ffmpeg extraction:
  ```python
  # Extract audio
  ffmpeg -i {video_path} -vn -acodec pcm_s16le audio.wav
  
  # Extract frames at 5 FPS
  ffmpeg -i {video_path} -vf fps=5 frames/frame_%04d.jpg
  ```
- **Dependencies:** Add `ffmpeg-python` to requirements.txt

### 5. `requirements.txt`
**Lines 7-14:** ML dependencies comment block
- **Current:** Listed in comments
- **TODO:** Uncomment and install when implementing real models:
  - `torch>=2.0.0`
  - `openai-whisper`
  - `mediapipe`
  - `deepface`
  - `librosa`
  - `transformers`
  - `opencv-python`
  - `ffmpeg-python`

## NOT Mocked (Production-Ready)

The following components are **real implementations** and do not need replacement:

- **`app/pipeline/scoring.py`** - Complete scoring logic with:
  - Hardcoded normalization thresholds from literature
  - Weighted aggregation formulas for 4 sub-scores
  - Daily score computation
  - All constants are tunable but formulas are production-ready

- **`app/models.py`** - Pydantic data models (no changes needed)
- **`app/storage.py`** - JSON persistence (no changes needed)
- **`app/jobs.py`** - Job tracking (no changes needed)
- **`app/main.py`** - FastAPI endpoints (no changes needed)

## Development Notes

- All mock functions have `# TODO: replace with real model` comments
- Mock processing times simulate real analysis (1-2 seconds per modality)
- Seed data uses real scoring logic with synthetic raw features
- CORS is configured for `http://localhost:3000` (frontend)
- No database required - uses JSON file for persistence
- Background tasks run in-process (no Celery/Redis needed)

## Testing

1. Generate seed data: `python -m app.seed`
2. Start server: `uvicorn main:app --reload`
3. Check health: `curl http://localhost:8000/`
4. Get timeline: `curl http://localhost:8000/api/timeline`
5. Upload video: Use frontend or curl with multipart form data