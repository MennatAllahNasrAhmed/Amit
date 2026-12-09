"""Optional LLM fallback for free-text diabetes questions.

Enabled only if ANTHROPIC_API_KEY is set and the `anthropic` package is installed. Without it,
answer() returns None and the chatbot uses its built-in FAQ instead.

Privacy: the chat engine calls this ONLY after the user consented, and only ever passes the single
free-text question, never the health answers. The LLM never computes the risk estimate; that always
comes from the ML model.
"""
import logging
import os

log = logging.getLogger("glucocare")

SYSTEM = """You are a health-awareness assistant inside the GlucoCare app.
Reply in the SAME language as the user's question: Egyptian colloquial Arabic if they write Arabic,
simple English if they write English. Keep it brief (3 sentences maximum).
Strict rules:
- Never diagnose, and never tell anyone they have or don't have diabetes.
- Never advise on medication or doses (insulin or otherwise), or on changing treatment.
- If the message mentions dangerous symptoms (vomiting with intense thirst, rapid breathing, confusion,
  fainting), direct the person to emergency care immediately.
- If the question is outside diabetes and general health, politely decline and steer back.
- If you are unsure, say so and refer the person to a doctor.
- Never compute a risk percentage yourself; the estimate comes from the ML model only."""

_client = None


def _get_client():
    global _client
    if _client is None:
        import anthropic
        _client = anthropic.Anthropic(timeout=15.0)
    return _client


def available() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def answer(question: str, lang: str = "ar"):
    if not available():
        return None
    try:
        resp = _get_client().messages.create(
            model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
            max_tokens=400,
            system=SYSTEM,
            messages=[{"role": "user", "content": question[:500]}],
        )
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text").strip()
        return text or None
    except Exception:  # noqa: BLE001 - any failure must degrade to the FAQ fallback, never break the chat
        log.warning("LLM call failed; falling back to FAQ")
        return None
