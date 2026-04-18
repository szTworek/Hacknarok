"use client";

import { useEffect, useState } from "react";
import { getDay } from "../app/api-client";

function scoreColor(score) {
  if (score < 50) return "bg-red-500";
  if (score < 70) return "bg-yellow-500";
  return "bg-emerald-500";
}

function ProgressBar({ label, value }) {
  return (
    <div>
      <div className="flex justify-between text-xs text-zinc-400 mb-1">
        <span>{label}</span>
        <span className="font-mono">{value}</span>
      </div>
      <div className="h-2 w-full rounded-full bg-zinc-800 overflow-hidden">
        <div
          className={`h-full ${scoreColor(100 - value)}`}
          style={{ width: `${value}%` }}
        />
      </div>
    </div>
  );
}

function Field({ label, value }) {
  return (
    <div className="flex justify-between text-xs py-1 border-b border-zinc-800">
      <span className="text-zinc-400">{label}</span>
      <span className="font-mono text-zinc-200">{value}</span>
    </div>
  );
}

export default function DayDetail({ date, onClose }) {
  const [record, setRecord] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState(null);

  useEffect(() => {
    if (!date) return;
    setLoading(true);
    setErrorMsg(null);
    getDay(date)
      .then((r) => {
        if (r === null) setErrorMsg("brak rekordu");
        setRecord(r);
      })
      .catch((err) => setErrorMsg(err?.message || "fetch failed"))
      .finally(() => setLoading(false));
  }, [date]);

  if (!date) return null;

  return (
    <>
      <div
        className="fixed inset-0 bg-black/50 z-40"
        onClick={onClose}
      />
      <aside className="fixed right-0 top-0 z-50 h-full w-full max-w-md overflow-y-auto border-l border-zinc-800 bg-zinc-950 p-5 shadow-2xl">
        <div className="flex items-start justify-between mb-4">
          <div>
            <p className="text-xs text-zinc-500">Szczegoly dnia</p>
            <h2 className="text-xl font-semibold text-zinc-100">{date}</h2>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-2 text-zinc-400 hover:text-zinc-100 hover:bg-zinc-800 transition-colors"
            aria-label="Close"
          >
            ✕
          </button>
        </div>

        {loading && <p className="text-sm text-zinc-400">Loading...</p>}
        {errorMsg && !loading && <p className="text-sm text-red-400">{errorMsg}</p>}

        {record && (
          <>
            <div className="mb-6 rounded-lg bg-zinc-900 p-4 text-center">
              <p className="text-xs uppercase tracking-wide text-zinc-500 mb-1">Daily Score</p>
              <p className={`text-6xl font-bold ${record.daily_score < 50 ? "text-red-400" : record.daily_score < 70 ? "text-yellow-400" : "text-emerald-400"}`}>
                {record.daily_score}
              </p>
            </div>

            <div className="mb-6 space-y-3">
              <h3 className="text-sm font-semibold text-zinc-200">Sub-score</h3>
              <ProgressBar label="Fatigue" value={record.fatigue} />
              <ProgressBar label="Stress" value={record.stress} />
              <ProgressBar label="Cognitive Load" value={record.cognitive_load} />
              <ProgressBar label="Apathy" value={record.apathy} />
            </div>

            <div>
              <h3 className="text-sm font-semibold text-zinc-200 mb-2">Raw signals</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <h4 className="text-xs font-semibold text-blue-300 mb-1">Video</h4>
                  <Field label="PERCLOS" value={record.raw_features.perclos} />
                  <Field label="Blink rate" value={record.raw_features.blink_rate} />
                  <Field
                    label="Top emotion"
                    value={
                      Object.entries(record.raw_features.emotion_distribution)
                        .sort((a, b) => b[1] - a[1])[0]?.[0] || "-"
                    }
                  />
                </div>
                <div>
                  <h4 className="text-xs font-semibold text-amber-300 mb-1">Audio</h4>
                  <Field label="Jitter" value={record.raw_features.jitter} />
                  <Field label="Shimmer" value={record.raw_features.shimmer} />
                  <Field label="F0 variance" value={record.raw_features.f0_variance} />
                  <Field label="Speech rate" value={record.raw_features.speech_rate_wpm} />
                  <Field label="Arousal" value={record.raw_features.arousal} />
                  <Field label="Valence" value={record.raw_features.valence} />
                </div>
                <div>
                  <h4 className="text-xs font-semibold text-purple-300 mb-1">Text</h4>
                  <Field label="Pause ratio" value={record.raw_features.pause_ratio} />
                  <Field label="Fillers" value={record.raw_features.filler_count} />
                  <Field label="Stress markers" value={record.raw_features.stress_markers} />
                  <Field label="Sentiment" value={record.raw_features.sentiment} />
                </div>
              </div>
            </div>
          </>
        )}
      </aside>
    </>
  );
}
