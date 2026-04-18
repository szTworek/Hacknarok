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

  if (!jobId) return null;

  return (
    <div className="card p-5 flex flex-col gap-3 animate-fade-in">
      <div className="flex items-center justify-between">
        <h2 className="font-serif-display text-xl font-semibold text-[var(--foreground)]">
          Analyzing
        </h2>
        <span className="text-xs font-mono text-[var(--subtle)]">{jobId}</span>
      </div>

      <div className="aspect-video w-full overflow-hidden rounded-xl border-[3px] border-[#1f1d1a] shadow-[6px_6px_0_0_#1f1d1a] bg-[#1f1d1a] flex flex-col items-center justify-center gap-4 px-4 text-center">
        {status === "processing" && (
          <>
            <div className="h-12 w-12 animate-spin rounded-full border-4 border-[var(--border)] border-t-[var(--accent-blue)]" />
            <span
              key={messageIdx}
              className="text-base md:text-lg text-[var(--surface)] animate-fade-in"
            >
              {ROTATING_MESSAGES[messageIdx]}
            </span>
          </>
        )}

        {status === "done" && (
          <div className="flex flex-col items-center gap-3 success-feedback">
            <div className="text-5xl">✓</div>
            <span className="text-base md:text-lg text-[var(--accent-green)] font-semibold">
              Analysis Complete!
            </span>
            <span className="text-sm text-[var(--surface)]">
              Opening summary…
            </span>
          </div>
        )}

        {errorMsg && (
          <span className="text-sm text-[#f0b39e] animate-fade-in">
            Error: {errorMsg}
          </span>
        )}
      </div>
    </div>
  );
}
