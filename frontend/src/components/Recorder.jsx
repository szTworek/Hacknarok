"use client";

import { useEffect, useRef, useState } from "react";
import { postAnalyze } from "../app/api-client";

const MAX_SECONDS = 120;
const MIN_SECONDS = 10;

export default function Recorder({ onJobStarted }) {
  const [stream, setStream] = useState(null);
  const [recording, setRecording] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [blob, setBlob] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [permissionError, setPermissionError] = useState(null);
  const [uploading, setUploading] = useState(false);

  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const liveVideoRef = useRef(null);
  const timerRef = useRef(null);

  useEffect(() => {
    return () => {
      if (stream) stream.getTracks().forEach((t) => t.stop());
      if (timerRef.current) clearInterval(timerRef.current);
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function ensureStream() {
    if (stream) return stream;
    try {
      const s = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: true,
      });
      setStream(s);
      if (liveVideoRef.current) {
        liveVideoRef.current.srcObject = s;
      }
      return s;
    } catch (err) {
      setPermissionError(err?.message || "Nie udalo sie uzyskac dostepu do kamery/mikrofonu");
      return null;
    }
  }

  async function startRecording() {
    setBlob(null);
    setPreviewUrl(null);
    setElapsed(0);
    const s = await ensureStream();
    if (!s) return;

    const mr = new MediaRecorder(s, { mimeType: "video/webm" });
    chunksRef.current = [];
    mr.ondataavailable = (e) => {
      if (e.data && e.data.size > 0) chunksRef.current.push(e.data);
    };
    mr.onstop = () => {
      const b = new Blob(chunksRef.current, { type: "video/webm" });
      setBlob(b);
      setPreviewUrl(URL.createObjectURL(b));
    };
    mediaRecorderRef.current = mr;
    mr.start();
    setRecording(true);

    timerRef.current = setInterval(() => {
      setElapsed((prev) => {
        const next = prev + 1;
        if (next >= MAX_SECONDS) {
          stopRecording();
        }
        return next;
      });
    }, 1000);
  }

  function stopRecording() {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
    }
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
    setRecording(false);
  }

  async function handleAnalyze() {
    if (!blob) return;
    setUploading(true);
    try {
      const res = await postAnalyze(blob);
      onJobStarted?.(res.job_id);
      setBlob(null);
      if (previewUrl) URL.revokeObjectURL(previewUrl);
      setPreviewUrl(null);
      setElapsed(0);
    } catch (err) {
      setPermissionError(err?.message || "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  const remaining = MAX_SECONDS - elapsed;
  const mm = String(Math.floor(remaining / 60)).padStart(2, "0");
  const ss = String(remaining % 60).padStart(2, "0");
  const canStop = elapsed >= MIN_SECONDS;

  return (
    <div className="flex flex-col gap-4 rounded-[1.75rem] border border-emerald-100 bg-white/85 p-5 shadow-[0_12px_40px_rgba(22,101,52,0.08)] backdrop-blur">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700">
            Recording
          </p>
          <h2 className="mt-2 text-xl font-semibold text-slate-900">Nagranie wideo (2:00)</h2>
          <p className="mt-1 text-sm text-slate-600">
            Zadbaj o spokojne otoczenie, dobre oświetlenie i stabilne ustawienie kamery.
          </p>
        </div>
        <div className="rounded-2xl border border-emerald-100 bg-emerald-50 px-4 py-3">
          <p className="text-xs uppercase tracking-[0.2em] text-emerald-700">Pozostały czas</p>
          <p className="mt-2 font-mono text-3xl text-emerald-900">
            {recording ? `${mm}:${ss}` : "02:00"}
          </p>
        </div>
      </div>

      <div className="aspect-video w-full overflow-hidden rounded-[1.5rem] border border-emerald-100 bg-slate-950">
        {previewUrl ? (
          <video src={previewUrl} controls className="h-full w-full object-cover" />
        ) : (
          <video
            ref={liveVideoRef}
            autoPlay
            muted
            playsInline
            className="h-full w-full object-cover"
          />
        )}
      </div>

      {permissionError && (
        <p className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {permissionError}
        </p>
      )}

      <div className="flex flex-wrap gap-2">
        {!recording && !blob && (
          <button
            onClick={startRecording}
            className="rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-emerald-500"
          >
            Start recording
          </button>
        )}
        {recording && (
          <button
            onClick={stopRecording}
            disabled={!canStop}
            className="rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-40"
          >
            Stop {!canStop && `(wait ${MIN_SECONDS - elapsed}s)`}
          </button>
        )}
        {blob && !recording && (
          <>
            <button
              onClick={handleAnalyze}
              disabled={uploading}
              className="rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-emerald-500 disabled:opacity-40"
            >
              {uploading ? "Uploading..." : "Analyze"}
            </button>
            <button
              onClick={() => {
                setBlob(null);
                if (previewUrl) URL.revokeObjectURL(previewUrl);
                setPreviewUrl(null);
                setElapsed(0);
              }}
              className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-sm font-medium text-emerald-800 transition-colors hover:bg-emerald-100"
            >
              Discard
            </button>
          </>
        )}
      </div>
    </div>
  );
}

// Made with Bob
