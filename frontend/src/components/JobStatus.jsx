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
      <div className="card p-5 flex items-center justify-center text-sm text-[var(--subtle)]">
        Nagraj wideo, zeby uruchomic analize.
      </div>
    );
  }

  return (
    <div className="card p-5 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h2 className="font-serif-display text-xl font-semibold text-[var(--foreground)]">
          Status analizy
        </h2>
        <span className="text-xs font-mono text-[var(--subtle)]">{jobId}</span>
      </div>

      {errorMsg && (
        <p className="text-sm text-[#c06450]">Blad: {errorMsg}</p>
      )}

      {status === "processing" && (
        <div className="flex items-center gap-3">
          <div className="h-6 w-6 animate-spin rounded-full border-2 border-[var(--border)] border-t-[var(--accent-blue)]" />
          <span className="text-sm text-[var(--foreground)]">
            {ROTATING_MESSAGES[messageIdx]}
          </span>
        </div>
      )}

      {status === "done" && (
        <p className="text-sm text-[#5fa683]">Gotowe — wynik dodany do historii.</p>
      )}
    </div>
  );
}
