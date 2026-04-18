"""
In-memory job tracking system for background analysis tasks.

Stores job status and results without requiring a database.
Jobs are identified by timestamp-based IDs.
"""

from typing import Dict, Literal
from app.models import ScoreRecord

JobStatus = Literal["processing", "done", "error"]


class JobTracker:
    """Simple in-memory job status tracker."""
    
    def __init__(self):
        self._jobs: Dict[str, dict] = {}
    
    def create_job(self, job_id: str) -> None:
        """
        Create a new job with 'processing' status.
        
        Args:
            job_id: Unique job identifier (typically timestamp)
        """
        self._jobs[job_id] = {
            "status": "processing",
            "result": None,
            "error": None
        }
    
    def update_status(self, job_id: str, status: JobStatus) -> None:
        """
        Update job status.
        
        Args:
            job_id: Job identifier
            status: New status ("processing", "done", or "error")
        """
        if job_id in self._jobs:
            self._jobs[job_id]["status"] = status
    
    def set_result(self, job_id: str, result: ScoreRecord) -> None:
        """
        Set job result and mark as done.
        
        Args:
            job_id: Job identifier
            result: ScoreRecord with analysis results
        """
        if job_id in self._jobs:
            self._jobs[job_id]["status"] = "done"
            self._jobs[job_id]["result"] = result
    
    def set_error(self, job_id: str, error: str) -> None:
        """
        Set job error and mark as failed.
        
        Args:
            job_id: Job identifier
            error: Error message
        """
        if job_id in self._jobs:
            self._jobs[job_id]["status"] = "error"
            self._jobs[job_id]["error"] = error
    
    def get_job(self, job_id: str) -> dict | None:
        """
        Get job information.
        
        Args:
            job_id: Job identifier
            
        Returns:
            Job dict with status, result, and error fields, or None if not found
        """
        return self._jobs.get(job_id)
    
    def job_exists(self, job_id: str) -> bool:
        """Check if job exists."""
        return job_id in self._jobs


# Global job tracker instance
job_tracker = JobTracker()

 
