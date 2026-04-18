"use client";

import { useMemo } from "react";

function calculateStreak(records) {
  if (!records || records.length === 0) return 0;

  // Sort records by date descending
  const sorted = [...records].sort((a, b) => b.date.localeCompare(a.date));
  
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  
  let streak = 0;
  let currentDate = new Date(today);
  
  for (const record of sorted) {
    const recordDate = new Date(record.date);
    recordDate.setHours(0, 0, 0, 0);
    
    const expectedDate = new Date(currentDate);
    expectedDate.setDate(expectedDate.getDate() - streak);
    
    if (recordDate.getTime() === expectedDate.getTime()) {
      streak++;
    } else if (recordDate.getTime() < expectedDate.getTime()) {
      break;
    }
  }
  
  return streak;
}

export default function StreakCounter({ records }) {
  const streak = useMemo(() => calculateStreak(records), [records]);
  
  if (streak === 0) return null;

  return (
    <div className="brutal-panel bg-gradient-to-br from-[#f4c842] to-[#ecbc2a] p-4 mb-4 animate-pop-in">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-4xl animate-pulse">🔥</span>
          <div>
            <p className="text-xs uppercase tracking-wide text-[var(--ink)] opacity-80 font-semibold">
              Current Streak
            </p>
            <p className="text-3xl font-bold text-[var(--ink)] font-serif-display">
              {streak} {streak === 1 ? 'day' : 'days'}
            </p>
          </div>
        </div>
        <div className="text-right">
          <p className="text-xs text-[var(--ink)] opacity-70">
            {streak >= 7 && "🌟 Amazing!"}
            {streak >= 30 && " 🏆 Legendary!"}
            {streak < 7 && "Keep it up!"}
          </p>
        </div>
      </div>
    </div>
  );
}

// Made with Bob
