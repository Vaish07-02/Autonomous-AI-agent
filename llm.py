"""Talks to the language model."""

import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

MODEL = "gemini-3.5-flash-lite"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
MAX_ATTEMPTS = 4


def ask_llm(prompt, json_mode=False):
    """Send a prompt to the model and return its reply as text.

    Retries when the service is busy (HTTP 503) or rate limited (HTTP 429).
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")

    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
    if json_mode:
        body["generationConfig"] = {"responseMimeType": "application/json"}

    for attempt in range(1, MAX_ATTEMPTS + 1):
        response = requests.post(
            API_URL, headers={"x-goog-api-key": api_key}, json=body, timeout=60
        )
        if response.ok:
            break
        busy = response.status_code in (429, 503)
        if not busy or attempt == MAX_ATTEMPTS:
            raise RuntimeError(f"LLM request failed: {response.status_code} {response.text}")
        wait = 2 ** attempt
        print(f"LLM busy, retrying in {wait}s (attempt {attempt} of {MAX_ATTEMPTS})")
        time.sleep(wait)

    candidates = response.json().get("candidates", [])
    parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
    text = "".join(part.get("text", "") for part in parts)
    if not text:
        raise RuntimeError("LLM returned an empty answer")
    return text