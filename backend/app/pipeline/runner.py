"""
Pipeline orchestrator - runs the complete analysis pipeline.

Coordinates video, audio, and text analysis, then aggregates results into scores.
Uses BackgroundTasks for async execution.
"""

from datetime import datetime
from pathlib import Path

from app.models import RawFeatures
from app.pipeline import video_analysis, audio_analysis, text_analysis, scoring
from app.jobs import job_tracker
from app.storage import append_record


def run_pipeline(video_path: str, job_id: str):
    """
    Execute the complete analysis pipeline for a video recording.
    
    This function is designed to run in the background via FastAPI BackgroundTasks.
    
    Pipeline steps:
    1. Extract audio and frames from video (TODO: implement with ffmpeg)
    2. Run video analysis (face detection, emotion recognition)
    3. Run audio analysis (prosodic features, arousal/valence)
    4. Run text analysis (transcription, linguistic features)
    5. Aggregate raw features into scores
    6. Save results to storage
    7. Update job status
    
    Args:
        video_path: Path to uploaded video file
        job_id: Job identifier for status tracking
    """
    try:
        # Update job status
        job_tracker.update_status(job_id, "processing")
        
        # TODO hackathon: Extract audio and frames using ffmpeg
        # Expected commands:
        # - Extract audio: ffmpeg -i {video_path} -vn -acodec pcm_s16le audio.wav
        # - Extract frames: ffmpeg -i {video_path} -vf fps=5 frames/frame_%04d.jpg
        # For now, we skip extraction and pass None to analysis functions
        
        frames_dir = None  # TODO: Path to extracted frames directory
        audio_path = None  # TODO: Path to extracted audio file
        transcript = None  # TODO: Transcribed text from audio
        
        # Run analysis on all modalities (currently mocked)
        print(f"[{job_id}] Running video analysis...")
        video_results = video_analysis.analyze_video(frames_dir)
        
        print(f"[{job_id}] Running audio analysis...")
        audio_results = audio_analysis.analyze_audio(audio_path)
        
        print(f"[{job_id}] Running text analysis...")
        text_results = text_analysis.analyze_text(transcript)
        
        # Combine all raw features
        raw_features = RawFeatures(
            # Video
            perclos=video_results["perclos"],
            blink_rate=video_results["blink_rate"],
            emotion_distribution=video_results["emotion_distribution"],
            # Audio
            jitter=audio_results["jitter"],
            shimmer=audio_results["shimmer"],
            f0_variance=audio_results["f0_variance"],
            speech_rate_wpm=audio_results["speech_rate_wpm"],
            arousal=audio_results["arousal"],
            valence=audio_results["valence"],
            # Text
            pause_ratio=text_results["pause_ratio"],
            filler_count=text_results["filler_count"],
            stress_markers=text_results["stress_markers"],
            sentiment=text_results["sentiment"],
        )
        
        # Aggregate into scores
        print(f"[{job_id}] Computing scores...")
        date = datetime.now().strftime("%Y-%m-%d")
        score_record = scoring.aggregate(raw_features, date)
        
        # Save to storage
        print(f"[{job_id}] Saving results...")
        append_record(score_record)
        
        # Update job with result
        job_tracker.set_result(job_id, score_record)
        print(f"[{job_id}] Pipeline complete! Daily score: {score_record.daily_score}")
        
    except Exception as e:
        print(f"[{job_id}] Pipeline error: {e}")
        job_tracker.set_error(job_id, str(e))

 
