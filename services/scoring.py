PREMIUM_NICHES = {
    "barbershop",
    "beauty salon",
    "massage studio",
    "restaurant",
    "car rental",
}


def normalize_text(value: str) -> str:
    return value.strip().lower() if isinstance(value, str) else ""


def is_strong_instagram(handle: str) -> bool:
    normalized = normalize_text(handle)
    return bool(normalized and normalized not in {"none", "n/a", ""})


def is_weak_website(website: str) -> bool:
    normalized = normalize_text(website)
    return bool(normalized and "example" in normalized or "localhost" in normalized or normalized in {"none", "n/a", ""})


def get_category(score: int) -> str:
    if score <= 30:
        return "LOW"
    if score <= 60:
        return "MEDIUM"
    if score <= 85:
        return "HIGH"
    return "HOT"


def score_lead(lead_data: dict) -> dict:
    """Score a lead and return details including category and explanation."""
    score = 0
    explanations = []

    website = normalize_text(lead_data.get("website", ""))
    uses_booksy = normalize_text(lead_data.get("uses_booksy", ""))
    instagram = normalize_text(lead_data.get("instagram", ""))
    niche = normalize_text(lead_data.get("niche", ""))

    if not website or website in {"none", "n/a", ""}:
        score += 40
        explanations.append("No website")
    elif is_weak_website(website):
        score += 30
        explanations.append("Weak website")

    if uses_booksy == "yes":
        score += 15
        explanations.append("Uses Booksy")

    if is_strong_instagram(instagram):
        score += 15
        explanations.append("Strong Instagram")

    if niche in PREMIUM_NICHES:
        score += 20
        explanations.append("Premium niche")

    score = min(score, 100)
    category = get_category(score)
    explanation = " + ".join(explanations) if explanations else "No positive scoring signals"

    return {
        "score": score,
        "category": category,
        "explanation": explanation,
    }
