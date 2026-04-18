'use client';

import { useState, useRef, useEffect } from 'react';

/**
 * Video recorder component with 2-minute timer.
 * 
 * Features:
 * - MediaRecorder API for video/audio capture
 * - 2:00 countdown timer with auto-stop
 * - Manual stop after 10s minimum
 * - Video preview before upload
 * - Upload to backend API
 */
export default function Recorder({ onAnalysisStart }) {
  const [isRecording, setIsRecording] = useState(false);
  const [recordedBlob, setRecordedBlob] = useState(null);
  const [timeLeft, setTimeLeft] = useState(120); // 2 minutes in seconds
  const [error, setError] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);

  const mediaRecorderRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);
  const timerRef = useRef(null);
  const videoPreviewRef = useRef(null);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  const startRecording = async () => {
    try {
      setError(null);
      
      // Request camera and microphone access
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 1280, height: 720 },
        audio: true,
      });

      streamRef.current = stream;

      // Show live preview
      if (videoPreviewRef.current) {
        videoPreviewRef.current.srcObject = stream;
      }

      // Create MediaRecorder
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'video/webm;codecs=vp8,opus',
      });

      mediaRecorderRef.current = mediaRecorder;
      chunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'video/webm' });
        setRecordedBlob(blob);
        
        // Create preview URL
        const url = URL.createObjectURL(blob);
        setPreviewUrl(url);

        // Stop all tracks
        if (streamRef.current) {
          streamRef.current.getTracks().forEach(track => track.stop());
          streamRef.current = null;
        }

        // Clear live preview
        if (videoPreviewRef.current) {
          videoPreviewRef.current.srcObject = null;
        }
      };

      mediaRecorder.start();
      setIsRecording(true);
      setTimeLeft(120);

      // Start countdown timer
      timerRef.current = setInterval(() => {
        setTimeLeft((prev) => {
          if (prev <= 1) {
            stopRecording();
            return 0;
          }
          return prev - 1;
        });
      }, 1000);

    } catch (err) {
      console.error('Error starting recording:', err);
      setError('Failed to access camera/microphone. Please grant permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      
      if (timerRef.current) {
        clearInterval(timerRef.current);
        timerRef.current = null;
      }
    }
  };

  const resetRecording = () => {
    setRecordedBlob(null);
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
      setPreviewUrl(null);
    }
    setTimeLeft(120);
    setError(null);
  };

  const handleAnalyze = () => {
    if (recordedBlob && onAnalysisStart) {
      onAnalysisStart(recordedBlob);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const canStop = timeLeft <= 110; // Can stop after 10 seconds

  return (
    <div className="bg-white dark:bg-zinc-900 rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold mb-4 text-zinc-900 dark:text-zinc-50">
        Record Analysis Session
      </h2>

      {error && (
        <div className="mb-4 p-3 bg-red-100 dark:bg-red-900/30 text-red-800 dark:text-red-200 rounded">
          {error}
        </div>
      )}

      {/* Video Preview */}
      <div className="mb-4 bg-zinc-100 dark:bg-zinc-800 rounded-lg overflow-hidden aspect-video">
        <video
          ref={videoPreviewRef}
          autoPlay
          muted
          playsInline
          src={previewUrl}
          className="w-full h-full object-cover"
        />
      </div>

      {/* Timer */}
      {isRecording && (
        <div className="mb-4 text-center">
          <div className="text-4xl font-mono font-bold text-zinc-900 dark:text-zinc-50">
            {formatTime(timeLeft)}
          </div>
          <div className="text-sm text-zinc-600 dark:text-zinc-400 mt-1">
            Recording in progress...
          </div>
        </div>
      )}

      {/* Controls */}
      <div className="flex gap-3">
        {!isRecording && !recordedBlob && (
          <button
            onClick={startRecording}
            className="flex-1 bg-red-600 hover:bg-red-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors"
          >
            Start Recording
          </button>
        )}

        {isRecording && (
          <button
            onClick={stopRecording}
            disabled={!canStop}
            className={`flex-1 font-semibold py-3 px-6 rounded-lg transition-colors ${
              canStop
                ? 'bg-zinc-800 hover:bg-zinc-900 dark:bg-zinc-700 dark:hover:bg-zinc-600 text-white'
                : 'bg-zinc-300 dark:bg-zinc-700 text-zinc-500 dark:text-zinc-500 cursor-not-allowed'
            }`}
          >
            {canStop ? 'Stop Recording' : `Wait ${10 - (120 - timeLeft)}s...`}
          </button>
        )}

        {recordedBlob && (
          <>
            <button
              onClick={handleAnalyze}
              className="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors"
            >
              Analyze Recording
            </button>
            <button
              onClick={resetRecording}
              className="bg-zinc-200 hover:bg-zinc-300 dark:bg-zinc-700 dark:hover:bg-zinc-600 text-zinc-900 dark:text-zinc-50 font-semibold py-3 px-6 rounded-lg transition-colors"
            >
              Reset
            </button>
          </>
        )}
      </div>

      {/* Info text */}
      <div className="mt-4 text-sm text-zinc-600 dark:text-zinc-400">
        {!isRecording && !recordedBlob && (
          <p>Click "Start Recording" to begin a 2-minute analysis session.</p>
        )}
        {recordedBlob && (
          <p>Recording complete! Click "Analyze" to process your session.</p>
        )}
      </div>
    </div>
  );
}

 
