"use client";

import { useEffect, useRef, useState } from "react";
import { postAnalyze } from "../app/api-client";

const MAX_SECONDS = 120;
const MIN_SECONDS = 10;
const MAX_FILE_SIZE = 100 * 1024 * 1024; // 100MB

export default function Recorder({ onJobStarted }) {
  const [stream, setStream] = useState(null);
  const [recording, setRecording] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [blob, setBlob] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [permissionError, setPermissionError] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadMode, setUploadMode] = useState(false);
  const [fileName, setFileName] = useState(null);

  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const liveVideoRef = useRef(null);
  const timerRef = useRef(null);
  const fileInputRef = useRef(null);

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
      setPermissionError(err?.message || "Couldn't access camera/mic.");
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

  function handleFileSelect(e) {
    const file = e.target.files?.[0];
    if (!file) return;

    // Validate file type
    if (!file.type.startsWith("video/")) {
      setPermissionError("Please select a valid video file");
      return;
    }

    // Validate file size
    if (file.size > MAX_FILE_SIZE) {
      setPermissionError(`File size must be less than ${MAX_FILE_SIZE / 1024 / 1024}MB`);
      return;
    }

    setPermissionError(null);
    setBlob(file);
    setFileName(file.name);
    setPreviewUrl(URL.createObjectURL(file));
    setUploadMode(true);
  }

  function handleUploadClick() {
    fileInputRef.current?.click();
  }

  function handleDiscard() {
    setBlob(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
    setElapsed(0);
    setFileName(null);
    setUploadMode(false);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  }

  const remaining = MAX_SECONDS - elapsed;
  const mm = String(Math.floor(remaining / 60)).padStart(2, "0");
  const ss = String(remaining % 60).padStart(2, "0");
  const canStop = elapsed >= MIN_SECONDS;
  const progress = (elapsed / MAX_SECONDS) * 100;

  return (
    <div className="card p-5 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h2 className="font-serif-display text-xl font-semibold text-[var(--foreground)]">
          {uploadMode ? "Uploaded Video" : "Recording (2:00)"}
        </h2>
        {recording && (
          <span className="font-mono text-2xl text-[#c06450] tabular-nums animate-pulse">
            {mm}:{ss}
          </span>
        )}
      </div>

      {fileName && (
        <div className="text-sm text-[var(--muted)] flex items-center gap-2">
          <span className="text-[#8fcaa8]">📁</span>
          <span className="truncate">{fileName}</span>
        </div>
      )}

      {recording && (
        <div className="relative h-2 bg-[var(--surface-muted)] rounded-full overflow-hidden border-2 border-[var(--ink)]">
          <div
            className="absolute top-0 left-0 h-full bg-gradient-to-r from-[#f4c842] to-[#8fcaa8] transition-all duration-300 ease-linear"
            style={{ width: `${progress}%` }}
          />
        </div>
      )}

      <div
        className={`aspect-video w-full overflow-hidden rounded-xl border-[3px] border-[#1f1d1a] shadow-[6px_6px_0_0_#1f1d1a] bg-[#1f1d1a] ${
          recording ? "animate-pulse-ring" : ""
        }`}
      >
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

      <input
        ref={fileInputRef}
        type="file"
        accept="video/*"
        onChange={handleFileSelect}
        className="hidden"
      />

      <div className="flex flex-wrap gap-2 justify-end">
        {!recording && !blob && (
          <>
            <button
              onClick={startRecording}
              className="btn-brutal btn-brutal-primary"
            >
              Start Recording
            </button>
            <button
              onClick={handleUploadClick}
              className="btn-brutal btn-brutal-secondary"
            >
              Upload Video
            </button>
          </>
        )}
        {recording && (
          <button
            onClick={stopRecording}
            disabled={!canStop}
            className="btn-brutal btn-brutal-danger"
          >
            Stop {!canStop && `(wait ${MIN_SECONDS - elapsed}s)`}
          </button>
        )}
        {blob && !recording && (
          <>
            <button
              onClick={handleDiscard}
              className="btn-brutal btn-brutal-outline"
            >
              Discard
            </button>
            <button
              onClick={handleAnalyze}
              disabled={uploading}
              className="btn-brutal btn-brutal-secondary"
            >
              {uploading ? "Uploading..." : "Analyze"}
            </button>
          </>
        )}
      </div>
    </div>
  );
}
