"use client";

import { useState } from "react";

export default function ShareButton({ record }) {
  const [copied, setCopied] = useState(false);
  const [showShareCard, setShowShareCard] = useState(false);

  const generateShareText = () => {
    const emoji = record.daily_score >= 70 ? "🌟" : record.daily_score >= 50 ? "💛" : "💪";
    return `${emoji} My daily check-in score: ${record.daily_score}/100\n\nDate: ${record.date}\n\n#MoodTracker #DailyCheckIn`;
  };

  const handleShare = async () => {
    const shareText = generateShareText();
    
    if (navigator.share) {
      try {
        await navigator.share({
          title: 'My Daily Check-In',
          text: shareText,
        });
      } catch (err) {
        if (err.name !== 'AbortError') {
          console.error('Share failed:', err);
        }
      }
    } else {
      // Fallback: copy to clipboard
      try {
        await navigator.clipboard.writeText(shareText);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
      } catch (err) {
        console.error('Copy failed:', err);
      }
    }
  };

  const handleGenerateCard = () => {
    setShowShareCard(true);
  };

  const handleDownloadCard = () => {
    // Create a canvas to generate the share card
    const canvas = document.createElement('canvas');
    canvas.width = 800;
    canvas.height = 400;
    const ctx = canvas.getContext('2d');

    // Background
    ctx.fillStyle = '#e9ddb9';
    ctx.fillRect(0, 0, 800, 400);

    // Card
    ctx.fillStyle = '#fff8e6';
    ctx.fillRect(50, 50, 700, 300);
    ctx.strokeStyle = '#1f1d1a';
    ctx.lineWidth = 6;
    ctx.strokeRect(50, 50, 700, 300);

    // Shadow
    ctx.fillStyle = '#1f1d1a';
    ctx.fillRect(56, 56, 700, 300);
    ctx.fillStyle = '#fff8e6';
    ctx.fillRect(50, 50, 700, 300);
    ctx.strokeRect(50, 50, 700, 300);

    // Title
    ctx.fillStyle = '#1f1d1a';
    ctx.font = 'bold 48px serif';
    ctx.textAlign = 'center';
    ctx.fillText('Daily Check-In', 400, 120);

    // Score
    const emoji = record.daily_score >= 70 ? '🌟' : record.daily_score >= 50 ? '💛' : '💪';
    ctx.font = '80px serif';
    ctx.fillText(`${emoji} ${record.daily_score}`, 400, 220);

    // Date
    ctx.font = '24px sans-serif';
    ctx.fillStyle = '#6b6558';
    ctx.fillText(record.date, 400, 280);

    // Footer
    ctx.font = 'bold 20px sans-serif';
    ctx.fillStyle = '#8a8479';
    ctx.fillText('Moodlize', 400, 320);

    // Download
    canvas.toBlob((blob) => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `moodlize-${record.date}.png`;
      a.click();
      URL.revokeObjectURL(url);
    });
  };

  return (
    <>
      <div className="flex gap-2">
        <button
          onClick={handleShare}
          className="btn-brutal btn-brutal-outline btn-brutal-sm"
          title="Share your achievement"
        >
          {copied ? '✓ Copied!' : '📤 Share'}
        </button>
        <button
          onClick={handleGenerateCard}
          className="btn-brutal btn-brutal-outline btn-brutal-sm"
          title="Generate share card"
        >
          🎨 Card
        </button>
      </div>

      {showShareCard && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 animate-fade-in" onClick={() => setShowShareCard(false)}>
          <div className="card p-6 max-w-2xl w-full animate-pop-in" onClick={(e) => e.stopPropagation()}>
            <div className="flex justify-between items-start mb-4">
              <h3 className="font-serif-display text-2xl font-semibold">Share Card Preview</h3>
              <button
                onClick={() => setShowShareCard(false)}
                className="text-2xl hover:text-[var(--danger)] transition-colors"
              >
                ×
              </button>
            </div>
            
            <div className="brutal-panel bg-gradient-to-br from-[#fff8e6] to-[#f5ebcc] p-8 text-center mb-4">
              <h2 className="font-serif-display text-4xl font-bold mb-4">Daily Check-In</h2>
              <div className="text-7xl mb-4">
                {record.daily_score >= 70 ? '🌟' : record.daily_score >= 50 ? '💛' : '💪'} {record.daily_score}
              </div>
              <p className="text-xl text-[var(--muted)] mb-2">{record.date}</p>
              <p className="text-sm text-[var(--subtle)] font-semibold">Moodlize</p>
            </div>

            <div className="flex gap-2 justify-end">
              <button
                onClick={() => setShowShareCard(false)}
                className="btn-brutal btn-brutal-outline"
              >
                Close
              </button>
              <button
                onClick={handleDownloadCard}
                className="btn-brutal btn-brutal-primary"
              >
                💾 Download
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

// Made with Bob
