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
    <div className="card p-5 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h2 className="font-serif-display text-xl font-semibold text-[var(--foreground)]">
          Nagranie (2:00)
        </h2>
        {recording && (
          <span className="font-mono text-2xl text-[#c06450] tabular-nums">
            {mm}:{ss}
          </span>
        )}
      </div>

      <div className="aspect-video w-full overflow-hidden rounded-2xl bg-[#1f1d1a]">
        {previewUrl ? (
          <video
            src={previewUrl}
            controls
            className="h-full w-full object-cover"
          />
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
        <p className="text-sm text-[#c06450]">{permissionError}</p>
      )}

      <div className="flex flex-wrap gap-2">
        {!recording && !blob && (
          <button
            onClick={startRecording}
            className="rounded-full bg-[var(--accent-yellow)] px-5 py-2 text-sm font-semibold text-[var(--foreground)] hover:bg-[var(--accent-yellow-hover)] transition-colors shadow-sm"
          >
            Start Recording
          </button>
        )}
        {recording && (
          <button
            onClick={stopRecording}
            disabled={!canStop}
            className="rounded-full bg-[#e8907d] px-5 py-2 text-sm font-semibold text-white hover:bg-[#d17a66] transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
          >
            Stop {!canStop && `(wait ${MIN_SECONDS - elapsed}s)`}
          </button>
        )}
        {blob && !recording && (
          <>
            <button
              onClick={handleAnalyze}
              disabled={uploading}
              className="rounded-full bg-[var(--accent-blue)] px-5 py-2 text-sm font-semibold text-[var(--foreground)] hover:bg-[#91b4cf] transition-colors disabled:opacity-40"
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
              className="rounded-full border border-[var(--border)] bg-[var(--surface-muted)] px-5 py-2 text-sm font-semibold text-[var(--foreground)] hover:bg-[var(--border)] transition-colors"
            >
              Discard
            </button>
          </>
        )}
      </div>
    </div>
  );
}
