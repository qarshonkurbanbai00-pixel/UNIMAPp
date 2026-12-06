"""Dashboard және рөлдік кабинеттер."""
from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from models import campus, content, school
from routes.helpers import back, current_student_id, to_int

bp = Blueprint("main", __name__)


@bp.route("/")
def dashboard():
    return render_template(
        "dashboard.html",
        counts=school.counts(),
        attendance=school.attendance_rate(),
        events=campus.upcoming_events(5),
        posts=content.live_posts(limit=4),
        top=school.top_students(5),
        notes=content.notifications()[:4],
        today=date.today(),
    )


@bp.route("/set-student", methods=["POST"])
def set_student():
    sid = to_int(request.form.get("student_id"))
    if sid and school.student(sid):
        session["student_id"] = sid
        flash(f"DEMO оқушы ауыстырылды: {school.student(sid)['full_name']}", "info")
    return redirect(back(url_for("main.student")))


@bp.route("/student")
def student():
    sid = current_student_id()
    st = school.student(sid)
    wd, today_lessons = school.schedule_today(st["class_id"])
    hw = school.homework_list(class_id=st["class_id"], student_id=sid)
    return render_template(
        "student.html",
        st=st,
        avg=school.student_average(sid),
        subject_avgs=school.subject_averages(student_id=sid),
        attendance=school.attendance_rate(student_id=sid),
        today_lessons=today_lessons,
        weekday=school.WEEKDAYS[wd],
        is_today=date.today().isoweekday() == wd,
        times=school.LESSON_TIMES,
        homework=hw,
        pending=sum(1 for h in hw if not h["done"]),
        recent=school.grades(student_id=sid, limit=8),
        achievements=campus.achievements(student_id=sid),
        clubs=[c for c in campus.clubs(student_id=sid) if c["joined"]],
        borrows=campus.active_borrows(student_id=sid),
    )


@bp.route("/teacher")
def teacher():
    tid = to_int(request.args.get("teacher_id"), 1)
    t = school.teacher(tid) or school.teacher(1)
    class_id = to_int(request.args.get("class_id")) or school.classes()[0]["id"]
    day = request.args.get("day") or date.today().isoformat()
    lessons = school.schedule_for_teacher(t["id"])
    week = {wd: [l for l in lessons if l["weekday"] == wd] for wd in school.WEEKDAYS}
    return render_template(
        "teacher.html",
        t=t,
        teachers=school.teachers(),
        classes=school.classes(),
        subjects=school.subjects(),
        students=school.students(),
        class_id=class_id,
        day=day,
        roster=school.attendance_for_class_on(class_id, day),
        week=week,
        weekdays=school.WEEKDAYS,
        times=school.LESSON_TIMES,
        recent=school.grades(subject_id=t["subject_id"], limit=10),
        class_avgs=school.subject_averages(class_id=class_id),
        homework=[h for h in school.homework_list() if h["subject_id"] == t["subject_id"]],
        today=date.today().isoformat(),
    )


@bp.route("/parent", methods=["GET", "POST"])
def parent():
    sid = current_student_id()
    st = school.student(sid)
    if request.method == "POST":
        body = (request.form.get("body") or "").strip()
        title = (request.form.get("title") or "").strip() or "Ата-ана хабарламасы"
        if body:
            content.add_notification("teachers", title, body, f"{st['parent_name']} (ата-ана, {st['full_name']})")
            flash("Хабарлама мұғалімдерге жіберілді. Оны «Хабарламалар» бөлімінен көруге болады.", "success")
        else:
            flash("Хабарлама мәтінін жазыңыз.", "warning")
        return redirect(url_for("main.parent"))
    hw = school.homework_list(class_id=st["class_id"], student_id=sid)
    return render_template(
        "parent.html",
        st=st,
        avg=school.student_average(sid),
        subject_avgs=school.subject_averages(student_id=sid),
        attendance=school.attendance_rate(student_id=sid),
        att_days=school.attendance_for_student(sid, 20),
        status_labels=school.STATUS_LABELS,
        recent=school.grades(student_id=sid, limit=10),
        homework=hw,
        notes=content.notifications("parents")[:5],
        events=campus.upcoming_events(4),
    )
