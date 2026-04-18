"use client";

import { useEffect, useRef, useState } from "react";
import { getStatus } from "../app/api-client";

const ROTATING_MESSAGES = [
  "Analyzing video...",
  "Analyzing audio...",
  "Analyzing text...",
  "Computing score...",
];

export default function JobStatus({ jobId, onDone }) {
  const [status, setStatus] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);
  const [messageIdx, setMessageIdx] = useState(0);
  const doneRef = useRef(false);

  useEffect(() => {
    if (!jobId) return;
    doneRef.current = false;
    setStatus("processing");
    setErrorMsg(null);
    setMessageIdx(0);

    const poll = setInterval(async () => {
      try {
        const s = await getStatus(jobId);
        setStatus(s.status);
        if (s.status === "done" && !doneRef.current) {
          doneRef.current = true;
          clearInterval(poll);
          clearInterval(rotate);
          onDone?.(s.result);
        } else if (s.status === "error") {
          clearInterval(poll);
          clearInterval(rotate);
          setErrorMsg(s.error || "unknown error");
        }
      } catch (err) {
        setErrorMsg(err?.message || "status fetch failed");
      }
    }, 2000);

    const rotate = setInterval(() => {
      setMessageIdx((i) => (i + 1) % ROTATING_MESSAGES.length);
    }, 2000);

    return () => {
      clearInterval(poll);
      clearInterval(rotate);
    };
  }, [jobId, onDone]);

  if (!jobId) {
    return (
      <div className="flex min-h-full items-center justify-center rounded-[1.75rem] border border-emerald-100 bg-white/85 p-6 text-center shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
            Analysis status
          </p>
          <p className="mt-3 text-sm leading-6 text-slate-600">
            Nagraj wideo, aby uruchomić analizę i śledzić postęp przetwarzania.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4 rounded-[1.75rem] border border-emerald-100 bg-white/85 p-5 shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
            Analysis status
          </p>
          <h2 className="mt-2 text-xl font-semibold text-slate-900">Status analizy</h2>
        </div>
        <span className="rounded-xl border border-emerald-100 bg-emerald-50 px-3 py-2 text-xs font-mono text-emerald-800">
          {jobId}
        </span>
      </div>

      {errorMsg && (
        <p className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          Błąd: {errorMsg}
        </p>
      )}

      {status === "processing" && (
        <div className="rounded-[1.5rem] border border-emerald-100 bg-gradient-to-br from-emerald-50 via-white to-emerald-50/70 p-5">
          <div className="flex items-center gap-4">
            <div className="h-10 w-10 animate-spin rounded-full border-4 border-emerald-100 border-t-emerald-600" />
            <div>
              <p className="text-sm font-medium text-slate-800">{ROTATING_MESSAGES[messageIdx]}</p>
              <p className="mt-1 text-sm text-slate-500">
                Przetwarzamy materiał i przygotowujemy końcowy wynik.
              </p>
            </div>
          </div>
        </div>
      )}

      {status === "done" && (
        <p className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">
          Gotowe — wynik został dodany do historii.
        </p>
      )}
    </div>
  );
}

// Made with Bob
