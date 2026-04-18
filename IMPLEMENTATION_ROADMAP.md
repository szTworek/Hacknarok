# Implementation Roadmap - Mock Locations & Next Steps

This document lists all locations where mock implementations need to be replaced with real ML models.

## 🎯 Quick Reference

**Total Mock Locations:** 5 files
**Estimated Implementation Time:** 8-12 days
**Priority Order:** Video → Audio → Text → Integration

---

## 📍 Mock Location #1: Video Analysis

**File:** `backend/app/pipeline/video_analysis.py`  
**Function:** `analyze_video(frames_dir: str | None = None) -> dict`  
**Line:** 35 (comment: `# TODO: replace with real model`)

### Current Behavior
- Sleeps 1.5 seconds to simulate processing
- Returns random values:
  - `perclos`: 0.15-0.45
  - `blink_rate`: 6-18 blinks/min
  - `emotion_distribution`: random distribution over 5 emotions

### Required Implementation

#### Dependencies to Install
```bash
pip install mediapipe opencv-python deepface
```

#### Implementation Steps

1. **Extract frames from video** (if not already done by runner)
   ```python
   import cv2
   cap = cv2.VideoCapture(video_path)
   # Extract at 5 FPS
   ```

2. **Face Detection & Landmarks**
   ```python
   import mediapipe as mp
   mp_face_mesh = mp.solutions.face_mesh
   
   with mp_face_mesh.FaceMesh(
       max_num_faces=1,
       refine_landmarks=True,
       min_detection_confidence=0.5,
       min_tracking_confidence=0.5
   ) as face_mesh:
       # Process each frame
       results = face_mesh.process(frame)
       landmarks = results.multi_face_landmarks[0]
   ```

3. **Calculate Eye Aspect Ratio (EAR)**
   ```python
   def calculate_ear(eye_landmarks):
       # Vertical distances
       v1 = distance(eye_landmarks[1], eye_landmarks[5])
       v2 = distance(eye_landmarks[2], eye_landmarks[4])
       # Horizontal distance
       h = distance(eye_landmarks[0], eye_landmarks[3])
       return (v1 + v2) / (2.0 * h)
   
   # Eye landmark indices for MediaPipe Face Mesh:
   # Left eye: [33, 160, 158, 133, 153, 144]
   # Right eye: [362, 385, 387, 263, 373, 380]
   ```

4. **Compute PERCLOS**
   ```python
   ear_threshold = 0.2  # Tunable threshold
   closed_frames = sum(1 for ear in ear_values if ear < ear_threshold)
   perclos = closed_frames / total_frames
   ```

5. **Count Blinks**
   ```python
   # Detect blink when EAR drops below threshold then rises
   blinks = 0
   was_closed = False
   for ear in ear_values:
       if ear < ear_threshold:
           was_closed = True
       elif was_closed:
           blinks += 1
           was_closed = False
   
   blink_rate = (blinks / video_duration_seconds) * 60  # per minute
   ```

6. **Emotion Recognition**
   ```python
   from deepface import DeepFace
   
   # Analyze representative frames (e.g., every 30th frame)
   emotions = []
   for frame in sample_frames:
       result = DeepFace.analyze(
           frame,
           actions=['emotion'],
           enforce_detection=False
       )
       emotions.append(result[0]['emotion'])
   
   # Average emotion distribution
   emotion_distribution = {
       emotion: sum(e[emotion] for e in emotions) / len(emotions) / 100
       for emotion in ['neutral', 'sad', 'fear', 'angry', 'happy']
   }
   ```

### Expected Output Format
```python
{
    "perclos": 0.234,  # float, 0-1
    "blink_rate": 12.5,  # float, blinks per minute
    "emotion_distribution": {
        "neutral": 0.45,
        "sad": 0.15,
        "fear": 0.08,
        "anger": 0.07,
        "happy": 0.25
    }
}
```

### Testing
- Test with sample 2-minute videos
- Verify PERCLOS correlates with visible fatigue
- Check blink rate is in realistic range (5-20 blinks/min)
- Validate emotion distribution sums to ~1.0

---

## 📍 Mock Location #2: Audio Analysis

**File:** `backend/app/pipeline/audio_analysis.py`  
**Function:** `analyze_audio(audio_path: str | None = None) -> dict`  
**Line:** 37 (comment: `# TODO: replace with real model`)

### Current Behavior
- Sleeps 1.8 seconds to simulate processing
- Returns random values for 6 acoustic features

### Required Implementation

#### Dependencies to Install
```bash
pip install librosa soundfile transformers torch
```

#### Implementation Steps

1. **Load Audio**
   ```python
   import librosa
   y, sr = librosa.load(audio_path, sr=16000)
   ```

2. **Extract Jitter (Pitch Perturbation)**
   ```python
   # Extract pitch using pyin algorithm
   f0, voiced_flag, voiced_probs = librosa.pyin(
       y, fmin=librosa.note_to_hz('C2'),
       fmax=librosa.note_to_hz('C7')
   )
   
   # Calculate jitter (cycle-to-cycle variation)
   f0_clean = f0[~np.isnan(f0)]
   if len(f0_clean) > 1:
       periods = 1 / f0_clean
       period_diffs = np.abs(np.diff(periods))
       jitter = np.mean(period_diffs) / np.mean(periods)
   ```

3. **Extract Shimmer (Amplitude Perturbation)**
   ```python
   # Calculate amplitude envelope
   amplitude = np.abs(librosa.stft(y))
   amplitude_db = librosa.amplitude_to_db(amplitude)
   
   # Shimmer: cycle-to-cycle amplitude variation
   frame_amplitudes = np.mean(amplitude_db, axis=0)
   amp_diffs = np.abs(np.diff(frame_amplitudes))
   shimmer = np.mean(amp_diffs) / np.mean(np.abs(frame_amplitudes))
   ```

4. **Calculate F0 Variance**
   ```python
   f0_variance = np.var(f0_clean)
   ```

5. **Estimate Speech Rate**
   ```python
   # Detect speech segments using energy threshold
   rms = librosa.feature.rms(y=y)[0]
   threshold = np.mean(rms) * 0.5
   speech_frames = rms > threshold
   
   # Count syllables (approximate from energy peaks)
   from scipy.signal import find_peaks
   peaks, _ = find_peaks(rms, height=threshold, distance=sr//10)
   syllables = len(peaks)
   
   # Estimate words (syllables / 1.5 average)
   words = syllables / 1.5
   duration_minutes = len(y) / sr / 60
   speech_rate_wpm = words / duration_minutes
   ```

6. **Predict Arousal/Valence**
   ```python
   from transformers import Wav2Vec2Processor, Wav2Vec2ForSequenceClassification
   import torch
   
   # Load emotion model (e.g., ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition)
   processor = Wav2Vec2Processor.from_pretrained("ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition")
   model = Wav2Vec2ForSequenceClassification.from_pretrained("ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition")
   
   # Process audio
   inputs = processor(y, sampling_rate=sr, return_tensors="pt", padding=True)
   
   with torch.no_grad():
       logits = model(**inputs).logits
   
   # Map emotions to arousal/valence
   # (This mapping depends on the specific model used)
   predicted_emotion = torch.argmax(logits, dim=-1).item()
   
   # Example mapping (adjust based on model):
   emotion_to_arousal_valence = {
       0: (0.3, 0.2),   # sad: low arousal, negative valence
       1: (0.7, -0.3),  # angry: high arousal, negative valence
       2: (0.8, 0.6),   # happy: high arousal, positive valence
       # ... etc
   }
   arousal, valence = emotion_to_arousal_valence.get(predicted_emotion, (0.5, 0.0))
   ```

### Expected Output Format
```python
{
    "jitter": 0.0082,  # float, typically 0.003-0.015
    "shimmer": 0.045,  # float, typically 0.02-0.08
    "f0_variance": 28.3,  # float, Hz
    "speech_rate_wpm": 135.2,  # float, words per minute
    "arousal": 0.52,  # float, 0-1
    "valence": 0.15  # float, -1 to 1
}
```

### Testing
- Test with various speech samples
- Verify jitter/shimmer in expected ranges
- Check speech rate against manual count
- Validate arousal/valence correlate with perceived emotion

---

## 📍 Mock Location #3: Text Analysis

**File:** `backend/app/pipeline/text_analysis.py`  
**Function:** `analyze_text(transcript: str | None = None) -> dict`  
**Line:** 37 (comment: `# TODO: replace with real model`)

### Current Behavior
- Sleeps 1.2 seconds to simulate processing
- Returns random values for 4 linguistic features

### Required Implementation

#### Dependencies to Install
```bash
pip install openai-whisper transformers torch nltk
```

#### Implementation Steps

1. **Transcribe Audio** (if transcript not provided)
   ```python
   import whisper
   
   model = whisper.load_model("base")  # or "small", "medium", "large"
   result = model.transcribe(audio_path, language="en")
   transcript = result["text"]
   segments = result["segments"]  # For timing information
   ```

2. **Calculate Pause Ratio**
   ```python
   # Use Whisper segments for timing
   total_duration = segments[-1]["end"]
   speech_duration = sum(seg["end"] - seg["start"] for seg in segments)
   pause_duration = total_duration - speech_duration
   pause_ratio = pause_duration / total_duration
   ```

3. **Count Filler Words**
   ```python
   import re
   
   fillers = [
       r'\bum\b', r'\buh\b', r'\blike\b', r'\byou know\b',
       r'\bI mean\b', r'\bsort of\b', r'\bkind of\b',
       r'\bbasically\b', r'\bactually\b'
   ]
   
   filler_count = 0
   transcript_lower = transcript.lower()
   for filler in fillers:
       filler_count += len(re.findall(filler, transcript_lower))
   ```

4. **Detect Stress Markers**
   ```python
   import nltk
   from nltk.tokenize import word_tokenize
   
   # Download required NLTK data
   nltk.download('punkt')
   nltk.download('averaged_perceptron_tagger')
   
   tokens = word_tokenize(transcript.lower())
   
   # Stress indicators
   negative_words = ['not', 'never', 'no', 'nothing', 'nobody', 'nowhere', 
                     'difficult', 'hard', 'impossible', 'can\'t', 'won\'t']
   uncertainty_words = ['maybe', 'perhaps', 'possibly', 'might', 'could',
                        'unsure', 'don\'t know', 'not sure']
   
   # Count occurrences
   negative_count = sum(1 for token in tokens if token in negative_words)
   uncertainty_count = sum(1 for token in tokens if token in uncertainty_words)
   
   # Detect repetitions
   repetitions = sum(1 for i in range(len(tokens)-1) if tokens[i] == tokens[i+1])
   
   # Normalize to 0-1 scale
   total_words = len(tokens)
   stress_markers = (negative_count + uncertainty_count + repetitions) / total_words
   stress_markers = min(1.0, stress_markers * 10)  # Scale up and cap at 1.0
   ```

5. **Compute Sentiment**
   ```python
   from transformers import pipeline
   
   # Use MentalRoBERTa or similar sentiment model
   sentiment_analyzer = pipeline(
       "sentiment-analysis",
       model="mental/mental-roberta-base"  # or another suitable model
   )
   
   # Analyze sentiment
   result = sentiment_analyzer(transcript[:512])[0]  # Truncate if needed
   
   # Convert to -1 to 1 scale
   if result['label'] == 'POSITIVE':
       sentiment = result['score']
   else:
       sentiment = -result['score']
   ```

### Expected Output Format
```python
{
    "pause_ratio": 0.32,  # float, 0-1
    "filler_count": 8,  # int
    "stress_markers": 0.41,  # float, 0-1
    "sentiment": -0.12  # float, -1 to 1
}
```

### Testing
- Test with various speech samples
- Manually verify filler counts
- Check pause ratio against audio duration
- Validate sentiment matches perceived tone

---

## 📍 Mock Location #4: Pipeline Runner

**File:** `backend/app/pipeline/runner.py`  
**Lines:** 28-32 (comment: `# TODO hackathon: Extract audio and frames using ffmpeg`)

### Current Behavior
- Skips extraction step
- Passes `None` to all analysis functions

### Required Implementation

#### Dependencies to Install
```bash
pip install ffmpeg-python
# Also requires ffmpeg binary installed on system:
# macOS: brew install ffmpeg
# Ubuntu: apt-get install ffmpeg
# Windows: download from ffmpeg.org
```

#### Implementation Steps

1. **Extract Audio**
   ```python
   import ffmpeg
   import os
   from pathlib import Path
   
   # Create temp directory for extracted files
   temp_dir = Path(video_path).parent / f"temp_{job_id}"
   temp_dir.mkdir(exist_ok=True)
   
   audio_path = temp_dir / "audio.wav"
   
   # Extract audio using ffmpeg
   try:
       (
           ffmpeg
           .input(video_path)
           .output(
               str(audio_path),
               acodec='pcm_s16le',  # 16-bit PCM
               ac=1,  # Mono
               ar='16000'  # 16kHz sample rate
           )
           .overwrite_output()
           .run(capture_stdout=True, capture_stderr=True)
       )
   except ffmpeg.Error as e:
       print(f"Error extracting audio: {e.stderr.decode()}")
       raise
   ```

2. **Extract Frames**
   ```python
   frames_dir = temp_dir / "frames"
   frames_dir.mkdir(exist_ok=True)
   
   # Extract frames at 5 FPS
   try:
       (
           ffmpeg
           .input(video_path)
           .filter('fps', fps=5)
           .output(
               str(frames_dir / 'frame_%04d.jpg'),
               **{'qscale:v': 2}  # Quality setting
           )
           .overwrite_output()
           .run(capture_stdout=True, capture_stderr=True)
       )
   except ffmpeg.Error as e:
       print(f"Error extracting frames: {e.stderr.decode()}")
       raise
   ```

3. **Update Pipeline Calls**
   ```python
   # Replace None with actual paths
   video_results = video_analysis.analyze_video(str(frames_dir))
   audio_results = audio_analysis.analyze_audio(str(audio_path))
   
   # For text analysis, pass audio path (Whisper will transcribe)
   text_results = text_analysis.analyze_text(audio_path=str(audio_path))
   ```

4. **Cleanup**
   ```python
   import shutil
   
   # After pipeline completes, clean up temp files
   try:
       shutil.rmtree(temp_dir)
   except Exception as e:
       print(f"Warning: Failed to cleanup temp files: {e}")
   ```

### Testing
- Test with various video formats (webm, mp4, avi)
- Verify extracted audio is 16kHz mono WAV
- Check frames are extracted at 5 FPS
- Ensure cleanup happens even on errors

---

## 📍 Mock Location #5: Dependencies

**File:** `backend/requirements.txt`  
**Lines:** 7-14 (comment block with TODO)

### Current State
```txt
# TODO hackathon: Add ML dependencies when implementing real models:
# torch>=2.0.0
# openai-whisper
# mediapipe
# deepface
# librosa
# transformers
# opencv-python
# ffmpeg-python
```

### Required Action
Uncomment and install all dependencies:

```txt
fastapi==0.136.0
uvicorn[standard]==0.44.0
pydantic==2.13.2
python-multipart==0.0.26
python-dotenv==1.2.2

# ML Dependencies
torch>=2.0.0
openai-whisper
mediapipe
deepface
librosa
transformers
opencv-python
ffmpeg-python
soundfile
nltk
scipy
```

### Installation Notes
- Total size: ~5-8 GB (mostly PyTorch and models)
- Consider using GPU version of PyTorch for faster processing
- Some models will download on first use (Whisper, transformers)

---

## 🚀 Implementation Priority

### Phase 1: Foundation (Day 1)
1. Install all dependencies
2. Test ffmpeg extraction (Mock Location #4)
3. Verify pipeline can pass real paths to analysis functions

### Phase 2: Video Analysis (Days 2-3)
1. Implement MediaPipe face detection (Mock Location #1)
2. Calculate PERCLOS and blink rate
3. Add DeepFace emotion recognition
4. Test with sample videos

### Phase 3: Audio Analysis (Days 4-5)
1. Implement Librosa feature extraction (Mock Location #2)
2. Add speech rate estimation
3. Integrate Wav2Vec2 for arousal/valence
4. Test with sample audio

### Phase 4: Text Analysis (Days 6-7)
1. Implement Whisper transcription (Mock Location #3)
2. Add linguistic feature extraction
3. Integrate sentiment analysis
4. Test with sample transcripts

### Phase 5: Integration & Tuning (Days 8-9)
1. Connect all components
2. Test full pipeline end-to-end
3. Tune scoring thresholds in `scoring.py`
4. Optimize performance

### Phase 6: Polish (Days 10-12)
1. Error handling and edge cases
2. Performance optimization
3. Documentation updates
4. User testing

---

## 📊 Success Metrics

- [ ] PERCLOS values correlate with visible fatigue
- [ ] Blink rate in realistic range (5-20/min)
- [ ] Emotion distribution matches perceived emotions
- [ ] Jitter/shimmer in expected ranges (literature values)
- [ ] Speech rate matches manual word count (±10%)
- [ ] Arousal/valence correlate with audio tone
- [ ] Filler count matches manual count (±2)
- [ ] Sentiment matches perceived tone
- [ ] Full pipeline completes in <30 seconds for 2-min video
- [ ] Daily scores show realistic variation patterns

---

## 🔧 Tuning Parameters

After implementation, these parameters may need adjustment:

### Video Analysis
- `ear_threshold`: 0.2 (eye closure threshold)
- `blink_min_frames`: 2 (minimum frames for blink detection)

### Audio Analysis
- `jitter_normalization`: Adjust based on dataset statistics
- `shimmer_normalization`: Adjust based on dataset statistics
- `speech_energy_threshold`: 0.5 * mean_rms

### Text Analysis
- `filler_words_list`: Add/remove based on target population
- `stress_marker_scale`: 10 (multiplier for normalization)

### Scoring (in `scoring.py`)
- All threshold constants (PERCLOS_NORMAL, JITTER_HIGH, etc.)
- All weight dictionaries (FATIGUE_WEIGHTS, STRESS_WEIGHTS, etc.)
- DAILY_SCORE_WEIGHTS

---

## 📚 Additional Resources

### Research Papers
- PERCLOS: Wierwille & Ellsworth (1994)
- Jitter/Shimmer: Farrús et al. (2007)
- Arousal/Valence: Russell's Circumplex Model (1980)
- Stress Markers: Pennebaker et al. (2015) - LIWC

### Model Documentation
- MediaPipe: https://google.github.io/mediapipe/
- Whisper: https://github.com/openai/whisper
- DeepFace: https://github.com/serengil/deepface
- Wav2Vec2: https://huggingface.co/docs/transformers/model_doc/wav2vec2

### Datasets for Testing
- RAVDESS: Audio-visual emotion dataset
- IEMOCAP: Multimodal emotion dataset
- AVEC: Depression and emotion challenge datasets

---

## ✅ Completion Checklist

- [ ] All 5 mock locations implemented
- [ ] All dependencies installed
- [ ] Unit tests for each analysis function
- [ ] Integration tests for full pipeline
- [ ] Performance benchmarks documented
- [ ] Scoring thresholds tuned
- [ ] Error handling complete
- [ ] Documentation updated
- [ ] User testing completed
- [ ] Production deployment ready

---

**Last Updated:** 2026-04-18  
**Status:** Ready for implementation  
**Estimated Completion:** 8-12 days with 1 developer