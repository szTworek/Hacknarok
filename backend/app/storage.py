"""
Storage layer for persisting analysis records to JSON file.

Uses a simple file-based approach with read/write of entire dataset.
No database required for hackathon demo.
"""

import json
import os
from pathlib import Path
from typing import List

from app.models import ScoreRecord

# Path to data file relative to backend root
DATA_DIR = Path(__file__).parent.parent / "data"
SCORES_FILE = DATA_DIR / "scores.json"


def ensure_data_dir():
    """Ensure data directory exists."""
    DATA_DIR.mkdir(exist_ok=True)


def load_records() -> List[ScoreRecord]:
    """
    Load all score records from JSON file.
    
    Returns:
        List of ScoreRecord objects, empty list if file doesn't exist
    """
    ensure_data_dir()
    
    if not SCORES_FILE.exists():
        return []
    
    try:
        with open(SCORES_FILE, 'r') as f:
            data = json.load(f)
            return [ScoreRecord(**record) for record in data.get("records", [])]
    except (json.JSONDecodeError, KeyError) as e:
        print(f"Error loading scores.json: {e}")
        return []


def save_records(records: List[ScoreRecord]):
    """
    Save all score records to JSON file.
    
    Args:
        records: List of ScoreRecord objects to save
    """
    ensure_data_dir()
    
    data = {
        "records": [record.model_dump() for record in records]
    }
    
    with open(SCORES_FILE, 'w') as f:
        json.dump(data, f, indent=2)


def append_record(record: ScoreRecord):
    """
    Append a new record to the dataset.
    
    If a record with the same date exists, it will be replaced.
    
    Args:
        record: ScoreRecord to append
    """
    records = load_records()
    
    # Remove existing record with same date if present
    records = [r for r in records if r.date != record.date]
    
    # Add new record
    records.append(record)
    
    # Sort by date
    records.sort(key=lambda r: r.date)
    
    save_records(records)


def get_record_by_date(date: str) -> ScoreRecord | None:
    """
    Get a single record by date.
    
    Args:
        date: Date string in YYYY-MM-DD format
        
    Returns:
        ScoreRecord if found, None otherwise
    """
    records = load_records()
    
    for record in records:
        if record.date == date:
            return record
    
    return None

 
