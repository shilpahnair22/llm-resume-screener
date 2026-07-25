"""
llm_scorer.py
--------------
Core logic that talks to a locally running LLM (via Ollama) to:
  1. Score a resume against a job description (0-100)
  2. Identify missing/weak skills
  3. Generate a short explanation of the score

Uses Ollama's local REST API (http://localhost:11434) so no API key
or internet connection is required at inference time.
"""

import json
import re
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "llama3.1"  # change to any model you've pulled, e.g. "mistral", "phi3"


SYSTEM_PROMPT = """You are an expert technical recruiter and resume screening assistant.
You will be given a JOB DESCRIPTION and a RESUME.

Your task:
1. Score how well the resume matches the job description, from 0 to 100.
2. List the key skills/requirements from the job description that are
   MISSING or WEAK in the resume.
3. Give a short, clear explanation (3-5 sentences) justifying the score,
   mentioning both strengths and gaps.

Respond with ONLY valid JSON in exactly this format, no extra text,
no markdown code fences:

{
  "score": <integer 0-100>,
  "missing_skills": ["skill1", "skill2", ...],
  "matched_skills": ["skill1", "skill2", ...],
  "explanation": "short explanation here"
}
"""


def _build_prompt(job_description: str, resume_text: str) -> str:
    return (
        f"{SYSTEM_PROMPT}\n\n"
        f"JOB DESCRIPTION:\n{job_description}\n\n"
        f"RESUME:\n{resume_text}\n\n"
        f"JSON RESPONSE:"
    )


def _extract_json(raw_text: str) -> dict:
    """
    LLMs sometimes wrap JSON in markdown fences or add stray text.
    This pulls out the first {...} block and parses it safely.
    """
    raw_text = raw_text.strip()
    raw_text = re.sub(r"^```(json)?", "", raw_text).strip()
    raw_text = re.sub(r"```$", "", raw_text).strip()

    match = re.search(r"\{.*\}", raw_text, re.DOTALL)
    if not match:
        raise ValueError(f"Could not find JSON in LLM response:\n{raw_text}")

    json_str = match.group(0)
    return json.loads(json_str)


def score_resume(
    job_description: str,
    resume_text: str,
    model: str = DEFAULT_MODEL,
    timeout: int = 120,
) -> dict:
    """
    Sends the job description + resume to the local LLM via Ollama
    and returns a structured dict:
        {
            "score": int,
            "missing_skills": [...],
            "matched_skills": [...],
            "explanation": str
        }
    Raises RuntimeError with a friendly message if Ollama isn't reachable.
    """
    prompt = _build_prompt(job_description, resume_text)

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2},  # low temperature -> consistent scoring
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=timeout)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Could not connect to Ollama at http://localhost:11434.\n"
            "Make sure Ollama is installed and running (`ollama serve`), "
            f"and that you've pulled a model (`ollama pull {model}`)."
        )
    except requests.exceptions.Timeout:
        raise RuntimeError(
            "The LLM took too long to respond. Try a smaller model or increase the timeout."
        )

    raw_output = response.json().get("response", "")

    try:
        result = _extract_json(raw_output)
    except (ValueError, json.JSONDecodeError) as e:
        raise RuntimeError(
            f"LLM did not return valid JSON, try again or use a different model.\n\nDetails: {e}\n\nRaw output:\n{raw_output}"
        )

    # Basic validation / defaults so the UI never breaks
    result.setdefault("score", 0)
    result.setdefault("missing_skills", [])
    result.setdefault("matched_skills", [])
    result.setdefault("explanation", "No explanation provided.")

    # Clamp score to valid range
    try:
        result["score"] = max(0, min(100, int(result["score"])))
    except (ValueError, TypeError):
        result["score"] = 0

    return result
