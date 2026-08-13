"""Deterministic input sanitization for model-bound text ([08 §A.3]).

Strips unsafe control characters, normalizes unicode (NFKC), and caps length.
Legitimate property/research text (letters, digits, punctuation, newlines, tabs)
is preserved. This is NOT a prompt-injection detector — content is neutralized as
DATA by the pipeline's system prompts (Batch 4); the comprehensive detector is M3.
"""

from __future__ import annotations

import re
import unicodedata

# Control chars except tab (\x09), newline (\x0a), carriage return (\x0d).
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

DEFAULT_MAX_CHARS = 200_000


def sanitize_text(text: str, *, max_chars: int = DEFAULT_MAX_CHARS) -> str:
    normalized = unicodedata.normalize("NFKC", text)
    cleaned = _CONTROL_RE.sub("", normalized)
    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars]
    return cleaned
