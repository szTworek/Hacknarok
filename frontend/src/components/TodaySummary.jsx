"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { RecordDetails } from "./scoreDisplay";
import Confetti from "./Confetti";
import ShareButton from "./ShareButton";

export default function TodaySummary({ record }) {
  const [showConfetti, setShowConfetti] = useState(false);

  useEffect(() => {
    // Trigger confetti if daily score is high (>70)
    if (record?.daily_score > 70) {
      setShowConfetti(true);
      // Reset after animation
      const timer = setTimeout(() => setShowConfetti(false), 3500);
      return () => clearTimeout(timer);
    }
  }, [record?.daily_score]);

  return (
    <>
      <Confetti trigger={showConfetti} />
      <div className="card p-6">
      <div className="flex items-start justify-between mb-5">
        <div>
          <p className="text-xs uppercase tracking-wide text-[var(--subtle)]">Today</p>
          <h2 className="font-serif-display text-2xl font-semibold text-[var(--foreground)] mt-1">
            {record.date}
          </h2>
        </div>
        <div className="flex gap-2">
          <ShareButton record={record} />
          <Link
            href={`/summary/${record.date}`}
            className="btn-brutal btn-brutal-outline btn-brutal-sm"
          >
            <span>Details</span>
            <span className="link-arrow ml-1">→</span>
          </Link>
        </div>
      </div>
      <RecordDetails record={record} showRawSignals={false} />
      </div>
    </>
  );
}
