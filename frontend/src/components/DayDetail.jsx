'use client';

/**
 * Day detail panel component.
 * 
 * Shows detailed breakdown of a single day's analysis:
 * - Daily score (large display)
 * - 4 sub-scores as progress bars
 * - Raw features organized by modality (Video/Audio/Text)
 */
export default function DayDetail({ record, onClose }) {
  if (!record) return null;

  const subScores = [
    { key: 'fatigue', label: 'Fatigue', value: record.fatigue, color: 'bg-red-500' },
    { key: 'stress', label: 'Stress', value: record.stress, color: 'bg-orange-500' },
    { key: 'cognitive_load', label: 'Cognitive Load', value: record.cognitive_load, color: 'bg-yellow-500' },
    { key: 'apathy', label: 'Apathy', value: record.apathy, color: 'bg-purple-500' },
  ];

  const raw = record.raw_features;

  return (
    <div className="fixed inset-y-0 right-0 w-full md:w-96 bg-white dark:bg-zinc-900 shadow-2xl overflow-y-auto z-50 transform transition-transform">
      {/* Header */}
      <div className="sticky top-0 bg-white dark:bg-zinc-900 border-b border-zinc-200 dark:border-zinc-800 p-6 flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">
            {record.date}
          </h2>
          <p className="text-sm text-zinc-600 dark:text-zinc-400">Detailed Analysis</p>
        </div>
        <button
          onClick={onClose}
          className="p-2 rounded-lg hover:bg-zinc-100 dark:hover:bg-zinc-800 transition-colors"
        >
          <svg className="w-6 h-6 text-zinc-600 dark:text-zinc-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <div className="p-6 space-y-6">
        {/* Daily Score */}
        <div className="text-center p-6 bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-950 dark:to-blue-900 rounded-lg">
          <div className="text-6xl font-bold text-blue-600 dark:text-blue-400">
            {record.daily_score}
          </div>
          <div className="text-sm text-blue-800 dark:text-blue-300 mt-2">
            Daily Score (0-100)
          </div>
        </div>

        {/* Sub-Scores */}
        <div>
          <h3 className="text-lg font-semibold mb-3 text-zinc-900 dark:text-zinc-50">
            Sub-Scores
          </h3>
          <div className="space-y-3">
            {subScores.map(score => (
              <div key={score.key}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-zinc-700 dark:text-zinc-300">{score.label}</span>
                  <span className="font-semibold text-zinc-900 dark:text-zinc-50">{score.value}/100</span>
                </div>
                <div className="w-full bg-zinc-200 dark:bg-zinc-700 rounded-full h-2">
                  <div
                    className={`${score.color} h-2 rounded-full transition-all`}
                    style={{ width: `${score.value}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Raw Features */}
        <div>
          <h3 className="text-lg font-semibold mb-3 text-zinc-900 dark:text-zinc-50">
            Raw Signals
          </h3>

          {/* Video Modality */}
          <div className="mb-4">
            <h4 className="text-sm font-semibold text-blue-600 dark:text-blue-400 mb-2">
              📹 Video
            </h4>
            <div className="bg-zinc-50 dark:bg-zinc-800 rounded-lg p-3 space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">PERCLOS</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.perclos.toFixed(3)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Blink Rate</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.blink_rate.toFixed(1)} /min</span>
              </div>
              <div>
                <span className="text-zinc-600 dark:text-zinc-400 block mb-1">Emotions</span>
                <div className="grid grid-cols-2 gap-1 text-xs">
                  {Object.entries(raw.emotion_distribution).map(([emotion, value]) => (
                    <div key={emotion} className="flex justify-between">
                      <span className="text-zinc-500 dark:text-zinc-500 capitalize">{emotion}</span>
                      <span className="font-mono text-zinc-700 dark:text-zinc-300">{(value * 100).toFixed(0)}%</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Audio Modality */}
          <div className="mb-4">
            <h4 className="text-sm font-semibold text-green-600 dark:text-green-400 mb-2">
              🎤 Audio
            </h4>
            <div className="bg-zinc-50 dark:bg-zinc-800 rounded-lg p-3 space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Jitter</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.jitter.toFixed(4)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Shimmer</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.shimmer.toFixed(3)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">F0 Variance</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.f0_variance.toFixed(1)} Hz</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Speech Rate</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.speech_rate_wpm.toFixed(0)} wpm</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Arousal</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.arousal.toFixed(2)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Valence</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.valence.toFixed(2)}</span>
              </div>
            </div>
          </div>

          {/* Text Modality */}
          <div>
            <h4 className="text-sm font-semibold text-purple-600 dark:text-purple-400 mb-2">
              💬 Text
            </h4>
            <div className="bg-zinc-50 dark:bg-zinc-800 rounded-lg p-3 space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Pause Ratio</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.pause_ratio.toFixed(2)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Filler Count</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.filler_count}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Stress Markers</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.stress_markers.toFixed(2)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-600 dark:text-zinc-400">Sentiment</span>
                <span className="font-mono text-zinc-900 dark:text-zinc-50">{raw.sentiment.toFixed(2)}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

 
