"use client";

import { useCallback, useEffect, useState, useRef } from "react";
import { useRouter } from "next/navigation";
import Heatmap from "../components/Heatmap";
import TrendChart from "../components/TrendChart";
import TodaySummary from "../components/TodaySummary";
import TodayAnalysisCta from "../components/TodayAnalysisCta";
import DayQuestions from "../components/DayQuestions";
import StreakCounter from "../components/StreakCounter";
import { getTimeline } from "./api-client";

function todayIso() {
  const d = new Date();
  const yyyy = d.getFullYear();
  const mm = String(d.getMonth() + 1).padStart(2, "0");
  const dd = String(d.getDate()).padStart(2, "0");
  return `${yyyy}-${mm}-${dd}`;
}

export default function Home() {
  const router = useRouter();
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(null);
  
  const heatmapRef = useRef(null);
  const trendRef = useRef(null);
  const summaryRef = useRef(null);
  const questionsRef = useRef(null);

  const refetchTimeline = useCallback(async () => {
    try {
      const { records } = await getTimeline();
      setRecords(records);
      setLoadError(null);
    } catch (err) {
      setLoadError(err?.message || "Couldn't load timeline.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refetchTimeline();
  }, [refetchTimeline]);

  useEffect(() => {
    const observerOptions = {
      threshold: 0.1,
      rootMargin: "0px 0px -50px 0px"
    };

    const observerCallback = (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("scroll-visible");
        }
      });
    };

    const observer = new IntersectionObserver(observerCallback, observerOptions);

    const refs = [heatmapRef, trendRef, summaryRef, questionsRef];
    refs.forEach((ref) => {
      if (ref.current) {
        observer.observe(ref.current);
      }
    });

    return () => {
      refs.forEach((ref) => {
        if (ref.current) {
          observer.unobserve(ref.current);
        }
      });
    };
  }, [loading, records]);

  const handleDayClick = useCallback(
    (date) => {
      router.push(`/summary/${date}`);
    },
    [router]
  );

  const today = todayIso();
  const todayRecord = records.find((r) => r.date === today);

  return (
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8 max-w-7xl mx-auto w-full">
      {loadError && (
        <div className="mb-4 brutal-panel bg-[#f7d8cf] p-3 text-sm text-[#8a3a26] animate-fade-in">
          {loadError}
        </div>
      )}

      {!loading && !todayRecord && <TodayAnalysisCta />}
      
      {!loading && records.length > 0 && <StreakCounter records={records} />}

      <div className="flex flex-col gap-4 mb-4">
        {loading ? (
          <div className="card p-5 animate-fade-in">
            <div className="skeleton skeleton-title"></div>
            <div className="space-y-2">
              <div className="skeleton skeleton-text"></div>
              <div className="skeleton skeleton-text"></div>
              <div className="skeleton skeleton-text" style={{ width: '80%' }}></div>
            </div>
          </div>
        ) : (
          <div ref={heatmapRef} className="scroll-animate">
            <Heatmap records={records} onDayClick={handleDayClick} />
          </div>
        )}

        {loading ? (
          <div className="card p-5 animate-fade-in">
            <div className="skeleton skeleton-title"></div>
            <div className="h-48 skeleton"></div>
          </div>
        ) : records.length > 0 ? (
          <div ref={trendRef} className="scroll-animate scroll-delay-100">
            <TrendChart records={records} />
          </div>
        ) : (
          <div className="card p-8 text-center text-[var(--subtle)] animate-fade-in">
            No data yet.
          </div>
        )}
      </div>

      {!loading && todayRecord && (
        <>
          <div ref={summaryRef} className="scroll-animate scroll-delay-200">
            <TodaySummary record={todayRecord} />
          </div>
          {/*<div ref={questionsRef} className="scroll-animate scroll-delay-300">*/}
          {/*  <DayQuestions date={todayRecord.date} />*/}
          {/*</div>*/}
        </>
      )}
    </div>
  );
}

// Made with Bob
