/**
 * Mirror typow Pydantic z backendu (app/models.py).
 * JSDoc zamiast TypeScript zeby pasowalo do czystego JS setupu.
 *
 * @typedef {Object} RawFeatures
 * @property {number} perclos
 * @property {number} blink_rate
 * @property {Object.<string, number>} emotion_distribution
 * @property {number} jitter
 * @property {number} shimmer
 * @property {number} f0_variance
 * @property {number} speech_rate_wpm
 * @property {number} arousal
 * @property {number} valence
 * @property {number} pause_ratio
 * @property {number} filler_count
 * @property {number} stress_markers
 * @property {number} sentiment
 */

/**
 * @typedef {Object} Traits
 * @property {number} positivity           0..1 — mean valence
 * @property {number} energy               0..1 — mean arousal
 * @property {number} engagement           0..1 — speech-rate / 150 clamped
 * @property {number} focus                0..1 — EAR + blink factor
 * @property {number} emotional_stability  0..1 — 1 - (anger+fear+disgust+sad)/total
 * @property {number} expressiveness       0..1 — (happy+surprise)/total
 * @property {number} fatigue              0..1 — blink factor based
 * @property {Object.<string, number>} emotion_distribution_8 raw 8-class distribution
 * @property {Object.<string, number>} mental_distribution    raw MentalRoBERTa distribution
 */

/**
 * @typedef {Object} ScoreRecord
 * @property {string} date                ISO YYYY-MM-DD
 * @property {number} daily_score         0-100
 * @property {number} fatigue             0-100
 * @property {number} stress              0-100
 * @property {number} cognitive_load      0-100
 * @property {number} apathy              0-100
 * @property {RawFeatures} raw_features
 * @property {Traits|null} [traits]
 */

/**
 * @typedef {Object} JobStatus
 * @property {string} job_id
 * @property {"processing"|"done"|"error"} status
 * @property {ScoreRecord|null} [result]
 * @property {string|null} [error]
 */

/**
 * @typedef {Object} DailyQuestionSet
 * @property {string} date                 ISO YYYY-MM-DD
 * @property {string[]} questions          zawsze 3 pytania
 * @property {string|null} [answer_summary] opisowe streszczenie calego dnia
 */

export {};
