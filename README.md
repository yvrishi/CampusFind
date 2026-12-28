# CampusFind – Campus Lost & Found Management System

A beginner-friendly Data Structures and Algorithms mini-project built with Python, Flask, SQLite, HTML, CSS and JavaScript.

## Features

- Report, view, edit and delete lost/found records.
- Custom singly linked list for active records.
- Custom separate-chaining hash table for ID, normalized-name and category indexes.
- Linear search by name/category.
- Bubble sort and insertion sort.
- Rule-based potential match suggestions with explanations.
- FIFO claim review queue and reviewer approval/rejection.
- LIFO undo stack for recently deleted records.
- Performance measurements for input sizes 50, 100 and 500.
- 50 synthetic demo records are inserted automatically on first run.

## Requirements

- Python 3.10+
- pip

## Run locally

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

macOS/Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Reviewer login

For local demonstration, the default reviewer PIN is `2468`.

Set a different PIN before deployment:

- `ADMIN_PIN`: reviewer PIN
- `SECRET_KEY`: long random Flask session secret
- `DATABASE_PATH`: optional persistent database file path
- `PORT`: hosting platform port

Do not use the demo PIN or default secret in a public deployment. Configure environment variables in the hosting dashboard. Use synthetic data only in public demos.

## DSA implementations

| File | Implementation | Use |
|---|---|---|
| `dsa/linked_list.py` | Singly linked list | Active item records |
| `dsa/hash_table.py` | Separate chaining | ID, name and category indexes |
| `dsa/queue.py` | Linked-node FIFO queue | Claim processing |
| `dsa/stack.py` | Linked-node LIFO stack | Undo deletion |
| `dsa/searching.py` | Linear search | Name/category search |
| `dsa/sorting.py` | Bubble and insertion sort | Item sorting |
| `dsa/matching.py` | Rule-based matching | Potential found-item suggestions |

The assessed algorithms are implemented manually. SQLite is used for persistence, not as a replacement for the DSA logic.

## Complexity summary

| Algorithm / structure | Time complexity | Auxiliary space |
|---|---:|---:|
| Linked-list traversal/find/delete | O(n) | O(1) |
| Linked-list append in this implementation | O(n) | O(1) |
| Hash table lookup/insert average | O(1) | O(n) total table storage |
| Hash table lookup/insert worst case | O(n) | O(n) |
| Queue enqueue/dequeue | O(1) | O(n) total queue storage |
| Stack push/pop | O(1) | O(n) total stack storage |
| Linear search | O(n) | O(k) for returned matches |
| Bubble sort | O(n²) worst case | O(n) copied output |
| Insertion sort | O(n²) worst case | O(n) copied output |
| Matching against c candidates | O(c × r) in the simple rules | O(m) suggestions |

Here `n` is the number of records, `k` the number of search results, `c` the number of category candidates, `r` the constant number of matching rules and `m` the number of returned suggestions.

## Testing checklist

- [ ] First run creates 50 synthetic records.
- [ ] Duplicate item names can be stored and searched.
- [ ] Search for a missing keyword returns no results.
- [ ] Search by category works.
- [ ] Hash table handles collisions and missing keys.
- [ ] Empty stack pop returns `None`.
- [ ] Empty queue dequeue returns `None`.
- [ ] Multiple claims are processed oldest first.
- [ ] A claim approval marks the item as returned.
- [ ] Delete then Undo restores the most recently deleted item in the current session.
- [ ] Bubble sort and insertion sort produce alphabetical output.
- [ ] Performance page shows 50, 100 and 500 input sizes.

## Important implementation notes / limitations

1. The in-memory undo stack is session-local and is cleared when the server restarts. A persistent undo history would require an additional database table.
2. The claim queue is reconstructed from pending database claims in FIFO order for the admin listing/decision flow; the in-memory queue counter is a demonstration of the queue data structure.
3. The reviewer login is a simple PIN demonstration, not production-grade authentication. A real deployment should use secure reviewer accounts, password hashing, CSRF protection, rate limiting and role-based access.
4. Public demos should use synthetic information only.
5. Matching is rule-based and does not prove ownership. Reviewer verification is mandatory.
6. Performance timings vary by machine and should be repeated for reliable averages.

## GitHub and deployment

1. Create a GitHub repository named `CampusFind`.
2. Commit the source code and README.
3. For Render or an equivalent Python host, use build command `pip install -r requirements.txt`.
4. Use start command `gunicorn app:app` only after adding `gunicorn` to requirements, or use the platform's supported Flask start command.
5. Configure `SECRET_KEY` and `ADMIN_PIN` as environment variables.
6. Configure persistent disk/database storage if the hosting platform's filesystem is ephemeral.
7. Add the deployed public URL to this README.
