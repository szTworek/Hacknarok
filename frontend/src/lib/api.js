/**
 * API client for backend communication.
 * 
 * All API calls go through this module for consistency.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Upload video for analysis.
 * 
 * @param {File} videoFile - Video file to upload
 * @returns {Promise<{job_id: string, status: string}>}
 */
export async function uploadVideo(videoFile) {
  const formData = new FormData();
  formData.append('video', videoFile);

  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Upload failed: ${response.statusText}`);
  }

  return response.json();
}

/**
 * Get job status.
 * 
 * @param {string} jobId - Job identifier
 * @returns {Promise<{job_id: string, status: string, result: object|null, error: string|null}>}
 */
export async function getJobStatus(jobId) {
  const response = await fetch(`${API_BASE_URL}/api/status/${jobId}`);

  if (!response.ok) {
    throw new Error(`Failed to get job status: ${response.statusText}`);
  }

  return response.json();
}

/**
 * Get timeline data (all records).
 * 
 * @returns {Promise<{records: Array}>}
 */
export async function getTimeline() {
  const response = await fetch(`${API_BASE_URL}/api/timeline`);

  if (!response.ok) {
    throw new Error(`Failed to get timeline: ${response.statusText}`);
  }

  return response.json();
}

/**
 * Get detailed data for a specific day.
 * 
 * @param {string} date - Date in YYYY-MM-DD format
 * @returns {Promise<object>} ScoreRecord for the day
 */
export async function getDayDetail(date) {
  const response = await fetch(`${API_BASE_URL}/api/day/${date}`);

  if (!response.ok) {
    if (response.status === 404) {
      return null;
    }
    throw new Error(`Failed to get day detail: ${response.statusText}`);
  }

  return response.json();
}

 
