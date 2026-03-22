"""
scraper_justdial.py
───────────────────
Generic JustDial scraper.
City and category are passed at runtime — no hardcoded values.
"""

import re
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent":      "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection":      "keep-alive",
}


def _extract_phone(text: str) -> str:
    phones = re.findall(
        r'[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}', text
    )
    return phones[0] if phones else ""


def get_justdial(city: str, category: str, pages: int = 9) -> list[dict]:
    """
    Scrape JustDial for city + category.

    Args:
        city:     Any city name e.g. "Pune", "Mumbai", "Delhi"
        category: Search category e.g. "schools", "colleges", "coaching"
        pages:    Number of pages to scrape (default 9)

    Returns:
        List of lead dicts.
    """
    results  = []
    seen     = set()
    jd_city  = city.replace(" ", "-")
    jd_cat   = category.replace(" ", "-")

    for page in range(1, pages + 1):
        url = f"https://www.justdial.com/{jd_city}/{jd_cat}/page-{page}"
        print(f"  📄 JustDial page {page} → {url}")

        try:
            res = requests.get(url, headers=HEADERS, timeout=10)
            if res.status_code != 200:
                print(f"  ⚠️  Status {res.status_code}, stopping JD scrape.")
                break

            soup = BeautifulSoup(res.text, "html.parser")

            items = (
                soup.find_all("div", class_="resultbox_info") or
                soup.find_all("li",  class_="cntanr") or
                soup.find_all("div", class_=re.compile(r'resultbox', re.I))
            )

            if not items:
                print(f"  ⛔ No items on page {page}, stopping.")
                break

            for item in items:
                name_tag = item.find(
                    ["h2", "h3", "span"],
                    class_=re.compile(r'name|title', re.I)
                )
                name = name_tag.get_text(strip=True) if name_tag else ""
                if not name:
                    continue

                key = re.sub(r'\s+', '', name.lower())
                if key in seen:
                    continue
                seen.add(key)

                addr_tag = item.find(
                    "span", class_=re.compile(r'addr|adr', re.I)
                )
                address = addr_tag.get_text(strip=True) if addr_tag else city

                phone_tag = item.find(
                    class_=re.compile(r'phone|tel|contact', re.I)
                )
                phone = _extract_phone(phone_tag.get_text()) if phone_tag else ""

                results.append({
                    "name":    name,
                    "address": address,
                    "phone":   phone,
                    "website": "",
                    "email":   "",
                    "source":  "justdial"
                })

        except requests.exceptions.RequestException as e:
            print(f"  ❌ Request error page {page}: {e}")

        time.sleep(1.5)

    print(f"  ✅ JustDial total: {len(results)} leads")
    return results