"""
╔══════════════════════════════════════════════════════════════════╗
║              🚀 UNIVERSAL LEAD GENERATION ENGINE                 ║
║                                                                  ║
║   Works for ANY city + ANY category combination.                 ║
║   Just change CITY and MODE below — nothing else.                ║
║                                                                  ║
║   Modes available:                                               ║
║     Education  → "school" | "college" | "education"             ║
║     Training   → "training" (all sub-types) OR any single:      ║
║                  "academic" | "corporate" | "language" |         ║
║                  "vocational" | "wellness" | "healthcare" |      ║
║                  "stem" | "sports" | "business" |               ║
║                  "hospitality" | "automotive" | "aviation" |    ║
║                  "security" | "agriculture" | "law" |           ║
║                  "religious" | "special_needs" | "adult" |      ║
║                  "edtech" | "beauty" | "home_skills" |          ║
║                  "pet" | "ngo" | "life_skills"                  ║
║     Combined   → "all" (every category at once)                  ║
╚══════════════════════════════════════════════════════════════════╝
"""

import csv
import os
import re
from datetime import datetime
from collections import Counter

from query_builder      import build_queries
from scraper_justdial   import get_justdial
from scraper_maps       import get_maps
from cleaner            import clean_data
from ai_engine          import score_lead, label
from classifier         import classify

# ═════════════════════════════════════════════════════════════════════════════
# ⚙️  CONFIG — ONLY CHANGE THESE TWO LINES FOR A NEW RUN
# ═════════════════════════════════════════════════════════════════════════════
CITY = "Nagpur"          # ← any Indian city: "Pune", "Mumbai", "Delhi", etc.
MODE = "training"        # ← see modes listed above

# ─── Advanced config (usually no need to touch) ───────────────────────────
MIN_SCORE      = 7       # drop leads with score below this
MAX_PER_QUERY  = 60      # max places to scrape per Maps query
HEADLESS       = False   # True = Chrome runs in background (no window)
USE_JUSTDIAL   = True    # toggle JustDial scraping
USE_MAPS       = True    # toggle Google Maps scraping

# JustDial category string (used if USE_JUSTDIAL=True)
# Maps automatically to MODE; override here if needed:
JD_CATEGORY_OVERRIDE = None  # e.g. "coaching classes" — None = auto-detect
# ═════════════════════════════════════════════════════════════════════════════


# ─────────────────────────────────────────────────────────────────────────────
# JustDial category auto-mapping
# ─────────────────────────────────────────────────────────────────────────────
JD_CATEGORY_MAP = {
    "school":        "schools",
    "college":       "colleges",
    "education":     "schools",
    "academic":      "coaching classes",
    "corporate":     "corporate training",
    "language":      "spoken english classes",
    "vocational":    "vocational training",
    "wellness":      "yoga classes",
    "healthcare":    "nursing institute",
    "stem":          "computer training",
    "sports":        "sports academy",
    "business":      "management institute",
    "hospitality":   "hotel management institute",
    "automotive":    "driving school",
    "aviation":      "aviation academy",
    "security":      "defence academy",
    "agriculture":   "agriculture training",
    "law":           "law coaching",
    "religious":     "madrassa",
    "special_needs": "special school",
    "adult":         "adult education",
    "edtech":        "online education",
    "beauty":        "beauty academy",
    "home_skills":   "cookery classes",
    "pet":           "veterinary training",
    "ngo":           "ngo education",
    "life_skills":   "personality development",
    "training":      "training institute",
    "all":           "education institute",
}


def get_jd_category(mode: str) -> str:
    if JD_CATEGORY_OVERRIDE:
        return JD_CATEGORY_OVERRIDE
    return JD_CATEGORY_MAP.get(mode.lower(), mode)


# ─────────────────────────────────────────────────────────────────────────────
def save_csv(leads: list[dict], filepath: str):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    fieldnames = [
        "name", "main_category", "sub_category", "type",
        "phone", "address", "website", "score", "priority", "source"
    ]
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(leads)
    print(f"\n💾 Saved {len(leads)} leads → {filepath}")


def print_summary(raw, cleaned, final):
    mc   = Counter(r["main_category"] for r in final)
    sc   = Counter(r["sub_category"]  for r in final)
    hot  = sum(1 for r in final if r["score"] >= 9)
    good = sum(1 for r in final if 7 <= r["score"] < 9)

    print("\n" + "═" * 58)
    print("📊  SUMMARY")
    print("═" * 58)
    print(f"  City             : {CITY}")
    print(f"  Mode             : {MODE.upper()}")
    print(f"  Raw scraped      : {len(raw):>5}")
    print(f"  After cleaning   : {len(cleaned):>5}")
    print(f"  Final (≥{MIN_SCORE}/10)   : {len(final):>5} 🔥")
    print(f"\n  🔥 HOT  (9–10)   : {hot}")
    print(f"  ✅ GOOD (7–8)    : {good}")
    print(f"\n  By Main Category:")
    for k, v in mc.most_common():
        print(f"    {k:<20} : {v}")
    print(f"\n  By Sub-Category:")
    for k, v in sc.most_common():
        print(f"    {k:<35} : {v}")
    print("═" * 58)


def run():
    print("\n" + "═" * 58)
    print(f"🚀 UNIVERSAL LEAD ENGINE")
    print(f"   City   : {CITY}")
    print(f"   Mode   : {MODE.upper()}")
    print(f"   Time   : {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("═" * 58 + "\n")

    all_raw = []

    # ── STEP 1: Build queries ─────────────────────────────────────────────────
    queries = build_queries(CITY, MODE)
    print(f"📋 {len(queries)} queries generated for '{CITY}' + '{MODE}'")

    # ── STEP 2: Scrape JustDial ───────────────────────────────────────────────
    if USE_JUSTDIAL:
        jd_cat = get_jd_category(MODE)
        print(f"\n🟢 JustDial → '{CITY}' + '{jd_cat}'")
        jd = get_justdial(CITY, jd_cat)
        all_raw.extend(jd)
        print(f"   JD: {len(jd)} leads")

    # ── STEP 3: Scrape Google Maps ────────────────────────────────────────────
    if USE_MAPS:
        print(f"\n🔵 Google Maps → {len(queries)} queries for '{CITY}'")
        gm = get_maps(CITY, queries, max_results=MAX_PER_QUERY, headless=HEADLESS)
        all_raw.extend(gm)
        print(f"   Maps: {len(gm)} leads")

    print(f"\n📥 Total raw: {len(all_raw)}")
    if not all_raw:
        print("⚠️  No data collected. Check network or try again.")
        return []

    # ── STEP 4: Clean ─────────────────────────────────────────────────────────
    print("\n🧹 Cleaning...")
    cleaned = clean_data(all_raw)

    # ── STEP 5: Classify + Score ──────────────────────────────────────────────
    print(f"\n🏷️  Classifying + Scoring {len(cleaned)} leads...")
    final = []

    for i, item in enumerate(cleaned):
        mc, sc, et = classify(item["name"])
        item["main_category"] = mc
        item["sub_category"]  = sc
        item["type"]          = et

        score = score_lead(item)
        item["score"]    = score
        item["priority"] = label(score)

        if (i + 1) % 50 == 0 or i == 0:
            print(f"  [{i+1:>4}/{len(cleaned)}] "
                  f"{item['name'][:38]:<38} "
                  f"[{mc} › {sc}]  {score}/10 {item['priority']}")

        if score >= MIN_SCORE:
            final.append(item)

    # Sort: by category, then by score desc
    final.sort(key=lambda x: (x["main_category"], x["sub_category"], -x["score"]))

    # ── STEP 6: Save ──────────────────────────────────────────────────────────
    ts  = datetime.now().strftime("%Y%m%d_%H%M")
    out = f"data/leads_{CITY}_{MODE}_{ts}.csv"
    save_csv(final, out)
    print_summary(all_raw, cleaned, final)
    print(f"\n🎯 DONE → {out}")

    return final


if __name__ == "__main__":
    run()