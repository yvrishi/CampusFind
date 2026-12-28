import os
import sqlite3
import time
from pathlib import Path
from datetime import date, timedelta
from contextlib import closing

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, abort
)

from dsa.linked_list import LinkedList
from dsa.hash_table import HashTable
from dsa.queue import Queue
from dsa.stack import Stack
from dsa.searching import linear_search
from dsa.sorting import bubble_sort, insertion_sort
from dsa.matching import suggest_matches


# -------------------------------------------------
# APP CONFIGURATION
# -------------------------------------------------

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY", "campusfind-development-secret-change-this"
)

BASE_DIR = Path(__file__).resolve().parent

database_setting = os.environ.get("DATABASE_PATH", "campusfind.db")
DATABASE = Path(database_setting)

if not DATABASE.is_absolute():
    DATABASE = BASE_DIR / DATABASE

DATABASE.parent.mkdir(parents=True, exist_ok=True)

ADMIN_PIN = os.environ.get("ADMIN_PIN", "2468")


# -------------------------------------------------
# DATA STRUCTURES
# -------------------------------------------------

items_list = LinkedList()
id_index = HashTable()
name_index = HashTable()
category_index = HashTable()

claim_queue = Queue()
deleted_stack = Stack()


# -------------------------------------------------
# DATABASE FUNCTIONS
# -------------------------------------------------

def get_db():
    connection = sqlite3.connect(str(DATABASE))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def all_db_items():
    with closing(get_db()) as db:
        rows = db.execute(
            "SELECT * FROM items ORDER BY id DESC"
        ).fetchall()

    return [dict(row) for row in rows]


def rebuild_indexes():
    global items_list
    global id_index
    global name_index
    global category_index

    items_list = LinkedList()
    id_index = HashTable()
    name_index = HashTable()
    category_index = HashTable()

    for item in all_db_items():

        if item["status"] == "deleted":
            continue

        items_list.append(item)
        id_index.put(item["id"], item)

        name_key = item["name"].strip().lower()
        existing_names = name_index.get(name_key, [])
        name_index.put(name_key, existing_names + [item])

        category_key = item["category"].strip().lower()
        existing_categories = category_index.get(category_key, [])
        category_index.put(
            category_key,
            existing_categories + [item]
        )


def rebuild_claim_queue():
    global claim_queue

    claim_queue = Queue()

    with closing(get_db()) as db:
        rows = db.execute(
            """
            SELECT id
            FROM claims
            WHERE status = 'pending'
            ORDER BY id ASC
            """
        ).fetchall()

    for row in rows:
        claim_queue.enqueue(row["id"])


def seed_demo_records():
    names = [
        "Black Wallet",
        "Blue Water Bottle",
        "Student ID Card",
        "Notebook",
        "USB Drive",
        "Wireless Earbuds",
        "Calculator",
        "House Keys",
        "Umbrella",
        "Laptop Charger"
    ]

    categories = [
        "Accessories",
        "Bottle",
        "ID Card",
        "Books",
        "Electronics",
        "Electronics",
        "Electronics",
        "Keys",
        "Accessories",
        "Electronics"
    ]

    locations = [
        "Library",
        "Cafeteria",
        "Engineering Block",
        "Auditorium",
        "Sports Ground"
    ]

    today = date.today()

    with closing(get_db()) as db:
        try:
            for i in range(50):
                index = i % len(names)

                report_type = "lost" if i % 2 == 0 else "found"

                item_date = (
                    today - timedelta(days=i % 20)
                ).isoformat()

                db.execute(
                    """
                    INSERT INTO items
                    (
                        name,
                        category,
                        description,
                        location,
                        date,
                        report_type,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, 'active')
                    """,
                    (
                        names[index],
                        categories[index],
                        (
                            f"Demo record {i + 1}. "
                            "Synthetic sample data for project testing."
                        ),
                        locations[i % len(locations)],
                        item_date,
                        report_type
                    )
                )

            db.commit()

        except Exception:
            db.rollback()
            raise


def init_db():
    with closing(get_db()) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                date TEXT NOT NULL,
                report_type TEXT NOT NULL
                    CHECK(report_type IN ('lost', 'found')),
                status TEXT NOT NULL DEFAULT 'active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        db.execute(
            """
            CREATE TABLE IF NOT EXISTS claims (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id INTEGER NOT NULL,
                claimant TEXT NOT NULL,
                contact TEXT NOT NULL,
                proof TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(item_id) REFERENCES items(id)
            )
            """
        )

        db.commit()

    with closing(get_db()) as db:
        count = db.execute(
            "SELECT COUNT(*) FROM items"
        ).fetchone()[0]

    if count == 0:
        seed_demo_records()

    rebuild_indexes()
    rebuild_claim_queue()


# -------------------------------------------------
# HOME PAGE
# -------------------------------------------------

@app.route("/")
def index():
    records = [
        item for item in all_db_items()
        if item["status"] != "deleted"
    ]

    total = len(records)

    lost = sum(
        item["report_type"] == "lost"
        and item["status"] == "active"
        for item in records
    )

    found = sum(
        item["report_type"] == "found"
        and item["status"] == "active"
        for item in records
    )

    returned = sum(
        item["status"] == "returned"
        for item in records
    )

    recent = records[:6]

    return render_template(
        "index.html",
        total=total,
        lost=lost,
        found=found,
        returned=returned,
        recent=recent
    )


# -------------------------------------------------
# VIEW ALL ITEMS
# -------------------------------------------------

@app.route("/items")
def items():
    records = [
        item for item in all_db_items()
        if item["status"] != "deleted"
    ]

    sort_by = request.args.get("sort", "newest")

    if sort_by == "name":
        records, _ = insertion_sort(records, "name")

    elif sort_by == "date":
        records, _ = bubble_sort(records, "date")

    return render_template(
        "items.html",
        items=records,
        sort_by=sort_by
    )


# -------------------------------------------------
# REPORT LOST OR FOUND ITEM
# -------------------------------------------------

@app.route("/report/<report_type>", methods=["GET", "POST"])
def report(report_type):

    if report_type not in ("lost", "found"):
        abort(404)

    if request.method == "POST":

        fields = [
            "name",
            "category",
            "description",
            "location",
            "date"
        ]

        values = {
            field: request.form.get(field, "").strip()
            for field in fields
        }

        # Keep the submitted values if validation fails.
        form_item = values

        if not all(values.values()):
            flash(
                "Please complete every field.",
                "error"
            )

            return render_template(
                "report.html",
                report_type=report_type,
                item=form_item
            )

        try:
            with closing(get_db()) as db:
                db.execute(
                    """
                    INSERT INTO items
                    (
                        name,
                        category,
                        description,
                        location,
                        date,
                        report_type
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        values["name"],
                        values["category"],
                        values["description"],
                        values["location"],
                        values["date"],
                        report_type
                    )
                )

                db.commit()

            rebuild_indexes()

            flash(
                f"{report_type.title()} item reported successfully.",
                "success"
            )

            return redirect(url_for("items"))

        except sqlite3.Error:
            app.logger.exception("Database error while reporting an item")

            flash(
                "Could not save the report. Please try again.",
                "error"
            )

            return render_template(
                "report.html",
                report_type=report_type,
                item=form_item
            )

    return render_template(
        "report.html",
        report_type=report_type,
        item=None
    )


# -------------------------------------------------
# EDIT ITEM
# -------------------------------------------------

@app.route("/item/<int:item_id>/edit", methods=["GET", "POST"])
def edit_item(item_id):

    item = id_index.get(item_id)

    if not item:
        abort(404)

    if request.method == "POST":

        fields = [
            "name",
            "category",
            "description",
            "location",
            "date"
        ]

        values = {
            field: request.form.get(field, "").strip()
            for field in fields
        }

        if not all(values.values()):
            flash(
                "Please complete every field.",
                "error"
            )

            updated_item = dict(item)
            updated_item.update(values)

            return render_template(
                "report.html",
                report_type=item["report_type"],
                item=updated_item
            )

        with closing(get_db()) as db:
            db.execute(
                """
                UPDATE items
                SET name = ?,
                    category = ?,
                    description = ?,
                    location = ?,
                    date = ?
                WHERE id = ?
                """,
                (
                    values["name"],
                    values["category"],
                    values["description"],
                    values["location"],
                    values["date"],
                    item_id
                )
            )

            db.commit()

        rebuild_indexes()

        flash("Item updated successfully.", "success")

        return redirect(url_for("items"))

    return render_template(
        "report.html",
        report_type=item["report_type"],
        item=item
    )


# -------------------------------------------------
# DELETE ITEM
# -------------------------------------------------

@app.route("/item/<int:item_id>/delete", methods=["POST"])
def delete_item(item_id):

    item = id_index.get(item_id)

    if not item:
        abort(404)

    deleted_stack.push(item)

    with closing(get_db()) as db:
        db.execute(
            "UPDATE items SET status = 'deleted' WHERE id = ?",
            (item_id,)
        )

        db.commit()

    rebuild_indexes()

    flash(
        f"Item #{item_id} deleted. Use Undo to restore it.",
        "success"
    )

    return redirect(url_for("items"))


# -------------------------------------------------
# UNDO DELETE
# -------------------------------------------------

@app.route("/undo", methods=["POST"])
def undo():

    item = deleted_stack.pop()

    if item is None:
        flash(
            "Nothing to undo. The deletion stack is empty.",
            "error"
        )

    else:
        with closing(get_db()) as db:
            db.execute(
                """
                UPDATE items
                SET status = 'active'
                WHERE id = ?
                """,
                (item["id"],)
            )

            db.commit()

        rebuild_indexes()

        flash(
            f"Restored: {item['name']}.",
            "success"
        )

    return redirect(request.referrer or url_for("items"))


# -------------------------------------------------
# SEARCH ITEMS
# -------------------------------------------------

@app.route("/search", methods=["GET", "POST"])
def search():

    query = request.values.get("q", "").strip()
    field = request.values.get("field", "name")

    results = []
    comparisons = 0
    exact = None

    if query:

        records = [
            item for item in all_db_items()
            if item["status"] != "deleted"
        ]

        results, comparisons = linear_search(
            records,
            query,
            field
        )

        if field == "name":
            exact = name_index.get(query.lower())

        elif field == "id" and query.isdigit():
            exact = id_index.get(int(query))

    return render_template(
        "search.html",
        query=query,
        field=field,
        results=results,
        comparisons=comparisons,
        exact=exact
    )


# -------------------------------------------------
# POTENTIAL MATCHES
# -------------------------------------------------

@app.route("/matches/<int:item_id>")
def matches(item_id):

    lost_item = id_index.get(item_id)

    if not lost_item:
        abort(404)

    category_key = lost_item["category"].strip().lower()

    candidates = category_index.get(category_key, [])

    suggestions = suggest_matches(
        lost_item,
        candidates
    )

    return render_template(
        "matches.html",
        item=lost_item,
        suggestions=suggestions
    )


# -------------------------------------------------
# SUBMIT CLAIM
# -------------------------------------------------

@app.route("/claim/<int:item_id>", methods=["GET", "POST"])
def claim(item_id):

    item = id_index.get(item_id)

    if (
        not item
        or item["report_type"] != "found"
        or item["status"] != "active"
    ):
        abort(404)

    if request.method == "POST":

        claimant = request.form.get("claimant", "").strip()
        contact = request.form.get("contact", "").strip()
        proof = request.form.get("proof", "").strip()

        if not all([claimant, contact, proof]):

            flash(
                "Please complete all claim fields.",
                "error"
            )

        else:
            with closing(get_db()) as db:
                cursor = db.execute(
                    """
                    INSERT INTO claims
                    (item_id, claimant, contact, proof)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        item_id,
                        claimant,
                        contact,
                        proof
                    )
                )

                claim_id = cursor.lastrowid
                db.commit()

            claim_queue.enqueue(claim_id)

            flash(
                "Claim submitted for reviewer verification.",
                "success"
            )

            return redirect(url_for("items"))

    return render_template(
        "claim.html",
        item=item
    )


# -------------------------------------------------
# ADMIN LOGIN
# -------------------------------------------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        entered_pin = request.form.get("pin", "")

        if entered_pin == ADMIN_PIN:

            session["reviewer"] = True

            flash(
                "Reviewer access granted.",
                "success"
            )

            return redirect(url_for("admin"))

        flash(
            "Incorrect reviewer PIN.",
            "error"
        )

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():

    session.pop("reviewer", None)

    return redirect(url_for("index"))


# -------------------------------------------------
# ADMIN DASHBOARD
# -------------------------------------------------

@app.route("/admin")
def admin():

    if not session.get("reviewer"):
        return redirect(url_for("admin_login"))

    with closing(get_db()) as db:
        claims = db.execute(
            """
            SELECT
                claims.*,
                items.name AS item_name
            FROM claims
            JOIN items ON items.id = claims.item_id
            ORDER BY claims.id ASC
            """
        ).fetchall()

    claims = [dict(row) for row in claims]

    return render_template(
        "admin.html",
        claims=claims,
        queue_size=len(claim_queue)
    )


# -------------------------------------------------
# REVIEW CLAIMS USING FIFO QUEUE
# -------------------------------------------------

@app.route(
    "/admin/claim/<int:claim_id>/<decision>",
    methods=["POST"]
)
def review_claim(claim_id, decision):

    if not session.get("reviewer"):
        abort(403)

    if decision not in ("approved", "rejected"):
        abort(400)

    with closing(get_db()) as db:

        oldest = db.execute(
            """
            SELECT id, item_id
            FROM claims
            WHERE status = 'pending'
            ORDER BY id ASC
            LIMIT 1
            """
        ).fetchone()

        if not oldest:

            flash(
                "There are no pending claims.",
                "error"
            )

            return redirect(url_for("admin"))

        if oldest["id"] != claim_id:

            flash(
                f"FIFO rule: process claim #{oldest['id']} first.",
                "error"
            )

            return redirect(url_for("admin"))

        db.execute(
            """
            UPDATE claims
            SET status = ?
            WHERE id = ?
            """,
            (decision, claim_id)
        )

        if decision == "approved":
            db.execute(
                """
                UPDATE items
                SET status = 'returned'
                WHERE id = ?
                """,
                (oldest["item_id"],)
            )

        db.commit()

    claim_queue.dequeue()
    rebuild_indexes()

    flash(
        f"Claim #{claim_id} {decision}.",
        "success"
    )

    return redirect(url_for("admin"))


# -------------------------------------------------
# PERFORMANCE COMPARISON
# -------------------------------------------------

@app.route("/performance")
def performance():

    output = []

    for size in (50, 100, 500):

        sample = [
            {
                "name": f"Campus Item {((i * 37) % size):04d}",
                "date": (
                    f"2026-{(i % 12) + 1:02d}-{(i % 27) + 1:02d}"
                )
            }
            for i in range(size)
        ]

        start = time.perf_counter()

        _, linear_comparisons = linear_search(
            sample,
            "not-present-item",
            "name"
        )

        linear_ms = (
            time.perf_counter() - start
        ) * 1000

        start = time.perf_counter()

        _, bubble_comparisons = bubble_sort(
            sample,
            "name"
        )

        bubble_ms = (
            time.perf_counter() - start
        ) * 1000

        start = time.perf_counter()

        _, insertion_comparisons = insertion_sort(
            sample,
            "name"
        )

        insertion_ms = (
            time.perf_counter() - start
        ) * 1000

        output.append(
            {
                "size": size,
                "linear_ms": round(linear_ms, 4),
                "linear_comparisons": linear_comparisons,
                "bubble_ms": round(bubble_ms, 4),
                "bubble_comparisons": bubble_comparisons,
                "insertion_ms": round(insertion_ms, 4),
                "insertion_comparisons": insertion_comparisons
            }
        )

    return render_template(
        "performance.html",
        rows=output
    )


# -------------------------------------------------
# ERROR HANDLERS
# -------------------------------------------------

@app.errorhandler(404)
def not_found(error):

    return render_template(
        "error.html",
        code=404,
        message="The requested item or page was not found."
    ), 404


@app.errorhandler(403)
def forbidden(error):

    return render_template(
        "error.html",
        code=403,
        message="Reviewer access is required."
    ), 403


# -------------------------------------------------
# START DATABASE AND RUN APP
# -------------------------------------------------

init_db()


if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )