"""
Seed data generator - creates realistic 45-day dataset for demo.

Run this script before starting the backend to populate the timeline
with historical data.

Usage:
    python -m app.seed
"""

import random
from datetime import datetime, timedelta

from app.models import RawFeatures, ScoreRecord
from app.storage import save_records
from app.pipeline.scoring import aggregate


def generate_raw_features(target_daily_score: int) -> RawFeatures:
    """
    Generate raw features that correlate with target daily score.
    
    Lower daily_score → worse metrics (higher fatigue, stress, etc.)
    Higher daily_score → better metrics
    
    Args:
        target_daily_score: Target score 0-100 to generate features for
        
    Returns:
        RawFeatures with correlated values
    """
    # Normalize target to 0-1 (1 = good, 0 = bad)
    quality = target_daily_score / 100.0
    
    # Generate features that correlate with quality
    # Add some noise for realism
    noise = lambda: random.uniform(-0.1, 0.1)
    
    # Video features
    perclos = 0.15 + (1 - quality) * 0.25 + noise() * 0.05  # Higher = worse
    blink_rate = 12 + quality * 6 + noise() * 2  # Higher = better
    
    # Emotion distribution - more neutral when worse
    neutral_base = 0.4 + (1 - quality) * 0.3
    emotions = {
        "neutral": neutral_base + noise() * 0.1,
        "sad": 0.15 + (1 - quality) * 0.15 + noise() * 0.05,
        "fear": 0.05 + (1 - quality) * 0.1 + noise() * 0.03,
        "anger": 0.05 + (1 - quality) * 0.08 + noise() * 0.03,
        "happy": 0.15 + quality * 0.2 + noise() * 0.05,
    }
    # Normalize to sum to 1.0
    total = sum(emotions.values())
    emotions = {k: max(0, v / total) for k, v in emotions.items()}
    
    # Audio features
    jitter = 0.004 + (1 - quality) * 0.008 + noise() * 0.002  # Higher = worse
    shimmer = 0.025 + (1 - quality) * 0.045 + noise() * 0.01  # Higher = worse
    f0_variance = 20 + quality * 20 + noise() * 5  # Higher = better
    speech_rate = 120 + quality * 30 + noise() * 10  # Higher = better
    arousal = 0.4 + (1 - quality) * 0.3 + noise() * 0.1  # Higher = worse (stress)
    valence = -0.2 + quality * 0.6 + noise() * 0.15  # Higher = better
    
    # Text features
    pause_ratio = 0.2 + (1 - quality) * 0.2 + noise() * 0.05  # Higher = worse
    filler_count = int(3 + (1 - quality) * 10 + noise() * 3)  # Higher = worse
    stress_markers = 0.15 + (1 - quality) * 0.4 + noise() * 0.1  # Higher = worse
    sentiment = -0.3 + quality * 0.7 + noise() * 0.15  # Higher = better
    
    # Clamp values to valid ranges
    return RawFeatures(
        perclos=max(0.1, min(0.6, perclos)),
        blink_rate=max(5, min(20, blink_rate)),
        emotion_distribution=emotions,
        jitter=max(0.002, min(0.02, jitter)),
        shimmer=max(0.015, min(0.1, shimmer)),
        f0_variance=max(10, min(50, f0_variance)),
        speech_rate_wpm=max(100, min(170, speech_rate)),
        arousal=max(0.2, min(0.9, arousal)),
        valence=max(-0.5, min(0.7, valence)),
        pause_ratio=max(0.1, min(0.5, pause_ratio)),
        filler_count=max(0, min(20, filler_count)),
        stress_markers=max(0.0, min(1.0, stress_markers)),
        sentiment=max(-0.6, min(0.8, sentiment)),
    )


def generate_seed_data(days: int = 45) -> list[ScoreRecord]:
    """
    Generate seed dataset with realistic patterns.
    
    Patterns:
    - Baseline around 72
    - Mondays: worse (-8 to -15)
    - Weekends: better (+5 to +10)
    - Gaussian noise σ=6
    - Occasional "bad days" every ~10 days (-20 to -25)
    
    Args:
        days: Number of days to generate (default 45)
        
    Returns:
        List of ScoreRecord objects
    """
    records = []
    today = datetime.now().date()
    
    # Track last bad day to space them out
    last_bad_day = -15
    
    for i in range(days):
        # Calculate date (going backwards from today)
        date = today - timedelta(days=days - i - 1)
        date_str = date.strftime("%Y-%m-%d")
        
        # Base score
        base_score = 72
        
        # Day of week effects
        weekday = date.weekday()  # 0=Monday, 6=Sunday
        if weekday == 0:  # Monday
            base_score += random.uniform(-15, -8)
        elif weekday in [5, 6]:  # Weekend
            base_score += random.uniform(5, 10)
        
        # Gaussian noise
        base_score += random.gauss(0, 6)
        
        # Occasional bad days (every ~10 days)
        if i - last_bad_day >= 8 and random.random() < 0.3:
            base_score += random.uniform(-25, -20)
            last_bad_day = i
        
        # Clamp to valid range
        target_score = int(max(20, min(95, base_score)))
        
        # Generate correlated raw features
        raw_features = generate_raw_features(target_score)
        
        # Use real scoring logic to compute final scores
        record = aggregate(raw_features, date_str)
        
        records.append(record)
    
    return records


def main():
    """Generate and save seed data."""
    print("Generating 45 days of seed data...")
    records = generate_seed_data(45)
    
    print(f"Generated {len(records)} records")
    print(f"Date range: {records[0].date} to {records[-1].date}")
    print(f"Score range: {min(r.daily_score for r in records)} to {max(r.daily_score for r in records)}")
    print(f"Average score: {sum(r.daily_score for r in records) / len(records):.1f}")
    
    print("\nSaving to data/scores.json...")
    save_records(records)
    
    print("✓ Seed data generated successfully!")
    print("\nYou can now start the backend with:")
    print("  uvicorn app.main:app --reload")


if __name__ == "__main__":
    main()

 
