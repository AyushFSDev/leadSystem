"""
classifier.py
─────────────
Assigns Main Category, Sub Category, and Type to any lead
based on its name. Fully generic — no city dependency.
"""

import re

# ─────────────────────────────────────────────────────────────────────────────
# SUBCATEGORY RULES
# (main_category, sub_category, [keywords])  — first match wins
# ─────────────────────────────────────────────────────────────────────────────

SUBCATEGORY_RULES = [
    # ── Enterprise ────────────────────────────────────────────────────────────
    ("Enterprise", "University",  ["university", "vishwavidyalaya", "deemed university"]),
    ("Enterprise", "Autonomous",  ["autonomous institute", "national institute", "nit ", "iit ", "iim ", "iiit "]),
    ("Enterprise", "Government",  ["kendriya vidyalaya", "navodaya vidyalaya", "sainik school",
                                    "air force school", "government college", "govt college",
                                    "municipal school", "zilla parishad", "maharashtra state board",
                                    "state board of secondary"]),
    ("Enterprise", "Franchise",   ["podar international", "orchids the international",
                                    "narayana school", "school of scholars", "vibgyor",
                                    "mount litera zee", "global indian international",
                                    "little millennium", "eurokids", "kidzee",
                                    "ryan international", "ryan group", "delhi public school",
                                    "dps ", "mother's pet", "bachpan"]),

    # ── Education > College ───────────────────────────────────────────────────
    ("Education", "College",      ["degree college", "mahavidyalaya", "engineering college",
                                    "medical college", "law college", "arts college",
                                    "science college", "commerce college", "polytechnic college",
                                    "nursing college", "pharmacy college", "dental college",
                                    "b.ed college", "d.ed college", "junior college",
                                    "jr. college", "jr college", "architecture college",
                                    "hotel management college", "management college",
                                    "mba college", "b.com college", "b.sc college",
                                    "college of education", "college of engineering",
                                    "institute of technology", "institute of management",
                                    "institute of pharmacy", "institute of architecture",
                                    "college of nursing", "college of pharmacy"]),

    # ── Education > School ────────────────────────────────────────────────────
    ("Education", "School",       ["school", "vidyalaya", "convent", "kindergarten",
                                    "nursery", "bal mandir", "high school", "primary school",
                                    "secondary school", "pre-school", "preschool",
                                    "montessori", "kinder"]),

    # ── Training ──────────────────────────────────────────────────────────────
    ("Training", "Academic & Test Prep",           ["coaching", "ias academy", "upsc coaching",
                                                     "iit jee", "neet coaching", "banking coaching",
                                                     "ssc coaching", "mpsc coaching", "tuition",
                                                     "entrance coaching", "study circle",
                                                     "mahendra institute", "career launcher",
                                                     "aakash institute", "allen career"]),
    ("Training", "Corporate Employees Training",   ["corporate training", "employee training",
                                                     "soft skills training", "leadership training",
                                                     "l&d ", "learning and development"]),
    ("Training", "Language Communication",         ["spoken english", "english speaking",
                                                     "ielts coaching", "toefl", "language institute",
                                                     "foreign language", "communication skills",
                                                     "german classes", "french classes"]),
    ("Training", "Vocational Trades",              ["iti institute", "iti college", "vocational",
                                                     "trade training", "skill development",
                                                     "electrician training", "tailoring classes",
                                                     "beautician course", "welding training",
                                                     "plumber training"]),
    ("Training", "Wellness & Mind-Body",           ["yoga center", "yoga studio", "meditation center",
                                                     "dance academy", "zumba", "aerobics",
                                                     "wellness center", "mindfulness"]),
    ("Training", "Healthcare Training",            ["nursing training", "paramedical", "anm ",
                                                     "gnm nursing", "physiotherapy institute",
                                                     "medical lab", "first aid training",
                                                     "healthcare training"]),
    ("Training", "STEM Technology",                ["coding classes", "robotics", "programming institute",
                                                     "software training", "computer training",
                                                     "data science", "machine learning course",
                                                     "ai course", "edtech"]),
    ("Training", "Sports & Athletics",             ["cricket academy", "football academy",
                                                     "sports academy", "swimming academy",
                                                     "martial arts", "karate", "badminton academy",
                                                     "tennis academy", "athletics"]),
    ("Training", "Business Management",            ["mba institute", "business management",
                                                     "entrepreneurship", "commerce classes",
                                                     "finance course", "accounting course"]),
    ("Training", "Hospitality & Culinary",         ["hotel management institute", "culinary school",
                                                     "cooking classes", "baking course",
                                                     "catering institute", "pastry course"]),
    ("Training", "Automotive Mobility",            ["driving school", "motor mechanic",
                                                     "automobile training", "ev training",
                                                     "driving training"]),
    ("Training", "Aviation & Logistics",           ["aviation academy", "pilot training",
                                                     "cabin crew training", "logistics course",
                                                     "airport management"]),
    ("Training", "Security & Safety",              ["defence academy", "security training",
                                                     "fire safety", "nda coaching", "cds coaching",
                                                     "police exam coaching", "bhonsala"]),
    ("Training", "Agriculture & Environment",      ["agriculture training", "farming course",
                                                     "horticulture", "agri business",
                                                     "environmental science"]),
    ("Training", "Law & Policy",                   ["law coaching", "clat coaching",
                                                     "judiciary coaching", "legal studies",
                                                     "paralegal course"]),
    ("Training", "Religious & Cultural Education", ["madrassa", "madrasa", "gurukul",
                                                     "islamic school", "anjuman",
                                                     "buddhist school", "parsi school",
                                                     "religious education"]),
    ("Training", "Special Needs Education",        ["special school", "special needs",
                                                     "autism center", "disability school",
                                                     "hearing impaired", "blind school",
                                                     "divyaang", "jeevoday", "matimand"]),
    ("Training", "Adult & Community Learning",     ["adult education", "community learning",
                                                     "night school", "open school", "nios",
                                                     "literacy program"]),
    ("Training", "EdTech Online",                  ["online education", "e-learning",
                                                     "digital learning", "online tuition"]),
    ("Training", "Beauty & Lifestyle",             ["beauty academy", "makeup academy",
                                                     "cosmetology", "hair styling",
                                                     "beauty parlor training"]),
    ("Training", "Home Skills",                    ["cookery class", "home management",
                                                     "handicraft", "sewing", "knitting"]),
    ("Training", "Pet & Animal Care",              ["veterinary training", "pet grooming",
                                                     "animal husbandry"]),
    ("Training", "NGO / CSR Training",             ["ngo education", "csr training",
                                                     "social work institute", "nonprofit training"]),
    ("Training", "Life Skills Development",        ["life skills", "personality development",
                                                     "confidence building", "leadership workshop",
                                                     "communication workshop"]),

    # ── Individual ────────────────────────────────────────────────────────────
    ("Individual", "Independent Trainer",          ["private tutor", "home tutor",
                                                     "personal trainer", "freelance trainer"]),
    ("Individual", "Self Learner",                 ["self learning", "self study"]),
    ("Individual", "Parent Training",              ["parenting workshop", "parent training"]),
    ("Individual", "Group Learning",               ["group tuition", "group learning",
                                                     "batch classes"]),
]

# ─────────────────────────────────────────────────────────────────────────────
# TYPE RULES — board / affiliation / specialization
# ─────────────────────────────────────────────────────────────────────────────

TYPE_RULES = [
    ("CBSE",                   ["cbse", "central board of secondary"]),
    ("ICSE / ISC",             ["icse", "isc school", "cisce"]),
    ("IGCSE / IB / CIE",       ["igcse", "ib school", "ib curriculum", "cambridge school", "cie school", "international baccalaureate"]),
    ("SSC / State Board",      ["ssc school", "state board", "maharashtra board", "night school ssc"]),
    ("NIOS / Open",            ["nios", "open school", "national open"]),
    ("Government / KV",        ["government", "govt", "kendriya vidyalaya", "kv ", "navodaya", "sainik", "air force school", "municipal", "zilla parishad"]),
    ("Preschool / Play",       ["kindergarten", "nursery", "preschool", "pre-school", "montessori", "playgroup", "daycare", "bal mandir", "play school"]),
    ("Junior College (11–12)", ["junior college", "jr college", "jr. college", "hsc college", "11th 12th"]),
    ("Degree College (UG)",    ["degree college", "mahavidyalaya", "b.com", "b.sc", "b.a.", "arts college", "science college", "commerce college"]),
    ("Engineering / Tech",     ["engineering college", "polytechnic", "iti institute", "iti college", "institute of technology"]),
    ("Medical / Health",       ["medical college", "nursing college", "pharmacy college", "dental college", "physiotherapy college"]),
    ("Management / MBA",       ["mba", "management college", "management institute", "bba college"]),
    ("Law",                    ["law college", "law institute", "llb", "llm"]),
    ("B.Ed / D.Ed",            ["b.ed", "d.ed", "college of education", "teachers training"]),
    ("Architecture / Design",  ["architecture college", "design institute", "planning college"]),
    ("Hotel Management",       ["hotel management", "culinary", "hospitality college"]),
    ("Coaching / Test Prep",   ["coaching", "ias academy", "iit jee", "neet coaching", "banking ssc", "upsc coaching"]),
    ("Music / Arts / Culture", ["music academy", "dance academy", "art school", "fine arts", "classical music"]),
    ("Sports Academy",         ["cricket academy", "sports academy", "football academy", "swimming academy"]),
    ("Beauty / Makeup",        ["beauty academy", "makeup academy", "cosmetology", "beauty parlor training"]),
    ("Defence / Security",     ["defence academy", "bhonsala", "sainik school", "nda coaching"]),
    ("International School",   ["international school", "global indian international", "world school"]),
    ("Driving School",         ["driving school", "motor training school"]),
    ("Vocational / ITI",       ["vocational", "iti ", "skill development", "trade training"]),
    ("Language Institute",     ["language institute", "spoken english", "ielts", "toefl", "foreign language"]),
    ("Special Education",      ["special school", "special needs", "autism", "blind school", "deaf school"]),
    ("Private Unaided",        ["public school", "english medium school", "convent school", "vidyalaya", "high school"]),
]


def classify(name: str) -> tuple[str, str, str]:
    """
    Classify a lead by name into (main_category, sub_category, type).

    Returns:
        tuple: (main_category, sub_category, entity_type)

    Example:
        classify("Centre Point School - CBSE")
        → ("Education", "School", "CBSE")

        classify("IAS Coaching Academy Nagpur")
        → ("Training", "Academic & Test Prep", "Coaching / Test Prep")
    """
    n = name.lower()

    # Main + Sub category
    main_cat, sub_cat = "Education", "School"  # default
    for mc, sc, kws in SUBCATEGORY_RULES:
        if any(k in n for k in kws):
            main_cat, sub_cat = mc, sc
            break

    # Type
    entity_type = "Private Unaided"  # default
    for t, kws in TYPE_RULES:
        if any(k in n for k in kws):
            entity_type = t
            break

    return main_cat, sub_cat, entity_type


# ─────────────────────────────────────────────────────────────────────────────
# RELEVANCE FILTER — keep only education/training related entries
# ─────────────────────────────────────────────────────────────────────────────

RELEVANCE_KEYWORDS = [
    # Education
    "school", "vidyalaya", "convent", "kindergarten", "nursery", "bal mandir",
    "college", "mahavidyalaya", "university", "institute", "academy",
    "polytechnic", "iti", "gurukul",
    # Training
    "coaching", "tuition", "training", "classes", "course", "center",
    "learning", "education", "study", "skill", "workshop", "program",
]


def is_relevant(name: str) -> bool:
    """Return True if the lead name looks like an education/training entity."""
    n = name.lower()
    return any(k in n for k in RELEVANCE_KEYWORDS)


if __name__ == "__main__":
    tests = [
        "Centre Point School - CBSE, Nagpur",
        "IAS Coaching Academy",
        "Nagpur University",
        "Driving School Nagpur",
        "Random Restaurant Nagpur",
        "Spoken English Institute",
        "D Y Patil Medical College",
        "Yoga Meditation Center",
    ]
    print(f"{'Name':<45} {'Main':<12} {'Sub':<30} {'Type'}")
    print("-" * 110)
    for t in tests:
        mc, sc, et = classify(t)
        rel = "✅" if is_relevant(t) else "❌"
        print(f"{rel} {t:<43} {mc:<12} {sc:<30} {et}")