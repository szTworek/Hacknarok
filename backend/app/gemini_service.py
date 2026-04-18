"""Integracja z Gemini do generowania pytan i streszczania dnia."""

import json
import logging
import os
import re
from typing import Optional

logger = logging.getLogger(__name__)

_MODEL_NAME = "gemini-2.5-flash"
_FALLBACK_QUESTIONS = [
    "Jak oceniasz swoj dzisiejszy poziom energii?",
    "Co bylo dzis dla ciebie najtrudniejsze?",
    "Za co mozesz byc dzis wdzieczny?",
]
_FALLBACK_DAY_SUMMARY = "brak opisu dnia"


def _get_model():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        logger.warning("[gemini] brak GEMINI_API_KEY w env")
        return None
    try:
        import google.generativeai as genai
    except ImportError:
        logger.warning("[gemini] brak pakietu google-generativeai")
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(_MODEL_NAME)


def _extract_json_array(text: str) -> Optional[list]:
    """Wyciaga JSON array ze zwroconego tekstu (Gemini czasem owija w markdown)."""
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
    """history: lista dict z kluczami date, daily_score, fatigue, stress, cognitive_load, apathy,
    questions (opcj.), answer_summary (opcj.)."""
    if not history:
        return "(brak danych historycznych)"
    lines = []
    for day in history:
        line = (
            f"- {day['date']}: score={day.get('daily_score')}, "
            f"zmeczenie={day.get('fatigue')}, stres={day.get('stress')}, "
            f"obciazenie={day.get('cognitive_load')}, apatia={day.get('apathy')}"
        )
        questions = day.get("questions") or []
        summary = day.get("answer_summary")
        if questions:
            line += "\n  pytania tego dnia:"
            for q in questions:
                line += f"\n    * {q}"
        if summary:
            line += f"\n  streszczenie dnia: {summary}"
        lines.append(line)
    return "\n".join(lines)


def generate_questions(history: list[dict]) -> list[str]:
    """Zwraca 3 pytania po polsku. history to ostatnie kilka dni."""
    model = _get_model()
    if model is None:
        return _FALLBACK_QUESTIONS[:]

    prompt = (
        "Jestes asystentem wellbeing, ktory pomaga uzytkownikowi zrozumiec swoj stan psychofizyczny.\n"
        "Uzytkownik codziennie nagrywa krotkie wideo odpowiadajac na 3 pytania.\n"
        "Na podstawie danych z ostatnich dni zaproponuj 3 NOWE pytania na dzis.\n\n"
        "Wymagania:\n"
        "- Pytania po polsku, jezyk cieply, naturalny, nie kliniczny.\n"
        "- Nie powtarzaj doslownie pytan z historii.\n"
        "- Dostosuj do trendow (np. rosnacy stres -> pytaj o zrodla stresu i strategie radzenia sobie).\n"
        "- Pytania otwarte, zachecajace do refleksji - nie tak/nie.\n"
        "- Krotkie, 1 zdanie kazde.\n\n"
        f"Dane z ostatnich dni:\n{_format_history(history)}\n\n"
        "Odpowiedz WYLACZNIE w formacie JSON array z dokladnie 3 stringami, np.:\n"
        '["Pytanie 1?", "Pytanie 2?", "Pytanie 3?"]'
    )

    try:
        resp = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json", "temperature": 0.8},
        )
        parsed = _extract_json_array(resp.text)
        if parsed and len(parsed) >= 3 and all(isinstance(q, str) for q in parsed[:3]):
            return [q.strip() for q in parsed[:3]]
        logger.warning("[gemini] generate_questions: niepoprawna odpowiedz: %r", resp.text)
    except Exception:  # noqa: BLE001
        logger.exception("[gemini] generate_questions failed")

    return _FALLBACK_QUESTIONS[:]


def summarize_day(questions: list[str], transcript: str) -> str:
    """Na podstawie 3 pytan i transkryptu wypowiedzi uzytkownika zwraca
    JEDNO opisowe, narracyjne streszczenie dnia (2-3 zdania, po polsku).
    Nie odpowiada na pytania punkt po punkcie - maluje ogolny obraz dnia.
    """
    if not transcript or not transcript.strip():
        return _FALLBACK_DAY_SUMMARY

    model = _get_model()
    if model is None:
        return _FALLBACK_DAY_SUMMARY

    numbered_qs = "\n".join(f"- {q}" for q in questions)
    prompt = (
        "Ponizej sa pytania zadane uzytkownikowi oraz transkrypt jego wypowiedzi.\n"
        "Napisz JEDNO opisowe, narracyjne streszczenie jego dnia po polsku (2-3 zdania).\n"
        "Nie odpowiadaj na pytania punkt po punkcie i nie cytuj pytan. "
        "Skup sie na ogolnym obrazie dnia: nastroj, energia, co dzialo sie wazne, jak sie czul.\n"
        "Pisz w 3. osobie, neutralnym tonem.\n\n"
        f"Pytania (kontekst, o co byl pytany):\n{numbered_qs}\n\n"
        f"Transkrypt:\n{transcript}\n\n"
        "Zwroc sam tekst streszczenia, bez cudzyslowow, bez formatowania, bez prefiksow."
    )

    try:
        resp = model.generate_content(
            prompt,
            generation_config={"temperature": 0.5},
        )
        text = (resp.text or "").strip().strip('"').strip()
        if text:
            return text
        logger.warning("[gemini] summarize_day: pusta odpowiedz")
    except Exception:  # noqa: BLE001
        logger.exception("[gemini] summarize_day failed")

    return _FALLBACK_DAY_SUMMARY
