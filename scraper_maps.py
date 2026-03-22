"""
scraper_maps.py
───────────────
Generic Google Maps scraper.
City name is passed at runtime — no hardcoded city anywhere.
Chrome restarts every RESTART_EVERY queries to prevent crashes.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import re

# Restart Chrome every N queries (prevents InvalidSessionIdException)
RESTART_EVERY = 5

# Generic education/training keywords for relevance filter
EDUCATION_KEYWORDS = [
    "school", "vidyalaya", "convent", "kindergarten", "nursery", "bal mandir",
    "college", "mahavidyalaya", "university", "institute", "academy",
    "polytechnic", "iti", "coaching", "tuition", "training", "classes",
    "course", "center", "learning", "education", "study", "skill",
    "workshop", "program", "gurukul",
]


def build_driver(headless: bool = False) -> webdriver.Chrome:
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--lang=en-US")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })
    return driver


def quit_driver(driver):
    try:
        driver.quit()
    except Exception:
        pass


def scroll_panel(driver, scrolls: int = 20, delay: float = 1.0):
    """Scroll the Maps results panel to load more places."""
    try:
        panel = driver.find_element(By.CSS_SELECTOR, 'div[role="feed"]')
        for _ in range(scrolls):
            driver.execute_script("arguments[0].scrollTop += 800;", panel)
            time.sleep(delay)
            try:
                driver.find_element(By.XPATH, '//*[contains(text(),"end of the list")]')
                break
            except Exception:
                pass
    except Exception:
        for _ in range(scrolls):
            driver.execute_script("window.scrollBy(0, 800);")
            time.sleep(delay)


def safe_text(driver, css=None, xpath=None) -> str:
    try:
        el = (driver.find_element(By.CSS_SELECTOR, css)
              if css else driver.find_element(By.XPATH, xpath))
        return el.text.strip()
    except Exception:
        return ""


def safe_attr(driver, xpath, attr="href") -> str:
    try:
        val = driver.find_element(By.XPATH, xpath).get_attribute(attr)
        return val.strip() if val else ""
    except Exception:
        return ""


def scrape_query(driver, query: str, city: str, max_per_query: int,
                 seen: set, apply_filter: bool = True) -> list[dict]:
    """
    Scrape one Google Maps query.
    - city: used as fallback address value only
    - apply_filter: if True, skip results that don't look education-related
    """
    data = []
    url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
    print(f"\n  🔍 '{query}'")

    driver.get(url)

    try:
        WebDriverWait(driver, 12).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a.hfpxzc'))
        )
    except Exception:
        print("  ⚠️  Timeout / no results")
        return data

    time.sleep(2)
    scroll_panel(driver, scrolls=20, delay=1.0)

    places = driver.find_elements(By.CSS_SELECTOR, 'a.hfpxzc')
    print(f"  📍 {len(places)} places found")

    new = 0
    for place in places[:max_per_query]:
        try:
            place.click()
            time.sleep(2.5)

            name = safe_text(driver, css='h1.DUwDvf') or safe_text(driver, css='h1')
            if not name:
                continue

            # Dedup
            key = re.sub(r'\s+', '', name.lower())
            if key in seen:
                continue

            # Relevance filter (can disable for very specific queries)
            if apply_filter and not any(k in name.lower() for k in EDUCATION_KEYWORDS):
                continue

            seen.add(key)

            address   = safe_text(driver, xpath='//button[@data-item-id="address"]')
            phone_raw = safe_text(driver, xpath='//button[contains(@data-item-id,"phone")]')
            phone     = re.sub(r'[^\d\+\-\s\(\)]', '', phone_raw).strip()
            website   = safe_attr(driver, xpath='//a[contains(@data-item-id,"authority")]')

            # Clean address — strip Google Maps location icon
            clean_addr = re.sub(r'[\ue0c8\ue0c9]', '', address)
            clean_addr = re.sub(r'\s+', ' ', clean_addr).strip()

            data.append({
                "name":    name,
                "address": clean_addr or city,
                "phone":   phone,
                "website": website,
                "email":   "",
                "source":  "google_maps"
            })
            new += 1

        except Exception:
            continue

    print(f"  ✅ New: {new}  |  Total unique: {len(seen)}")
    return data


def get_maps(city: str, queries: list[str], max_results: int = 60,
             headless: bool = False) -> list[dict]:
    """
    Scrape Google Maps for a city using the provided query list.
    Queries are already city-injected (from query_builder.build_queries).
    Chrome restarts every RESTART_EVERY queries to prevent crashes.

    Args:
        city:        City name (used for fallback address only)
        queries:     List of search query strings (city already embedded)
        max_results: Max places to click per query
        headless:    Run Chrome in background

    Returns:
        List of lead dicts: name, address, phone, website, email, source
    """
    all_data = []
    seen = set()
    total_q = len(queries)
    driver = None

    for qi, query in enumerate(queries):

        # Restart Chrome at start and every RESTART_EVERY queries
        if qi % RESTART_EVERY == 0:
            if driver is not None:
                quit_driver(driver)
                print(f"\n  🔄 Chrome restart (query {qi+1}/{total_q})...")
                time.sleep(2)
            else:
                print(f"\n  🚀 Chrome start (query {qi+1}/{total_q})...")
            driver = build_driver(headless=headless)

        try:
            results = scrape_query(driver, query, city, max_results, seen)
            all_data.extend(results)
        except Exception as e:
            print(f"  ❌ Query failed: {e} — restarting Chrome and retrying...")
            quit_driver(driver)
            time.sleep(3)
            driver = build_driver(headless=headless)
            try:
                results = scrape_query(driver, query, city, max_results, seen)
                all_data.extend(results)
            except Exception as e2:
                print(f"  ❌ Retry failed: {e2} — skipping query")

        print(f"  📊 Running total: {len(all_data)} leads")
        time.sleep(2)

    quit_driver(driver)
    print(f"\n  🎯 Maps FINAL: {len(all_data)} unique leads across {total_q} queries")
    return all_data