"""JSON API: графиктер, күнтізбе, Live ағыны, AI Assistant, карта."""
from flask import Blueprint, jsonify, request

from models import assistant as bot
from models import campus, content, school
from routes.helpers import current_student_id, to_int

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.route("/stats/dashboard")
def stats_dashboard():
    avgs = school.subject_averages()
    trend = school.attendance_trend(days=20)
    return jsonify({
        "subjects": {"labels": [a["name"] for a in avgs], "values": [a["avg"] or 0 for a in avgs],
                     "colors": [a["color"] for a in avgs]},
        "attendance": {"labels": [t["date"][5:] for t in trend], "values": [t["rate"] for t in trend]},
        "classes": [dict(r) for r in school.class_averages()],
    })


@bp.route("/stats/student/<int:student_id>")
def stats_student(student_id):
    avgs = school.subject_averages(student_id=student_id)
    class_id = school.student(student_id)["class_id"] if school.student(student_id) else None
    class_avgs = {a["id"]: a["avg"] for a in school.subject_averages(class_id=class_id)} if class_id else {}
    return jsonify({"labels": [a["name"] for a in avgs], "values": [a["avg"] or 0 for a in avgs],
                    "class_values": [class_avgs.get(a["id"]) or 0 for a in avgs],
                    "colors": [a["color"] for a in avgs]})


@bp.route("/stats/attendance")
def stats_attendance():
    class_id = to_int(request.args.get("class_id"))
    trend = school.attendance_trend(class_id=class_id, days=30)
    summary = school.attendance_rate(class_id=class_id)
    by_class = school.attendance_by_class()
    return jsonify({
        "trend": {"labels": [t["date"][5:] for t in trend], "rate": [t["rate"] for t in trend],
                  "absent": [t["absent"] for t in trend], "late": [t["late"] for t in trend]},
        "summary": summary,
        "by_class": {"labels": [r["name"] for r in by_class], "values": [r["rate"] for r in by_class]},
    })


@bp.route("/stats/analytics")
def stats_analytics():
    dist = school.grade_distribution()
    hw = school.homework_completion_by_subject()
    clubs = campus.clubs()
    by_class = school.attendance_by_class()
    class_avgs = school.class_averages()
    return jsonify({
        "distribution": {"labels": [str(k) for k in dist], "values": list(dist.values())},
        "homework": {"labels": [r["name"] for r in hw], "values": [r["rate"] or 0 for r in hw],
                     "colors": [r["color"] for r in hw]},
        "clubs": {"labels": [c["name"] for c in clubs], "values": [c["members"] for c in clubs]},
        "attendance": {"labels": [r["name"] for r in by_class], "values": [r["rate"] for r in by_class]},
        "class_avgs": {"labels": [r["name"] for r in class_avgs], "values": [r["avg"] for r in class_avgs]},
    })


@bp.route("/events")
def events():
    rows = campus.events(start=request.args.get("start"), end=request.args.get("end"))
    cats = campus.EVENT_CATEGORIES
    return jsonify([dict(r, label=cats.get(r["category"], ("", "#7c5cff"))[0],
                         color=cats.get(r["category"], ("", "#7c5cff"))[1]) for r in rows])


@bp.route("/live")
def live():
    after = to_int(request.args.get("after"), 0)
    posts = [dict(p) for p in content.live_posts(after_id=after)]
    for p in posts:
        p["category_label"], p["icon"] = content.LIVE_CATEGORIES.get(p["category"], ("Жаңалық", "bi-newspaper"))
    return jsonify({"posts": posts, "unread": content.unread_count()})


@bp.route("/assistant", methods=["POST"])
def assistant():
    data = request.get_json(silent=True) or {}
    return jsonify(bot.answer(str(data.get("message", ""))[:500], current_student_id()))


@bp.route("/rooms")
def rooms():
    return jsonify([dict(r) for r in campus.rooms()])


@bp.route("/students")
def students():
    class_id = to_int(request.args.get("class_id"))
    return jsonify([{"id": s["id"], "name": s["full_name"], "class_id": s["class_id"]}
                    for s in school.students(class_id)])
