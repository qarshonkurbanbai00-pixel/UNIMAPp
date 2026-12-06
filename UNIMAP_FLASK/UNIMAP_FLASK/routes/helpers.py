"""Маршруттарға ортақ көмекші функциялар."""
from datetime import date

from flask import request, session

from models import school


def current_student_id():
    sid = session.get("student_id", 1)
    return sid if school.student(sid) else 1


def to_int(value, default=None):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def valid_date(value, default=None):
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError):
        return default


def back(default="/"):
    """Форма жіберілген бетке қайту (тек сол сайттың ішінде)."""
    ref = request.referrer or ""
    host = request.host_url
    return ref if ref.startswith(host) else default
