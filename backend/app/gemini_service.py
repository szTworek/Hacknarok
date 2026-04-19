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


def _format_history(history: list[dict]) -> str:
    """history: list of dicts with keys date, daily_score, fatigue, stress, cognitive_load, apathy,
    questions (optional), answer_summary (optional)."""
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
        if questions:
            line += "\n  questions that day:"
            for q in questions:
                line += f"\n    * {q}"
        if summary:
            line += f"\n  day summary: {summary}"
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
    """Given 3 questions and a transcript of the user's response, return ONE
    descriptive, narrative summary of the day (2-3 sentences, in English).
    Do not answer the questions point by point — paint an overall picture of the day.
    """
    if not transcript or not transcript.strip():
        return _FALLBACK_DAY_SUMMARY

    model = _get_model()
    if model is None:
        return _FALLBACK_DAY_SUMMARY

    numbered_qs = "\n".join(f"- {q}" for q in questions)
    prompt = (
        "Below are the questions asked to the user and a transcript of their response.\n"
        "Write ONE descriptive, narrative summary of their day in English (2-3 sentences).\n"
        "Do not answer the questions point by point and do not quote the questions. "
        "Focus on the overall picture of the day: mood, energy, what mattered, how they felt.\n"
        "Write in the third person, in a neutral tone.\n\n"
        f"Questions (context, what they were asked about):\n{numbered_qs}\n\n"
        f"Transcript:\n{transcript}\n\n"
        "Return the summary text only, no quotes, no formatting, no prefixes."
    )

    try:
        resp = model.generate_content(
            prompt,
            generation_config={"temperature": 0.5},
        )
        text = (resp.text or "").strip().strip('"').strip()
        if text:
            return text
        logger.warning("[gemini] summarize_day: empty response")
    except Exception:  # noqa: BLE001
        logger.exception("[gemini] summarize_day failed")

    return _FALLBACK_DAY_SUMMARY
