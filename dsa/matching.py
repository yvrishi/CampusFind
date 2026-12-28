def suggest_matches(lost_item, found_items):
    """
    Rule-based suggestions, not proof of ownership.
    +3 same category, +3 similar name, +2 same location, +1 date within 7 days.
    """
    suggestions = []
    lost_name = lost_item.get("name", "").lower().strip()
    lost_category = lost_item.get("category", "").lower().strip()
    lost_location = lost_item.get("location", "").lower().strip()
    lost_date = lost_item.get("date", "")

    for found in found_items:
        if found.get("report_type") != "found" or found.get("status") == "returned":
            continue

        reasons = []
        score = 0
        if found.get("category", "").lower().strip() == lost_category:
            score += 3
            reasons.append("Same category")
        found_name = found.get("name", "").lower().strip()
        if lost_name and (lost_name in found_name or found_name in lost_name):
            score += 3
            reasons.append("Similar item name")
        if lost_location and lost_location == found.get("location", "").lower().strip():
            score += 2
            reasons.append("Same location")
        if lost_date and found.get("date"):
            try:
                from datetime import date
                a = date.fromisoformat(lost_date)
                b = date.fromisoformat(found["date"])
                if abs((a - b).days) <= 7:
                    score += 1
                    reasons.append("Dates within 7 days")
            except ValueError:
                pass

        if score >= 3:
            suggestions.append({"item": found, "score": score, "reasons": reasons})

    suggestions.sort(key=lambda x: x["score"], reverse=True)
    return suggestions
