"""Аналитика беті (графиктер деректерін /api/stats/analytics береді)."""
from flask import Blueprint, render_template

from models import campus, school

bp = Blueprint("analytics", __name__)


@bp.route("/analytics")
def index():
    return render_template("analytics.html", counts=school.counts(), attendance=school.attendance_rate(),
                           class_avgs=school.class_averages(), top=school.top_students(8),
                           leaders=campus.leaderboard(5))
