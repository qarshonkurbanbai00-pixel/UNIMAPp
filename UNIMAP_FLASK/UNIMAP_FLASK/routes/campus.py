"""Smart Navigator, кітапхана, үйірмелер, жетістіктер, күнтізбе, UNIMAP Live."""
from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models import campus, content, school
from routes.helpers import back, current_student_id, to_int, valid_date

bp = Blueprint("campus", __name__)


@bp.route("/navigator")
def navigator():
    teachers = {t["room"]: f"{t['full_name']} ({t['subject']})" for t in school.teachers()}
    clubs_by_room = {}
    for c in campus.clubs():
        clubs_by_room.setdefault(c["room"], []).append(f"{c['name']} — {c['schedule']}")
    rooms = [dict(r, teacher=teachers.get(r["code"]), clubs=clubs_by_room.get(r["code"], [])) for r in campus.rooms()]
    return render_template("navigator.html", rooms=rooms,
                           target=request.args.get("to", ""), start=request.args.get("from", "ENTRY"))


@bp.route("/library")
def library():
    q = (request.args.get("q") or "").strip()
    cat = request.args.get("category") or ""
    return render_template("library.html", books=campus.books(q, cat), categories=campus.book_categories(),
                           q=q, category=cat, borrows=campus.active_borrows(), my_id=current_student_id())


@bp.route("/library/<int:book_id>/borrow", methods=["POST"])
def library_borrow(book_id):
    if campus.borrow_book(book_id, current_student_id()):
        flash("Кітап сізге жазылды. Кітапханадан 3 күн ішінде алыңыз (DEMO).", "success")
    else:
        flash("Бұл кітаптың бос данасы қалмады.", "warning")
    return redirect(back(url_for("campus.library")))


@bp.route("/library/return/<int:borrow_id>", methods=["POST"])
def library_return(borrow_id):
    campus.return_book(borrow_id)
    flash("Кітап қайтарылды деп белгіленді.", "success")
    return redirect(back(url_for("campus.library")))


@bp.route("/clubs")
def clubs():
    items = campus.clubs(student_id=current_student_id())
    members = {c["id"]: campus.club_members(c["id"]) for c in items}
    return render_template("clubs.html", clubs=items, members=members)


@bp.route("/clubs/<int:club_id>/toggle", methods=["POST"])
def clubs_toggle(club_id):
    result = campus.toggle_club(club_id, current_student_id())
    msg = {"joined": ("Үйірмеге жазылдыңыз!", "success"), "left": ("Үйірмеден шықтыңыз.", "info"),
           "full": ("Үйірмеде бос орын жоқ.", "warning"), "missing": ("Үйірме табылмады.", "danger")}[result]
    flash(*msg)
    return redirect(back(url_for("campus.clubs")))


@bp.route("/achievements", methods=["GET", "POST"])
def achievements():
    if request.method == "POST":
        sid = to_int(request.form.get("student_id"))
        title = (request.form.get("title") or "").strip()
        level = request.form.get("level")
        category = (request.form.get("category") or "Басқа").strip()
        if sid and title and level in campus.LEVEL_ORDER and school.student(sid):
            points = {"Мектеп": 10, "Қалалық": 20, "Облыстық": 30, "Республикалық": 50, "Халықаралық": 80}[level]
            campus.add_achievement(sid, title, category, level, points)
            flash("Жетістік қосылды.", "success")
        else:
            flash("Оқушыны, атауын және деңгейін толтырыңыз.", "danger")
        return redirect(url_for("campus.achievements"))
    cat = request.args.get("category") or ""
    return render_template("achievements.html", items=campus.achievements(category=cat), category=cat,
                           categories=campus.achievement_categories(), leaders=campus.leaderboard(10),
                           levels=campus.LEVEL_ORDER, students=school.students())


@bp.route("/calendar", methods=["GET", "POST"])
def calendar():
    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        day = valid_date(request.form.get("date"))
        if title and day:
            campus.add_event(title, day, request.form.get("time"), request.form.get("category"),
                             (request.form.get("description") or "").strip())
            flash("Іс-шара күнтізбеге қосылды.", "success")
        else:
            flash("Атауын және күнін толтырыңыз.", "danger")
        return redirect(url_for("campus.calendar", month=(day or "")[:7]))
    return render_template("calendar.html", categories=campus.EVENT_CATEGORIES,
                           month=request.args.get("month") or date.today().isoformat()[:7],
                           today=date.today().isoformat())


@bp.route("/calendar/<int:event_id>/delete", methods=["POST"])
def calendar_delete(event_id):
    campus.delete_event(event_id)
    flash("Іс-шара өшірілді.", "info")
    return redirect(back(url_for("campus.calendar")))


@bp.route("/live")
def live():
    return render_template("live.html", posts=content.live_posts(), categories=content.LIVE_CATEGORIES,
                           events=campus.upcoming_events(4), counts=school.counts(),
                           attendance=school.attendance_rate(days=1))
