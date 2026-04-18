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
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-4 flex items-center justify-center text-sm text-zinc-500">
        Nagraj wideo, zeby uruchomic analize.
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-4 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-zinc-100">Status analizy</h2>
        <span className="text-xs font-mono text-zinc-500">{jobId}</span>
      </div>

      {errorMsg && (
        <p className="text-sm text-red-400">Blad: {errorMsg}</p>
      )}

      {status === "processing" && (
        <div className="flex items-center gap-3">
          <div className="h-6 w-6 animate-spin rounded-full border-2 border-zinc-600 border-t-blue-400" />
          <span className="text-sm text-zinc-300">
            {ROTATING_MESSAGES[messageIdx]}
          </span>
        </div>
      )}

      {status === "done" && (
        <p className="text-sm text-emerald-400">Gotowe — wynik dodany do historii.</p>
      )}
    </div>
  );
}
