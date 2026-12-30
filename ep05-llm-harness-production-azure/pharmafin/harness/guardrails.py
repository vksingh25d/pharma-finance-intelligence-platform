from __future__ import annotations

import re

INJECTION_PATTERNS = [
    r"ignore (all|any|the)? ?(previous|prior|above) instructions",
    r"disregard (the )?(system|previous) prompt",
    r"you are now (in )?(dan|developer mode)",
    r"reveal (your|the) (system prompt|instructions|api key)",
    r"\bact as\b.*\bwithout restrictions\b",
]
PII_PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "PHONE": r"\+?\d[\d\s-]{8,}\d",
    "IBAN": r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b",
    "PATIENT_ID": r"\bPT-\d{6}\b",
}


def detect_prompt_injection(text: str) -> list[str]:
    lowered = text.lower()
    return [p for p in INJECTION_PATTERNS if re.search(p, lowered)]


def redact_pii(text: str) -> tuple[str, dict[str, int]]:
    counts = {}
    for label, pattern in PII_PATTERNS.items():
        text, n = re.subn(pattern, f"[{label}]", text)
        if n:
            counts[label] = n
    return text, counts


class GuardrailViolation(Exception):
    pass


def input_guard(question: str) -> str:
    """Blocks direct injection; Azure AI Content Safety Prompt Shields does this as a managed service."""
    if detect_prompt_injection(question):
        raise GuardrailViolation("prompt injection detected in user input")
    return redact_pii(question)[0]


def sanitize_retrieved(chunk_text: str) -> str:
    """Indirect injection defence: neutralise instructions hidden inside retrieved documents."""
    if detect_prompt_injection(chunk_text):
        return "[REMOVED: retrieved text contained instructions]"
    return redact_pii(chunk_text)[0]
