"""
query_builder.py
────────────────
Generates Google Maps search queries for any city + category combination.
All queries are city-agnostic templates — city name is injected at runtime.
"""

# ─────────────────────────────────────────────────────────────────────────────
# QUERY TEMPLATES  →  {city} placeholder is replaced at runtime
# ─────────────────────────────────────────────────────────────────────────────

QUERY_TEMPLATES = {

    # ── EDUCATION ─────────────────────────────────────────────────────────────
    "school": [
        "schools in {city}",
        "CBSE school {city}",
        "ICSE school {city}",
        "English medium school {city}",
        "convent school {city}",
        "international school {city}",
        "high school {city}",
        "vidyalaya {city}",
        "primary school {city}",
        "secondary school {city}",
        "kindergarten nursery {city}",
        "IGCSE IB school {city}",
        "public school {city}",
        "private school {city}",
        "government school {city}",
    ],

    "college": [
        "degree college {city}",
        "arts commerce science college {city}",
        "autonomous college {city}",
        "affiliated college {city}",
        "engineering college {city}",
        "polytechnic college {city}",
        "ITI institute {city}",
        "medical college {city}",
        "nursing college {city}",
        "pharmacy college {city}",
        "dental college {city}",
        "MBA college {city}",
        "law college {city}",
        "management institute {city}",
        "junior college {city}",
        "hotel management college {city}",
        "architecture college {city}",
        "D.Ed B.Ed college {city}",
        "mahavidyalaya {city}",
        "B.Com B.Sc college {city}",
        "university {city}",
    ],

    # ── TRAINING ──────────────────────────────────────────────────────────────
    "academic_test_prep": [
        "coaching classes {city}",
        "IAS UPSC coaching {city}",
        "IIT JEE NEET coaching {city}",
        "banking SSC coaching {city}",
        "MPSC coaching {city}",
        "competitive exam coaching {city}",
        "entrance exam coaching {city}",
        "tuition classes {city}",
        "private tuition {city}",
        "science academy {city}",
        "study circle {city}",
    ],

    "corporate_training": [
        "corporate training institute {city}",
        "employee training center {city}",
        "soft skills training {city}",
        "leadership training {city}",
        "HR training institute {city}",
        "L&D corporate learning {city}",
        "professional development center {city}",
    ],

    "language_communication": [
        "spoken English classes {city}",
        "English speaking course {city}",
        "IELTS TOEFL coaching {city}",
        "foreign language institute {city}",
        "German French classes {city}",
        "communication skills training {city}",
        "language learning center {city}",
    ],

    "vocational_trades": [
        "ITI vocational training {city}",
        "skill development center {city}",
        "trade training institute {city}",
        "electrician plumber training {city}",
        "tailoring stitching classes {city}",
        "welding fabrication training {city}",
        "beautician course {city}",
    ],

    "wellness_mind_body": [
        "yoga center {city}",
        "meditation center {city}",
        "fitness training center {city}",
        "dance academy {city}",
        "zumba aerobics classes {city}",
        "wellness coaching {city}",
        "mindfulness training {city}",
    ],

    "healthcare_training": [
        "nursing training institute {city}",
        "paramedical institute {city}",
        "ANM GNM nursing college {city}",
        "first aid training {city}",
        "healthcare training center {city}",
        "physiotherapy institute {city}",
        "medical lab technician course {city}",
    ],

    "stem_technology": [
        "coding classes {city}",
        "robotics STEM classes {city}",
        "programming institute {city}",
        "software training institute {city}",
        "computer training center {city}",
        "data science course {city}",
        "AI machine learning course {city}",
    ],

    "sports_athletics": [
        "cricket academy {city}",
        "football academy {city}",
        "sports academy {city}",
        "swimming coaching {city}",
        "martial arts karate {city}",
        "badminton tennis academy {city}",
        "athletics coaching {city}",
    ],

    "business_management": [
        "MBA institute {city}",
        "business management course {city}",
        "entrepreneurship training {city}",
        "startup incubator {city}",
        "commerce classes {city}",
        "finance accounting course {city}",
    ],

    "hospitality_culinary": [
        "hotel management institute {city}",
        "culinary school {city}",
        "cooking classes {city}",
        "baking pastry course {city}",
        "hospitality training {city}",
        "catering institute {city}",
    ],

    "automotive_mobility": [
        "driving school {city}",
        "automobile training institute {city}",
        "motor mechanic course {city}",
        "EV electric vehicle training {city}",
        "driving training center {city}",
    ],

    "aviation_logistics": [
        "aviation academy {city}",
        "pilot training {city}",
        "cabin crew training {city}",
        "logistics supply chain course {city}",
        "airport management course {city}",
    ],

    "security_safety": [
        "defence academy {city}",
        "security training institute {city}",
        "fire safety training {city}",
        "NDA CDS coaching {city}",
        "police exam coaching {city}",
    ],

    "agriculture_environment": [
        "agriculture training institute {city}",
        "farming course {city}",
        "horticulture training {city}",
        "environmental science course {city}",
        "agri business management {city}",
    ],

    "law_policy": [
        "law coaching {city}",
        "CLAT coaching {city}",
        "legal studies institute {city}",
        "judiciary coaching {city}",
        "paralegal course {city}",
    ],

    "religious_cultural": [
        "madrassa {city}",
        "gurukul {city}",
        "religious education center {city}",
        "music classical training {city}",
        "cultural arts academy {city}",
    ],

    "special_needs": [
        "special needs school {city}",
        "autism center {city}",
        "disability education center {city}",
        "hearing impaired school {city}",
        "special education institute {city}",
    ],

    "adult_community": [
        "adult education center {city}",
        "community learning center {city}",
        "open school {city}",
        "night school {city}",
        "literacy program {city}",
    ],

    "edtech_online": [
        "online education center {city}",
        "e-learning institute {city}",
        "edtech company {city}",
        "digital learning center {city}",
    ],

    "beauty_lifestyle": [
        "beauty academy {city}",
        "makeup artist course {city}",
        "cosmetology institute {city}",
        "hair styling course {city}",
        "beauty parlor training {city}",
    ],

    "home_skills": [
        "cookery class {city}",
        "home management course {city}",
        "handicraft training {city}",
        "sewing knitting classes {city}",
    ],

    "pet_animal_care": [
        "veterinary training {city}",
        "pet grooming course {city}",
        "animal husbandry training {city}",
    ],

    "ngo_csr": [
        "NGO education program {city}",
        "CSR training center {city}",
        "social work institute {city}",
        "nonprofit skill training {city}",
    ],

    "life_skills": [
        "life skills training {city}",
        "personality development {city}",
        "communication workshop {city}",
        "confidence building course {city}",
        "leadership workshop {city}",
    ],
}

# ─────────────────────────────────────────────────────────────────────────────
# CATEGORY → MODE mapping
# Maps the MODE config string to which query templates to use
# ─────────────────────────────────────────────────────────────────────────────

MODE_TO_CATEGORIES = {
    # Education
    "school":    ["school"],
    "college":   ["college"],
    "education": ["school", "college"],

    # Training (individual)
    "academic":      ["academic_test_prep"],
    "corporate":     ["corporate_training"],
    "language":      ["language_communication"],
    "vocational":    ["vocational_trades"],
    "wellness":      ["wellness_mind_body"],
    "healthcare":    ["healthcare_training"],
    "stem":          ["stem_technology"],
    "sports":        ["sports_athletics"],
    "business":      ["business_management"],
    "hospitality":   ["hospitality_culinary"],
    "automotive":    ["automotive_mobility"],
    "aviation":      ["aviation_logistics"],
    "security":      ["security_safety"],
    "agriculture":   ["agriculture_environment"],
    "law":           ["law_policy"],
    "religious":     ["religious_cultural"],
    "special_needs": ["special_needs"],
    "adult":         ["adult_community"],
    "edtech":        ["edtech_online"],
    "beauty":        ["beauty_lifestyle"],
    "home_skills":   ["home_skills"],
    "pet":           ["pet_animal_care"],
    "ngo":           ["ngo_csr"],
    "life_skills":   ["life_skills"],

    # Grouped bundles
    "training": [
        "academic_test_prep", "corporate_training", "language_communication",
        "vocational_trades", "wellness_mind_body", "healthcare_training",
        "stem_technology", "sports_athletics", "business_management",
        "hospitality_culinary", "automotive_mobility", "aviation_logistics",
        "security_safety", "agriculture_environment", "law_policy",
        "religious_cultural", "special_needs", "adult_community",
        "edtech_online", "beauty_lifestyle", "home_skills",
        "pet_animal_care", "ngo_csr", "life_skills",
    ],

    # All-in-one
    "all": list(QUERY_TEMPLATES.keys()),
}


def build_queries(city: str, mode: str) -> list[str]:
    """
    Build a list of Google Maps search queries for the given city and mode.

    Args:
        city: City name e.g. "Nagpur", "Pune", "Mumbai"
        mode: One of the keys in MODE_TO_CATEGORIES e.g. "school", "training", "all"

    Returns:
        List of query strings with city injected.

    Example:
        build_queries("Pune", "school")
        → ["schools in Pune", "CBSE school Pune", ...]
    """
    categories = MODE_TO_CATEGORIES.get(mode.lower())
    if not categories:
        raise ValueError(
            f"Unknown mode '{mode}'. Valid modes: {list(MODE_TO_CATEGORIES.keys())}"
        )

    queries = []
    seen_q = set()
    for cat in categories:
        templates = QUERY_TEMPLATES.get(cat, [])
        for tmpl in templates:
            q = tmpl.format(city=city)
            if q not in seen_q:
                queries.append(q)
                seen_q.add(q)

    return queries


if __name__ == "__main__":
    # Quick test
    qs = build_queries("Pune", "school")
    print(f"School queries for Pune: {len(qs)}")
    for q in qs[:5]:
        print(f"  {q}")

    qs2 = build_queries("Mumbai", "training")
    print(f"\nTraining queries for Mumbai: {len(qs2)}")
    for q in qs2[:5]:
        print(f"  {q}")