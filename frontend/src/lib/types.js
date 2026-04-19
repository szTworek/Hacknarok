/**
 * Mirror typow Pydantic z backendu (app/models.py).
 * JSDoc zamiast TypeScript zeby pasowalo do czystego JS setupu.
 *
 * @typedef {Object} RawFeatures
 * @property {number} perclos
 * @property {number} blink_rate
 * @property {number} [ear_mean]
 * @property {number} [blink_duration_mean]
 * @property {Object.<string, number>} emotion_distribution
 * @property {Object.<string, number>} [emotion_distribution_8]
 * @property {number} jitter
 * @property {number} shimmer
 * @property {number} f0_variance
 * @property {number} speech_rate_wpm
 * @property {number} arousal
 * @property {number} valence
 * @property {number} pause_ratio
 * @property {number} filler_count
 * @property {number|null} [negative_sentiment]
 * @property {number|null} [cognitive_complexity]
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
