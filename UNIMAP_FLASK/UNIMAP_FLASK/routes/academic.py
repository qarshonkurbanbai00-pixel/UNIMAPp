"""Сабақ кестесі, бағалар, қатысу, үй тапсырмалары."""
from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models import school
from routes.helpers import back, current_student_id, to_int, valid_date

bp = Blueprint("academic", __name__)


@bp.route("/schedule")
def schedule():
    classes = school.classes()
    me = school.student(current_student_id())
    class_id = to_int(request.args.get("class_id")) or me["class_id"]
    return render_template("schedule.html", classes=classes, class_id=class_id,
                           grid=school.schedule_for_class(class_id), weekdays=school.WEEKDAYS,
                           times=school.LESSON_TIMES, today_wd=date.today().isoweekday())


@bp.route("/grades", methods=["GET", "POST"])
def grades():
    if request.method == "POST":
        sid = to_int(request.form.get("student_id"))
        subj = to_int(request.form.get("subject_id"))
        value = to_int(request.form.get("value"))
        kind = request.form.get("kind") if request.form.get("kind") in ("ФО", "БЖБ", "ТЖБ") else "ФО"
        if sid and subj and value and 1 <= value <= 10 and school.student(sid):
            school.add_grade(sid, subj, value, kind, (request.form.get("comment") or "").strip())
            flash(f"Баға сақталды: {school.student(sid)['full_name']} — {value}", "success")
        else:
            flash("Бағаны сақтау мүмкін болмады: оқушыны, пәнді және 1–10 аралығындағы бағаны таңдаңыз.", "danger")
        return redirect(back(url_for("academic.grades")))
    class_id = to_int(request.args.get("class_id"))
    subject_id = to_int(request.args.get("subject_id"))
    return render_template("grades.html", classes=school.classes(), subjects=school.subjects(),
                           class_id=class_id, subject_id=subject_id,
                           rows=school.grades(class_id=class_id, subject_id=subject_id, limit=150),
                           avgs=school.subject_averages(class_id=class_id),
                           students=school.students())


@bp.route("/attendance", methods=["GET", "POST"])
def attendance():
    if request.method == "POST":
        day = valid_date(request.form.get("day"), date.today().isoformat())
        statuses = {}
        for key, val in request.form.items():
            if key.startswith("status_"):
                sid = to_int(key[7:])
                if sid:
                    statuses[sid] = val
        school.save_attendance(day, statuses)
        flash(f"{day} күнгі қатысу сақталды ({len(statuses)} оқушы).", "success")
        return redirect(back(url_for("academic.attendance")))
    class_id = to_int(request.args.get("class_id"))
    return render_template("attendance.html", classes=school.classes(), class_id=class_id,
                           summary=school.attendance_rate(class_id=class_id),
                           by_class=school.attendance_by_class(),
                           ranking=school.absentee_ranking(8))


@bp.route("/homework", methods=["GET", "POST"])
def homework():
    if request.method == "POST":
        class_id = to_int(request.form.get("class_id"))
        subject_id = to_int(request.form.get("subject_id"))
        title = (request.form.get("title") or "").strip()
        due = valid_date(request.form.get("due_date"))
        if class_id and subject_id and title and due:
            school.add_homework(class_id, subject_id, title, (request.form.get("description") or "").strip(), due)
            flash("Үй тапсырмасы қосылды.", "success")
        else:
            flash("Сыныпты, пәнді, тақырыпты және мерзімді толтырыңыз.", "danger")
        return redirect(back(url_for("academic.homework")))
    sid = current_student_id()
    me = school.student(sid)
    class_id = to_int(request.args.get("class_id")) or me["class_id"]
    items = school.homework_list(class_id=class_id, student_id=sid)
    return render_template("homework.html", classes=school.classes(), subjects=school.subjects(),
                           class_id=class_id, items=items, today=date.today().isoformat(),
                           is_my_class=(class_id == me["class_id"]))


@bp.route("/homework/<int:hw_id>/toggle", methods=["POST"])
def homework_toggle(hw_id):
    done = school.toggle_homework(hw_id, current_student_id())
    flash("Тапсырма орындалды деп белгіленді." if done else "Белгі алынып тасталды.", "success")
    return redirect(back(url_for("academic.homework")))


@bp.route("/homework/<int:hw_id>/delete", methods=["POST"])
def homework_delete(hw_id):
    school.delete_homework(hw_id)
    flash("Тапсырма өшірілді.", "info")
    return redirect(back(url_for("academic.homework")))
