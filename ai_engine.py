"""
ai_engine.py
────────────
Scores leads 1–10.
Uses Ollama llama3 if running, else falls back to rule-based scoring.
Fully generic — no city or category dependency.
"""

import re
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL      = "llama3"

PROMPT = """You are a B2B lead quality evaluator. Score this education/training lead from 1 to 10.

Scoring guide:
- 10 = name + phone + website + email
- 9  = name + phone + website
- 8  = name + phone + full address
- 7  = name + phone only
- 5  = name + website only (no phone)
- 3  = name + address only
- 2  = name only

Lead:
Name: {name}
Phone: {phone}
Website: {website}
Email: {email}
Address: {address}

Reply with a SINGLE integer 1-10. Nothing else."""


def _rule_score(lead: dict) -> int:
    """Offline rule-based scoring. Phone = most valuable field."""
    phone   = re.sub(r'\D', '', lead.get('phone', ''))
    website = lead.get('website', '').strip()
    email   = lead.get('email', '').strip()
    address = lead.get('address', '').strip()

    has_phone   = len(phone) >= 7
    has_website = bool(website)
    has_email   = bool(email) and '@' in email
    has_address = len(address) > 10

    if has_phone and has_website and has_email: return 10
    if has_phone and has_website:               return 9
    if has_phone and has_address:               return 8
    if has_phone:                               return 7
    if has_website:                             return 5
    if has_address:                             return 3
    return 2


def score_lead(lead: dict) -> int:
    """
    Score a lead 1–10.
    Tries Ollama first; falls back to rule-based if Ollama unavailable.
    """
    try:
        res = requests.post(OLLAMA_URL, json={
            "model":  MODEL,
            "prompt": PROMPT.format(
                name=lead.get('name', ''),
                phone=lead.get('phone', ''),
                website=lead.get('website', ''),
                email=lead.get('email', ''),
                address=lead.get('address', ''),
            ),
            "stream": False
        }, timeout=15)

        if res.status_code == 200:
            output = res.json().get("response", "")
            nums = re.findall(r'\b(10|[1-9])\b', output)
            if nums:
                return int(nums[0])
    except Exception:
        pass  # Ollama not running — use fallback

    return _rule_score(lead)


def label(score: int) -> str:
    if score >= 9:  return "🔥 HOT"
    if score >= 7:  return "✅ GOOD"
    if score >= 5:  return "⚠️ AVERAGE"
    return "❌ POOR"