# Psychophysical Analysis System

A hackathon-ready skeleton for analyzing psychophysical states from 2-minute video recordings. The system extracts visual, acoustic, and linguistic features to compute daily wellness scores.

## 🎯 Project Status

**This is a SKELETON implementation** with mocked ML models. The architecture is production-ready, but all video/audio/text analysis functions return random values. See [Known Mocks](#known-mocks) section for implementation roadmap.

## 🚀 Quick Start

### 1. Backend Setup

```bash
cd backend
pip install -r requirements.txt
python -m app.seed  # Generate 45 days of demo data
uvicorn main:app --reload
```

Backend runs on http://localhost:8000

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on http://localhost:3000

### 3. Test the System

1. Open http://localhost:3000
2. You should see a heatmap with 45 days of seed data
3. Click "Start Recording" to test video capture
4. After 2 minutes (or manual stop after 10s), click "Analyze"
5. Watch the analysis progress and see the new dot appear on the heatmap
6. Click any day to see detailed breakdown

## 📁 Project Structure

```
.
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── main.py            # API endpoints
│   │   ├── models.py          # Pydantic data models
│   │   ├── storage.py         # JSON file persistence
│   │   ├── jobs.py            # Job tracking
│   │   ├── seed.py            # Demo data generator
│   │   └── pipeline/
│   │       ├── video_analysis.py    # MOCK: Video features
│   │       ├── audio_analysis.py    # MOCK: Audio features
│   │       ├── text_analysis.py     # MOCK: Text features
│   │       ├── scoring.py           # REAL: Score aggregation
│   │       └── runner.py            # Pipeline orchestrator
│   ├── data/
│   │   └── scores.json        # Persisted records
│   └── recordings/            # Uploaded videos
│
└── frontend/                   # Next.js 16 frontend
    ├── src/
    │   ├── app/
    │   │   ├── page.js        # Main dashboard
    │   │   └── layout.js      # Root layout
    │   ├── components/
    │   │   ├── Recorder.jsx   # Video recording
    │   │   ├── JobStatus.jsx  # Analysis status
    │   │   ├── Heatmap.jsx    # Calendar heatmap
    │   │   ├── TrendChart.jsx # Sub-score trends
    │   │   └── DayDetail.jsx  # Detailed breakdown
    │   └── lib/
    │       └── api.js         # API client
    └── package.json
```

## 🎨 Features

### Backend
- ✅ FastAPI with async support
- ✅ Pydantic v2 data models
- ✅ Background task processing
- ✅ JSON file persistence (no DB needed)
- ✅ CORS enabled for localhost:3000
- ✅ Real scoring logic with literature-based thresholds
- ⚠️ Mocked ML pipeline (video/audio/text analysis)

### Frontend
- ✅ Next.js 16 with App Router
- ✅ TailwindCSS v4 with dark mode
- ✅ MediaRecorder API for video capture
- ✅ Calendar heatmap (react-calendar-heatmap)
- ✅ Trend charts (Recharts)
- ✅ Real-time polling for job status
- ✅ Responsive design

## 🔧 Known Mocks

All files with `# TODO: replace with real model` comments need ML implementation:

### 1. Video Analysis (`backend/app/pipeline/video_analysis.py`)
**Function:** `analyze_video(frames_dir)`

**Current:** Returns random values, sleeps 1.5s

**TODO:** Implement real analysis:
- Use **MediaPipe Face Mesh** for facial landmarks
- Calculate **Eye Aspect Ratio (EAR)** → PERCLOS + blink rate
- Use **DeepFace** for emotion distribution

**Input:** Path to frames directory (5 FPS)

**Output:** `{perclos, blink_rate, emotion_distribution}`

### 2. Audio Analysis (`backend/app/pipeline/audio_analysis.py`)
**Function:** `analyze_audio(audio_path)`

**Current:** Returns random values, sleeps 1.8s

**TODO:** Implement real analysis:
- Use **Librosa** for jitter, shimmer, F0 variance
- Estimate speech rate (words per minute)
- Use **Wav2Vec2** for arousal/valence

**Input:** Path to audio file (WAV)

**Output:** `{jitter, shimmer, f0_variance, speech_rate_wpm, arousal, valence}`

### 3. Text Analysis (`backend/app/pipeline/text_analysis.py`)
**Function:** `analyze_text(transcript)`

**Current:** Returns random values, sleeps 1.2s

**TODO:** Implement real analysis:
- Use **OpenAI Whisper** for transcription
- Analyze pause ratio, filler count, stress markers
- Use **MentalRoBERTa** for sentiment

**Input:** Transcribed text

**Output:** `{pause_ratio, filler_count, stress_markers, sentiment}`

### 4. Pipeline Runner (`backend/app/pipeline/runner.py`)
**Lines 28-32:** Audio/frame extraction

**Current:** Skipped, passes `None` to analysis functions

**TODO:** Implement ffmpeg extraction:
```bash
# Extract audio
ffmpeg -i video.webm -vn -acodec pcm_s16le audio.wav

# Extract frames at 5 FPS
ffmpeg -i video.webm -vf fps=5 frames/frame_%04d.jpg
```

### 5. Dependencies (`backend/requirements.txt`)
**Lines 7-14:** ML dependencies

**Current:** Listed in comments

**TODO:** Uncomment and install:
- `torch>=2.0.0`
- `openai-whisper`
- `mediapipe`
- `deepface`
- `librosa`
- `transformers`
- `opencv-python`
- `ffmpeg-python`

## ✅ NOT Mocked (Production-Ready)

These components are **real implementations**:

- **Scoring Logic** (`backend/app/pipeline/scoring.py`)
  - Hardcoded normalization thresholds from literature
  - Weighted aggregation formulas for 4 sub-scores
  - Daily score computation (100 - weighted avg of sub-scores)
  - All constants are tunable

- **Data Models** (`backend/app/models.py`)
- **Storage Layer** (`backend/app/storage.py`)
- **Job Tracking** (`backend/app/jobs.py`)
- **API Endpoints** (`backend/app/main.py`)
- **All Frontend Components**

## 📊 Data Model

### ScoreRecord
```python
{
  "date": "2026-04-18",
  "daily_score": 72,        # 0-100 (higher = better)
  "fatigue": 35,            # 0-100 (higher = more fatigued)
  "stress": 42,             # 0-100 (higher = more stressed)
  "cognitive_load": 28,     # 0-100 (higher = more loaded)
  "apathy": 18,             # 0-100 (higher = more apathetic)
  "raw_features": {
    # Video
    "perclos": 0.23,
    "blink_rate": 12.5,
    "emotion_distribution": {"neutral": 0.45, "sad": 0.15, ...},
    # Audio
    "jitter": 0.008,
    "shimmer": 0.045,
    "f0_variance": 28.3,
    "speech_rate_wpm": 135.2,
    "arousal": 0.52,
    "valence": 0.15,
    # Text
    "pause_ratio": 0.32,
    "filler_count": 8,
    "stress_markers": 0.41,
    "sentiment": -0.12
  }
}
```

## 🔬 Scoring Formulas

### Sub-Scores (0-100, higher = worse)

**Fatigue** = weighted_avg(perclos, blink_rate, f0_variance)
- Higher PERCLOS → more fatigue
- Lower blink rate → more fatigue
- Lower F0 variance → more fatigue (monotone)

**Stress** = weighted_avg(arousal, jitter, stress_markers)
- Higher arousal → more stress
- Higher jitter → more stress
- More stress markers → more stress

**Cognitive Load** = weighted_avg(pause_ratio, filler_count, speech_rate)
- Higher pause ratio → more load
- More fillers → more load
- Lower speech rate → more load

**Apathy** = weighted_avg(emotion_neutral, valence, sentiment)
- More neutral emotion → more apathy
- Lower valence → more apathy
- Lower sentiment → more apathy

**Daily Score** = 100 - weighted_avg(fatigue, stress, cognitive_load, apathy)
- Range: 0-100 (higher = better state)
- Weights: fatigue 30%, stress 30%, cognitive_load 25%, apathy 15%

## 🧪 Testing

### Backend Tests
```bash
cd backend
python -m app.seed  # Generate test data
uvicorn main:app --reload

# In another terminal
curl http://localhost:8000/
curl http://localhost:8000/api/timeline
```

### Frontend Tests
```bash
cd frontend
npm run dev

# Open http://localhost:3000
# Check browser console for errors
# Test video recording (requires camera/mic permissions)
```

### Integration Test
1. Start backend with seed data
2. Start frontend
3. Verify heatmap shows 45 days
4. Record 2-minute video
5. Verify new dot appears on heatmap
6. Click day to see detailed breakdown

## 📝 API Endpoints

- `GET /` - Health check
- `POST /api/analyze` - Upload video (multipart/form-data)
- `GET /api/status/{job_id}` - Check analysis status
- `GET /api/timeline` - Get all records
- `GET /api/day/{date}` - Get single day detail (YYYY-MM-DD)

## 🎓 Implementation Roadmap

1. **Phase 1: Video Analysis** (2-3 days)
   - Install MediaPipe, DeepFace
   - Implement face detection and landmark extraction
   - Calculate PERCLOS and blink rate
   - Extract emotion distribution

2. **Phase 2: Audio Analysis** (2-3 days)
   - Install Librosa, Wav2Vec2
   - Extract prosodic features (jitter, shimmer, F0)
   - Estimate speech rate
   - Predict arousal/valence

3. **Phase 3: Text Analysis** (2-3 days)
   - Install Whisper, transformers
   - Implement speech-to-text
   - Analyze linguistic patterns
   - Compute sentiment scores

4. **Phase 4: Integration** (1-2 days)
   - Implement ffmpeg extraction
   - Connect all pipelines
   - Tune scoring weights
   - Performance optimization

## 🤝 Contributing

This is a hackathon skeleton. To implement real models:

1. Find the `# TODO: replace with real model` comment
2. Install required dependencies
3. Implement the function with real ML model
4. Test with sample videos
5. Tune thresholds in `scoring.py` if needed

## 📄 License

MIT License - feel free to use for hackathons, research, or production.

## 🙏 Acknowledgments

- Scoring thresholds based on psychophysiology literature
- Mock data patterns simulate realistic daily variations
- Architecture designed for easy ML model integration