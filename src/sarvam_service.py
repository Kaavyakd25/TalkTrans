
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError
from httpx import HTTPError

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")


def _get_sarvam_client():
    """Create an authenticated SarvamAI client from .env or environment."""
    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key or not api_key.strip():
        raise ValueError("Sarvam API key is missing from .env.")

    return SarvamAI(
        api_subscription_key=api_key.strip()
    )


def _chunk_text_for_translation(text, max_chars=900):
    """Split text into paragraph/sentence chunks within Sarvam translate limits."""
    chunks = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            chunks.append("")
            continue
        if len(line) <= max_chars:
            chunks.append(line)
            continue

        remaining = line
        while len(remaining) > max_chars:
            split_at = max(
                remaining.rfind(". ", 0, max_chars),
                remaining.rfind("? ", 0, max_chars),
                remaining.rfind("! ", 0, max_chars),
                remaining.rfind(" ", 0, max_chars),
            )
            if split_at <= 0:
                split_at = max_chars
            else:
                split_at += 1
            chunks.append(remaining[:split_at].strip())
            remaining = remaining[split_at:].strip()
        if remaining:
            chunks.append(remaining)
    return chunks


def translate_codemix_to_english(transcript_text):
    """
    Translate an edited Tamil / Tanglish / mixed Tamil-English transcript
    into natural English using Sarvam AI text translation.
    """
    if not isinstance(transcript_text, str) or not transcript_text.strip():
        raise ValueError("Transcript text cannot be empty.")

    client = _get_sarvam_client()
    chunks = _chunk_text_for_translation(transcript_text.strip())
    translated_lines = []

    try:
        for chunk in chunks:
            if not chunk:
                translated_lines.append("")
                continue
            response = client.text.translate(
                input=chunk,
                source_language_code="auto",
                target_language_code="en-IN",
                model="mayura:v1",
            )
            translated_lines.append((response.translated_text or "").strip())
    except (ApiError, HTTPError, OSError, ValueError) as error:
        raise RuntimeError(
            f"English translation failed: {type(error).__name__}"
        ) from error

    return "\n".join(translated_lines).strip()


def transcribe_audio(audio_file_path):
    """
    Transcribe audio into:
    1. Tamil-English mixed-script text
    2. English translation
    """
    client = _get_sarvam_client()

    results = {
        "codemix": None,
        "english": None,
        "response_time": None,
        "error": None
    }

    start_time = time.perf_counter()

    # First request: Tamil-English mixed-script transcription
    try:
        with open(audio_file_path, "rb") as audio_file:
            response = client.speech_to_text.transcribe(
                file=audio_file,
                model="saaras:v4",
                mode="codemix",
                keyterms=[
                    "Python",
                    "AI",
                    "speech recognition",
                    "Sarvam API",
                    "assistant"
                ]
            )

        results["codemix"] = response.transcript

    except (ApiError, HTTPError, OSError, ValueError) as error:
        raise RuntimeError(
            f"Codemix transcription failed: {type(error).__name__}"
        ) from error

    # Second request: English translation
    try:
        with open(audio_file_path, "rb") as audio_file:
            response = client.speech_to_text.transcribe(
                file=audio_file,
                model="saaras:v4",
                mode="translate"
            )

        results["english"] = response.transcript

    except (ApiError, HTTPError, OSError, ValueError) as error:
        results["error"] = (
            f"English translation failed: {type(error).__name__}"
        )

    results["response_time"] = round(
        time.perf_counter() - start_time, 2
    )

    return results
