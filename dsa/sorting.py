def bubble_sort(records, field="name"):
    """Bubble sort; returns a new list and number of comparisons."""
    result = records[:]
    comparisons = 0
    n = len(result)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            comparisons += 1
            if str(result[j].get(field, "")).lower() > str(result[j + 1].get(field, "")).lower():
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break
    return result, comparisons


def insertion_sort(records, field="name"):
    """Insertion sort; returns a new list and number of comparisons."""
    result = records[:]
    comparisons = 0
    for i in range(1, len(result)):
        key_record = result[i]
        key_value = str(key_record.get(field, "")).lower()
        j = i - 1
        while j >= 0:
            comparisons += 1
            if str(result[j].get(field, "")).lower() > key_value:
                result[j + 1] = result[j]
                j -= 1
            else:
                break
        result[j + 1] = key_record
    return result, comparisons
