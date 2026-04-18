'use client';

import { useState, useEffect } from 'react';
import Recorder from '@/components/Recorder';
import JobStatus from '@/components/JobStatus';
import Heatmap from '@/components/Heatmap';
import TrendChart from '@/components/TrendChart';
import DayDetail from '@/components/DayDetail';
import { uploadVideo, getTimeline, getDayDetail } from '@/lib/api';

export default function Home() {
  const [timeline, setTimeline] = useState([]);
  const [currentJobId, setCurrentJobId] = useState(null);
  const [selectedDate, setSelectedDate] = useState(null);
  const [selectedRecord, setSelectedRecord] = useState(null);
  const [highlightDate, setHighlightDate] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Load timeline on mount
  useEffect(() => {
    loadTimeline();
  }, []);

  // Load day detail when date is selected
  useEffect(() => {
    if (selectedDate) {
      loadDayDetail(selectedDate);
    } else {
      setSelectedRecord(null);
    }
  }, [selectedDate]);

  const loadTimeline = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getTimeline();
      setTimeline(data.records || []);
    } catch (err) {
      console.error('Error loading timeline:', err);
      setError('Failed to load timeline data');
    } finally {
      setLoading(false);
    }
  };

  const loadDayDetail = async (date) => {
    try {
      const data = await getDayDetail(date);
      setSelectedRecord(data);
    } catch (err) {
      console.error('Error loading day detail:', err);
      setSelectedRecord(null);
    }
  };

  const handleAnalysisStart = async (videoBlob) => {
    try {
      // Create file from blob
      const file = new File([videoBlob], 'recording.webm', { type: 'video/webm' });
      
      // Upload to backend
      const response = await uploadVideo(file);
      setCurrentJobId(response.job_id);
    } catch (err) {
      console.error('Error uploading video:', err);
      alert('Failed to upload video. Please try again.');
    }
  };

  const handleAnalysisComplete = (result) => {
    // Reload timeline to show new result
    loadTimeline();
    
    // Highlight the new date
    setHighlightDate(result.date);
    
    // Clear highlight after 3 seconds
    setTimeout(() => {
      setHighlightDate(null);
    }, 3000);
    
    // Clear job ID after a delay
    setTimeout(() => {
      setCurrentJobId(null);
    }, 5000);
  };

  const handleDayClick = (date) => {
    setSelectedDate(date);
  };

  const handleCloseDetail = () => {
    setSelectedDate(null);
  };

  return (
    <div className="min-h-screen bg-zinc-50 dark:bg-black">
      {/* Header */}
      <header className="bg-white dark:bg-zinc-900 border-b border-zinc-200 dark:border-zinc-800 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <h1 className="text-3xl font-bold text-zinc-900 dark:text-zinc-50">
            Psychophysical Analysis System
          </h1>
          <p className="text-sm text-zinc-600 dark:text-zinc-400 mt-1">
            Monitor your mental and physical state through video analysis
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {error && (
          <div className="mb-6 p-4 bg-red-100 dark:bg-red-900/30 text-red-800 dark:text-red-200 rounded-lg">
            {error}
          </div>
        )}

        {/* Top Section: Recorder + Job Status */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          <Recorder onAnalysisStart={handleAnalysisStart} />
          {currentJobId && (
            <JobStatus jobId={currentJobId} onComplete={handleAnalysisComplete} />
          )}
        </div>

        {/* Loading State */}
        {loading && (
          <div className="text-center py-12">
            <div className="inline-block w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
            <p className="mt-4 text-zinc-600 dark:text-zinc-400">Loading timeline...</p>
          </div>
        )}

        {/* Timeline Visualizations */}
        {!loading && timeline.length > 0 && (
          <>
            {/* Heatmap */}
            <div className="mb-6">
              <Heatmap
                records={timeline}
                onDayClick={handleDayClick}
                highlightDate={highlightDate}
              />
            </div>

            {/* Trend Chart */}
            <div className="mb-6">
              <TrendChart records={timeline} />
            </div>
          </>
        )}

        {/* Empty State */}
        {!loading && timeline.length === 0 && (
          <div className="text-center py-12 bg-white dark:bg-zinc-900 rounded-lg shadow-lg">
            <svg className="w-16 h-16 mx-auto text-zinc-400 dark:text-zinc-600 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            <h3 className="text-xl font-semibold text-zinc-900 dark:text-zinc-50 mb-2">
              No Data Yet
            </h3>
            <p className="text-zinc-600 dark:text-zinc-400 mb-4">
              Record your first analysis session to see your timeline.
            </p>
            <p className="text-sm text-zinc-500 dark:text-zinc-500">
              Tip: Run <code className="px-2 py-1 bg-zinc-100 dark:bg-zinc-800 rounded">python -m app.seed</code> in the backend to generate demo data.
            </p>
          </div>
        )}
      </main>

      {/* Day Detail Panel */}
      {selectedRecord && (
        <DayDetail record={selectedRecord} onClose={handleCloseDetail} />
      )}
    </div>
  );
}

 
