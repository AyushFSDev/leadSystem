"""
cleaner.py
──────────
Cleans and deduplicates raw lead data.
Fully generic — no city or category dependency.
"""

import re

BLOCKED_EMAIL_DOMAINS = {
    "example.com", "test.com", "noreply.com", "no-reply.com",
    "donotreply.com", "placeholder.com", "sample.com"
}


def _normalize_key(name: str) -> str:
    """Lowercase, strip spaces — used for dedup comparison."""
    return re.sub(r'\s+', '', name.lower().strip())


def _clean_phone(phone: str) -> str:
    """Return empty string if phone looks fake or too short."""
    if not phone:
        return ""
    digits = re.sub(r'\D', '', phone)
    if len(digits) < 7 or len(digits) > 13:
        return ""
    if len(set(digits)) <= 2:          # e.g. 9999999999 or 0000000000
        return ""
    return phone.strip()


def _clean_email(email: str) -> str:
    """Return empty string if email is clearly fake."""
    if not email:
        return ""
    e = email.lower().strip()
    if not re.match(r'^[^@]+@[^@]+\.[^@]+$', e):
        return ""
    domain = e.split('@')[-1]
    if domain in BLOCKED_EMAIL_DOMAINS:
        return ""
    return e


def _clean_address(address: str) -> str:
    """Strip Google Maps icon characters and normalize whitespace."""
    addr = re.sub(r'[\ue0c8\ue0c9\ue0ca]', '', address)
    return re.sub(r'\s+', ' ', addr).strip()


def _clean_website(website: str) -> str:
    if not website:
        return ""
    w = website.strip()
    if w and not w.startswith("http"):
        w = "https://" + w
    return w


def clean_data(data: list[dict]) -> list[dict]:
    """
    Deduplicate and clean a list of raw lead dicts.

    Each dict should have keys: name, phone, email, website, address, source
    Returns a cleaned list with no duplicates and validated fields.
    """
    seen = set()
    cleaned = []

    for item in data:
        name = item.get("name", "").strip()
        if not name:
            continue

        key = _normalize_key(name)
        if key in seen:
            continue
        seen.add(key)

        cleaned.append({
            "name":    name.title(),
            "phone":   _clean_phone(item.get("phone", "")),
            "email":   _clean_email(item.get("email", "")),
            "website": _clean_website(item.get("website", "")),
            "address": _clean_address(item.get("address", "")),
            "source":  item.get("source", ""),
        })

    removed = len(data) - len(cleaned)
    print(f"  🧹 Cleaner: {len(data)} → {len(cleaned)} (removed {removed} duplicates/junk)")
    return cleaned