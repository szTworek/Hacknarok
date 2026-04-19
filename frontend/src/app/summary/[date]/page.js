"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { getDay } from "../../api-client";
import { RecordDetails } from "../../../components/scoreDisplay";
import DayQuestions from "../../../components/DayQuestions";
import EmotionRadar from "../../../components/EmotionRadar";

export default function SummaryPage() {
  const params = useParams();
  const date = params?.date;
  const [record, setRecord] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState(null);

  useEffect(() => {
    if (!date) return;
    setLoading(true);
    setErrorMsg(null);
    getDay(date)
      .then((r) => {
        if (r === null) setErrorMsg("No check-in for this day.");
        setRecord(r);
      })
      .catch((err) => setErrorMsg(err?.message || "Couldn't load record."))
      .finally(() => setLoading(false));
  }, [date]);

  return (
    <div className="min-h-full px-4 py-6 md:px-8 md:py-8 max-w-5xl mx-auto w-full">
      <Link
        href="/"
        className="group inline-flex items-center gap-1 mb-5 text-sm text-[var(--muted)] hover:text-[var(--foreground)] transition-colors"
      >
        <span className="link-arrow link-arrow-left">←</span>
        <span>Back</span>
      </Link>

      <header className="mb-8 animate-fade-in-up">
        <h1 className="font-serif-display text-3xl md:text-5xl font-semibold text-[var(--foreground)] leading-tight mt-1">
          {date}
        </h1>
      </header>

      {loading && (
        <div className="card p-8 text-center text-[var(--subtle)] animate-fade-in">
          Loading...
        </div>
      )}

      {!loading && errorMsg && (
        <div className="card p-8 text-center animate-pop-in">
          <p className="text-sm text-[#c06450] mb-4">{errorMsg}</p>
          <Link href="/" className="btn-brutal btn-brutal-primary">
            <span>Back to dashboard</span>
          </Link>
        </div>
      )}

      {!loading && record && (
        <>
          <div className="card p-6 animate-fade-in-up">
            <RecordDetails record={record} />
          </div>
          {record.raw_features?.emotion_distribution_8 && (
            <EmotionRadar distribution={record.raw_features.emotion_distribution_8} />
          )}
          <DayQuestions date={date} />
        </>
      )}
    </div>
  );
}
