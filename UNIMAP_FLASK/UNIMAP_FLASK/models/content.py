"""Контент: сайт баптаулары, хабарламалар, UNIMAP Live жазбалары."""
from datetime import datetime

from database.db import execute, query

AUDIENCES = {"all": "Барлығы", "students": "Оқушылар", "parents": "Ата-аналар", "teachers": "Мұғалімдер"}
LIVE_CATEGORIES = {
    "news": ("Жаңалық", "bi-newspaper"),
    "event": ("Іс-шара", "bi-calendar-event"),
    "sport": ("Спорт", "bi-dribbble"),
    "achievement": ("Жетістік", "bi-trophy"),
    "club": ("Үйірме", "bi-people"),
}
EDITABLE_SETTINGS = {
    "school_name": "Мектеп атауы",
    "hero_title": "Басты тақырып",
    "hero_subtitle": "Қосымша сипаттама",
    "announcement": "Хабарландыру жолағы",
    "contact_phone": "Телефон",
    "contact_email": "Email",
}


def now_iso():
    return datetime.now().isoformat(timespec="minutes")


# ---------- Баптаулар ----------
def settings():
    return {r["key"]: r["value"] for r in query("SELECT key, value FROM settings")}


def save_settings(values):
    for key, value in values.items():
        if key in EDITABLE_SETTINGS:
            execute("INSERT INTO settings(key, value) VALUES (?, ?) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (key, value.strip()))


# ---------- Хабарламалар ----------
def notifications(audience=""):
    if audience and audience != "all":
        return query("SELECT * FROM notifications WHERE audience IN ('all', ?) ORDER BY created_at DESC", (audience,))
    return query("SELECT * FROM notifications ORDER BY created_at DESC")


def unread_count():
    return query("SELECT COUNT(*) AS n FROM notifications WHERE is_read = 0", one=True)["n"]


def add_notification(audience, title, body, sender):
    if audience not in AUDIENCES:
        audience = "all"
    return execute("INSERT INTO notifications(audience, title, body, sender, created_at) VALUES (?, ?, ?, ?, ?)",
                   (audience, title, body, sender or "UNIMAP", now_iso()))


def mark_read(notification_id=None):
    if notification_id:
        execute("UPDATE notifications SET is_read = 1 WHERE id = ?", (notification_id,))
    else:
        execute("UPDATE notifications SET is_read = 1")


def delete_notification(notification_id):
    execute("DELETE FROM notifications WHERE id = ?", (notification_id,))


# ---------- UNIMAP Live ----------
def live_posts(after_id=0, limit=30):
    return query("""SELECT * FROM live_posts WHERE id > ? ORDER BY pinned DESC, created_at DESC LIMIT ?""",
                 (after_id, limit))


def live_post(post_id):
    return query("SELECT * FROM live_posts WHERE id = ?", (post_id,), one=True)


def add_live_post(title, body, category, pinned=False):
    if category not in LIVE_CATEGORIES:
        category = "news"
    return execute("INSERT INTO live_posts(title, body, category, created_at, pinned) VALUES (?, ?, ?, ?, ?)",
                   (title, body, category, now_iso(), 1 if pinned else 0))


def update_live_post(post_id, title, body, category, pinned):
    execute("UPDATE live_posts SET title = ?, body = ?, category = ?, pinned = ? WHERE id = ?",
            (title, body, category if category in LIVE_CATEGORIES else "news", 1 if pinned else 0, post_id))


def delete_live_post(post_id):
    execute("DELETE FROM live_posts WHERE id = ?", (post_id,))
