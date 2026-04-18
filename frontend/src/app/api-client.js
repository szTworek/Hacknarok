const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function json(res) {
  if (!res.ok) {
    throw new Error(`${res.status} ${res.statusText}`);
  }
  return res.json();
}

/**
 * @param {Blob} blob
 * @returns {Promise<{job_id: string, status: "processing"}>}
 */
export async function postAnalyze(blob) {
  const form = new FormData();
  form.append("video", blob, `recording-${Date.now()}.webm`);
  const res = await fetch(`${API}/api/analyze`, {
    method: "POST",
    body: form,
  });
  return json(res);
}

/**
 * @param {string} jobId
 * @returns {Promise<import("../lib/types.js").JobStatus>}
 */
export async function getStatus(jobId) {
  const res = await fetch(`${API}/api/status/${jobId}`);
  return json(res);
}

/**
 * @returns {Promise<{records: import("../lib/types.js").ScoreRecord[]}>}
 */
export async function getTimeline() {
  const res = await fetch(`${API}/api/timeline`);
  return json(res);
}

/**
 * @param {string} date YYYY-MM-DD
 * @returns {Promise<import("../lib/types.js").ScoreRecord | null>}
 */
export async function getDay(date) {
  const res = await fetch(`${API}/api/day/${date}`);
  if (res.status === 404) return null;
  return json(res);
}

/**
 * @returns {Promise<import("../lib/types.js").DailyQuestionSet>}
 */
export async function getTodayQuestions() {
  const res = await fetch(`${API}/api/questions/today`);
  return json(res);
}

/**
 * @param {string} date YYYY-MM-DD
 * @returns {Promise<import("../lib/types.js").DailyQuestionSet | null>}
 */
export async function getQuestionsByDate(date) {
  const res = await fetch(`${API}/api/questions/${date}`);
  if (res.status === 404) return null;
  return json(res);
}
