"""Gemini integration for generating questions and summarizing the user's day."""

import json
import logging
import os
import re
from typing import Optional

logger = logging.getLogger(__name__)

_MODEL_NAME = "gemini-2.5-flash"
_FALLBACK_QUESTIONS = [
    "How would you rate your energy level today?",
    "What was the hardest part of your day?",
    "What can you be grateful for today?",
]
_FALLBACK_DAY_SUMMARY = "no day description"
_FALLBACK_DAY_ANALYSIS = {"summary": _FALLBACK_DAY_SUMMARY, "N": 0.0, "C": 0.0}


def _get_model():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        logger.warning("[gemini] no GEMINI_API_KEY in env")
        return None
    try:
        import google.generativeai as genai
    except ImportError:
        logger.warning("[gemini] google-generativeai package missing")
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(_MODEL_NAME)


def _extract_json_array(text: str) -> Optional[list]:
    """Extract a JSON array from the returned text (Gemini sometimes wraps in markdown)."""
    if not text:
        return None
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def _extract_json_object(text: str) -> Optional[dict]:
    """Extract a JSON object from returned text (Gemini may wrap output)."""
    if not text:
        return None
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        parsed = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def _format_history(history: list[dict]) -> str:
    """history: list of dicts with keys date, daily_score, fatigue, stress, cognitive_load, apathy,
    questions (optional), answer_summary (optional), and optional N/C scores."""
    if not history:
        return "(no historical data)"
    lines = []
    for day in history:
        line = (
            f"- {day['date']}: score={day.get('daily_score')}, "
            f"fatigue={day.get('fatigue')}, stress={day.get('stress')}, "
            f"cognitive_load={day.get('cognitive_load')}, apathy={day.get('apathy')}"
        )
        questions = day.get("questions") or []
        summary = day.get("answer_summary")
        negative = day.get("answer_negative_sentiment")
        complexity = day.get("answer_cognitive_complexity")
        if questions:
            line += "\n  questions that day:"
            for q in questions:
                line += f"\n    * {q}"
        if summary:
            line += f"\n  day summary: {summary}"
        if negative is not None or complexity is not None:
            line += f"\n  transcript metrics: N={negative}, C={complexity}"
        lines.append(line)
    return "\n".join(lines)


def generate_questions(history: list[dict]) -> list[str]:
    """Returns 3 questions in English. history is the last few days."""
    model = _get_model()
    if model is None:
        return _FALLBACK_QUESTIONS[:]

    prompt = (
        "You are a wellbeing assistant helping a user understand their mental and physical state.\n"
        "Every day the user records a short video answering 3 questions.\n"
        "Based on data from recent days, propose 3 NEW questions for today.\n\n"
        "Requirements:\n"
        "- Questions in English, warm and natural tone, not clinical.\n"
        "- Do not repeat questions from the history verbatim.\n"
        "- Adapt to trends (e.g. rising stress -> ask about stress sources and coping strategies).\n"
        "- Open-ended questions that invite reflection — no yes/no.\n"
        "- Short, one sentence each.\n\n"
        f"Recent days:\n{_format_history(history)}\n\n"
        "Respond ONLY with a JSON array containing exactly 3 strings, e.g.:\n"
        '["Question 1?", "Question 2?", "Question 3?"]'
    )

    try:
        resp = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json", "temperature": 0.8},
        )
        parsed = _extract_json_array(resp.text)
        if parsed and len(parsed) >= 3 and all(isinstance(q, str) for q in parsed[:3]):
            return [q.strip() for q in parsed[:3]]
        logger.warning("[gemini] generate_questions: invalid response: %r", resp.text)
    except Exception:  # noqa: BLE001
        logger.exception("[gemini] generate_questions failed")

    return _FALLBACK_QUESTIONS[:]


def summarize_day(questions: list[str], transcript: str) -> str:
    """Given 3 questions and the transcript, return JSON string with:
    - summary: descriptive day summary (2-3 sentences, English)
    - N: negative sentiment score in [0,1]
    - C: cognitive complexity score in [0,1]
    """
    if not transcript or not transcript.strip():
        return json.dumps(_FALLBACK_DAY_ANALYSIS)

    model = _get_model()
    if model is None:
        return json.dumps(_FALLBACK_DAY_ANALYSIS)

    numbered_qs = "\n".join(f"- {q}" for q in questions)
    prompt = (
        "Below are the questions asked to the user and a transcript of their response.\n"
        "Analyze the response and return ONE JSON object with exactly these keys: summary, N, C.\n"
        "summary: descriptive narrative summary of their day in English (2-3 sentences), "
        "third person, neutral tone.\n"
        "N: negative sentiment score from the transcript, normalized to [0,1].\n"
        "C: cognitive complexity score (e.g., sentence length, vocabulary diversity), normalized to [0,1].\n"
        "Do not answer the questions point by point and do not quote the questions. "
        "Focus on the overall picture of the day: mood, energy, what mattered, how they felt.\n\n"
        f"Questions (context, what they were asked about):\n{numbered_qs}\n\n"
        f"Transcript:\n{transcript}\n\n"
        "Return ONLY valid JSON, no markdown, no comments, no extra keys.\n"
        'Example: {"summary":"...", "N":0.37, "C":0.62}'
    )

    try:
        resp = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json", "temperature": 0.5},
        )
        parsed = _extract_json_object(resp.text)
        if parsed:
            summary = str(parsed.get("summary", "")).strip()
            try:
                negative = float(parsed.get("N", 0.0))
                complexity = float(parsed.get("C", 0.0))
            except (TypeError, ValueError):
                negative, complexity = 0.0, 0.0

            result = {
                "summary": summary or _FALLBACK_DAY_SUMMARY,
                "N": max(0.0, min(1.0, negative)),
                "C": max(0.0, min(1.0, complexity)),
            }
            return json.dumps(result)

        logger.warning("[gemini] summarize_day: invalid response: %r", resp.text)
    except Exception:  # noqa: BLE001
        logger.exception("[gemini] summarize_day failed")

    return json.dumps(_FALLBACK_DAY_ANALYSIS)
