def linear_search(records, query, field="name"):
    """Case-insensitive linear search. Returns matches and comparison count."""
    query = str(query).strip().lower()
    matches = []
    comparisons = 0
    for record in records:
        comparisons += 1
        if query in str(record.get(field, "")).lower():
            matches.append(record)
    return matches, comparisons
