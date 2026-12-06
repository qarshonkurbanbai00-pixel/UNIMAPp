"""Мектеп өмірі: кітапхана, үйірмелер, жетістіктер, күнтізбе, карта."""
from datetime import date

from database.db import execute, query

EVENT_CATEGORIES = {
    "school": ("Мектеп", "#7c5cff"),
    "exam": ("Бақылау", "#f472b6"),
    "meeting": ("Жиналыс", "#22d3ee"),
    "sport": ("Спорт", "#34d399"),
    "club": ("Үйірме", "#fbbf24"),
    "holiday": ("Мереке", "#fb923c"),
}
LEVEL_ORDER = ["Мектеп", "Қалалық", "Облыстық", "Республикалық", "Халықаралық"]


# ---------- Кітапхана ----------
def books(search="", category=""):
    sql = """SELECT b.*, b.copies - (SELECT COUNT(*) FROM borrows r WHERE r.book_id = b.id AND r.returned_at IS NULL)
                    AS available FROM books b WHERE 1=1"""
    args = []
    if search:
        sql += " AND (b.title LIKE ? OR b.author LIKE ?)"
        args += [f"%{search}%", f"%{search}%"]
    if category:
        sql += " AND b.category = ?"
        args.append(category)
    return query(sql + " ORDER BY b.title", args)


def book_categories():
    return [r["category"] for r in query("SELECT DISTINCT category FROM books ORDER BY category")]


def book(book_id):
    return query("""SELECT b.*, b.copies - (SELECT COUNT(*) FROM borrows r WHERE r.book_id = b.id AND r.returned_at IS NULL)
                    AS available FROM books b WHERE b.id = ?""", (book_id,), one=True)


def borrow_book(book_id, student_id):
    b = book(book_id)
    if not b or b["available"] <= 0:
        return False
    execute("INSERT INTO borrows(book_id, student_id, borrowed_at) VALUES (?, ?, ?)",
            (book_id, student_id, date.today().isoformat()))
    return True


def return_book(borrow_id):
    execute("UPDATE borrows SET returned_at = ? WHERE id = ? AND returned_at IS NULL",
            (date.today().isoformat(), borrow_id))


def active_borrows(student_id=None):
    sql = """SELECT r.*, b.title, b.author, b.cover_color, st.full_name FROM borrows r
             JOIN books b ON b.id = r.book_id JOIN students st ON st.id = r.student_id
             WHERE r.returned_at IS NULL"""
    args = []
    if student_id:
        sql += " AND r.student_id = ?"
        args.append(student_id)
    return query(sql + " ORDER BY r.borrowed_at DESC", args)


# ---------- Үйірмелер ----------
def clubs(student_id=None):
    sql = """SELECT cl.*, (SELECT COUNT(*) FROM club_members m WHERE m.club_id = cl.id) AS members"""
    args = []
    if student_id:
        sql += ", EXISTS(SELECT 1 FROM club_members m WHERE m.club_id = cl.id AND m.student_id = ?) AS joined"
        args.append(student_id)
    else:
        sql += ", 0 AS joined"
    return query(sql + " FROM clubs cl ORDER BY cl.name", args)


def toggle_club(club_id, student_id):
    if query("SELECT 1 FROM club_members WHERE club_id = ? AND student_id = ?", (club_id, student_id), one=True):
        execute("DELETE FROM club_members WHERE club_id = ? AND student_id = ?", (club_id, student_id))
        return "left"
    club = query("""SELECT capacity, (SELECT COUNT(*) FROM club_members WHERE club_id = ?) AS members
                    FROM clubs WHERE id = ?""", (club_id, club_id), one=True)
    if not club:
        return "missing"
    if club["members"] >= club["capacity"]:
        return "full"
    execute("INSERT INTO club_members(club_id, student_id, joined_at) VALUES (?, ?, ?)",
            (club_id, student_id, date.today().isoformat()))
    return "joined"


def club_members(club_id):
    return query("""SELECT st.full_name, c.name AS class_name FROM club_members m
                    JOIN students st ON st.id = m.student_id JOIN classes c ON c.id = st.class_id
                    WHERE m.club_id = ? ORDER BY st.full_name""", (club_id,))


# ---------- Жетістіктер ----------
def achievements(category="", student_id=None):
    sql = """SELECT a.*, st.full_name, st.avatar_color, c.name AS class_name FROM achievements a
             JOIN students st ON st.id = a.student_id JOIN classes c ON c.id = st.class_id WHERE 1=1"""
    args = []
    if category:
        sql += " AND a.category = ?"
        args.append(category)
    if student_id:
        sql += " AND a.student_id = ?"
        args.append(student_id)
    return query(sql + " ORDER BY a.date DESC", args)


def achievement_categories():
    return [r["category"] for r in query("SELECT DISTINCT category FROM achievements ORDER BY category")]


def leaderboard(limit=10):
    return query("""SELECT st.id, st.full_name, st.avatar_color, c.name AS class_name,
                           SUM(a.points) AS points, COUNT(a.id) AS awards
                    FROM achievements a JOIN students st ON st.id = a.student_id
                    JOIN classes c ON c.id = st.class_id GROUP BY st.id ORDER BY points DESC LIMIT ?""", (limit,))


def add_achievement(student_id, title, category, level, points):
    return execute("""INSERT INTO achievements(student_id, title, category, level, date, points)
                      VALUES (?, ?, ?, ?, ?, ?)""",
                   (student_id, title, category, level, date.today().isoformat(), points))


# ---------- Күнтізбе ----------
def events(start=None, end=None, limit=None):
    sql = "SELECT * FROM events WHERE 1=1"
    args = []
    if start:
        sql += " AND date >= ?"
        args.append(start)
    if end:
        sql += " AND date <= ?"
        args.append(end)
    sql += " ORDER BY date, time"
    if limit:
        sql += " LIMIT ?"
        args.append(limit)
    return query(sql, args)


def upcoming_events(limit=5):
    return events(start=date.today().isoformat(), limit=limit)


def add_event(title, day, time, category, description):
    if category not in EVENT_CATEGORIES:
        category = "school"
    return execute("INSERT INTO events(title, date, time, category, description) VALUES (?, ?, ?, ?, ?)",
                   (title, day, time or None, category, description))


def delete_event(event_id):
    execute("DELETE FROM events WHERE id = ?", (event_id,))


# ---------- Smart Navigator ----------
def rooms():
    return query("SELECT * FROM rooms ORDER BY floor, y, x")


def find_room(text):
    text = (text or "").strip()
    if not text:
        return None
    return query("""SELECT * FROM rooms WHERE code = ? OR LOWER(name) LIKE LOWER(?)
                    ORDER BY (code = ?) DESC LIMIT 1""", (text, f"%{text}%", text), one=True)
