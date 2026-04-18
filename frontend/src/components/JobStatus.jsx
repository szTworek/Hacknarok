'use client';

import { useState, useEffect } from 'react';
import { getJobStatus } from '@/lib/api';

/**
 * Job status component with polling.
 * 
 * Polls the backend every 2 seconds to check analysis progress.
 * Shows rotating status messages for better UX.
 */
export default function JobStatus({ jobId, onComplete }) {
  const [status, setStatus] = useState('processing');
  const [error, setError] = useState(null);
  const [messageIndex, setMessageIndex] = useState(0);

  const statusMessages = [
    'Analyzing video...',
    'Analyzing audio...',
    'Computing scores...',
  ];

  useEffect(() => {
    if (!jobId) return;

    let pollInterval;
    let messageInterval;

    // Poll for job status
    const poll = async () => {
      try {
        const data = await getJobStatus(jobId);
        setStatus(data.status);

        if (data.status === 'done') {
          clearInterval(pollInterval);
          clearInterval(messageInterval);
          if (onComplete) {
            onComplete(data.result);
          }
        } else if (data.status === 'error') {
          clearInterval(pollInterval);
          clearInterval(messageInterval);
          setError(data.error || 'Analysis failed');
        }
      } catch (err) {
        console.error('Error polling job status:', err);
        setError('Failed to check analysis status');
        clearInterval(pollInterval);
        clearInterval(messageInterval);
      }
    };

    // Start polling
    poll(); // Initial poll
    pollInterval = setInterval(poll, 2000); // Poll every 2 seconds

    // Rotate status messages
    messageInterval = setInterval(() => {
      setMessageIndex((prev) => (prev + 1) % statusMessages.length);
    }, 2000);

    return () => {
      clearInterval(pollInterval);
      clearInterval(messageInterval);
    };
  }, [jobId, onComplete]);

  if (!jobId) return null;

  if (error) {
    return (
      <div className="bg-white dark:bg-zinc-900 rounded-lg shadow-lg p-6">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-full bg-red-100 dark:bg-red-900/30 flex items-center justify-center">
            <svg className="w-6 h-6 text-red-600 dark:text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </div>
          <div className="flex-1">
            <h3 className="font-semibold text-zinc-900 dark:text-zinc-50">Analysis Failed</h3>
            <p className="text-sm text-red-600 dark:text-red-400">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  if (status === 'done') {
    return (
      <div className="bg-white dark:bg-zinc-900 rounded-lg shadow-lg p-6">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-full bg-green-100 dark:bg-green-900/30 flex items-center justify-center">
            <svg className="w-6 h-6 text-green-600 dark:text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <div className="flex-1">
            <h3 className="font-semibold text-zinc-900 dark:text-zinc-50">Analysis Complete!</h3>
            <p className="text-sm text-zinc-600 dark:text-zinc-400">Your results are now visible on the timeline.</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-zinc-900 rounded-lg shadow-lg p-6">
      <div className="flex items-center gap-3">
        <div className="w-12 h-12 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center">
          <svg className="w-6 h-6 text-blue-600 dark:text-blue-400 animate-spin" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
        </div>
        <div className="flex-1">
          <h3 className="font-semibold text-zinc-900 dark:text-zinc-50">Processing...</h3>
          <p className="text-sm text-zinc-600 dark:text-zinc-400">{statusMessages[messageIndex]}</p>
        </div>
      </div>
      
      {/* Progress bar */}
      <div className="mt-4 w-full bg-zinc-200 dark:bg-zinc-700 rounded-full h-2 overflow-hidden">
        <div className="h-full bg-blue-600 dark:bg-blue-500 animate-pulse" style={{ width: '60%' }}></div>
      </div>
    </div>
  );
}

 
