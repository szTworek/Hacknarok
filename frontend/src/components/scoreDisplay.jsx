"use client";

export function scoreColor(score) {
  if (score < 40) return "bg-emerald-300";
  if (score < 60) return "bg-emerald-400";
  if (score < 80) return "bg-emerald-500";
  return "bg-emerald-700";
}

export function scoreTextColor(score) {
  if (score < 40) return "text-emerald-500";
  if (score < 60) return "text-emerald-600";
  if (score < 80) return "text-emerald-700";
  return "text-emerald-900";
}

export function ProgressBar({ label, value }) {
  return (
    <div>
      <div className="mb-1 flex justify-between text-xs text-slate-500">
        <span>{label}</span>
        <span className="font-mono text-slate-700">{value}</span>
      </div>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-emerald-100">
        <div className={`h-full ${scoreColor(value)}`} style={{ width: `${value}%` }} />
      </div>
    </div>
  );
}

export function Field({ label, value }) {
  return (
    <div className="flex justify-between border-b border-emerald-100 py-2 text-xs">
      <span className="text-slate-500">{label}</span>
      <span className="font-mono text-slate-800">{value}</span>
    </div>
  );
}

function SectionCard({ title, accentClassName, children }) {
  return (
    <div className="rounded-2xl border border-emerald-100 bg-white p-4 shadow-sm">
      <h4 className={`mb-3 text-xs font-semibold uppercase tracking-[0.22em] ${accentClassName}`}>
        {title}
      </h4>
      {children}
    </div>
  );
}

export function RecordDetails({ record }) {
  return (
    <>
      <div className="mb-6 grid gap-4 lg:grid-cols-[0.9fr_1.1fr]">
        <div className="rounded-[1.5rem] border border-emerald-100 bg-gradient-to-br from-emerald-50 via-white to-emerald-100/60 p-5 text-center">
          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
            Daily Score
          </p>
          <p className={`text-6xl font-bold ${scoreTextColor(record.daily_score)}`}>
            {record.daily_score}
          </p>
          <p className="mt-3 text-sm text-slate-600">
            Syntetyczny wynik codziennego dobrostanu wyliczony z analizy wideo, audio i tekstu.
          </p>
        </div>

        <div className="rounded-[1.5rem] border border-emerald-100 bg-emerald-50/60 p-5">
          <h3 className="mb-4 text-sm font-semibold uppercase tracking-[0.2em] text-emerald-800">
            Sub-score
          </h3>
          <div className="space-y-4">
            <ProgressBar label="Fatigue" value={record.fatigue} />
            <ProgressBar label="Stress" value={record.stress} />
            <ProgressBar label="Cognitive Load" value={record.cognitive_load} />
            <ProgressBar label="Apathy" value={record.apathy} />
          </div>
        </div>
      </div>

      <div>
        <h3 className="mb-3 text-sm font-semibold uppercase tracking-[0.2em] text-slate-700">
          Raw signals
        </h3>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <SectionCard title="Video" accentClassName="text-emerald-700">
            <Field label="PERCLOS" value={record.raw_features.perclos} />
            <Field label="Blink rate" value={record.raw_features.blink_rate} />
            <Field
              label="Top emotion"
              value={
                Object.entries(record.raw_features.emotion_distribution).sort((a, b) => b[1] - a[1])[0]?.[0] || "-"
              }
            />
          </SectionCard>

          <SectionCard title="Audio" accentClassName="text-teal-700">
            <Field label="Jitter" value={record.raw_features.jitter} />
            <Field label="Shimmer" value={record.raw_features.shimmer} />
            <Field label="F0 variance" value={record.raw_features.f0_variance} />
            <Field label="Speech rate" value={record.raw_features.speech_rate_wpm} />
            <Field label="Arousal" value={record.raw_features.arousal} />
            <Field label="Valence" value={record.raw_features.valence} />
          </SectionCard>

          <SectionCard title="Text" accentClassName="text-lime-700">
            <Field label="Pause ratio" value={record.raw_features.pause_ratio} />
            <Field label="Fillers" value={record.raw_features.filler_count} />
            <Field label="Stress markers" value={record.raw_features.stress_markers} />
            <Field label="Sentiment" value={record.raw_features.sentiment} />
          </SectionCard>
        </div>
      </div>
    </>
  );
}

// Made with Bob
