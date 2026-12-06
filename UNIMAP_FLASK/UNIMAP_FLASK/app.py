"""UNIMAP — №19 мектеп-гимназиясына арналған цифрлық мектеп платформасы.

Жергілікті іске қосу:   python app.py --open
Render / production:    gunicorn app:app
"""
import os
import secrets
import socket
import sys
import threading
import webbrowser

from flask import Flask, abort, render_template, request, session

from config import Config
from database import db
from models import content, school

NAV = [
    ("Басты", [
        ("main.dashboard", "bi-grid-1x2", "Dashboard"),
        ("main.student", "bi-person-badge", "Оқушы кабинеті"),
        ("main.teacher", "bi-person-workspace", "Мұғалім кабинеті"),
        ("main.parent", "bi-people", "Ата-ана кабинеті"),
    ]),
    ("Оқу", [
        ("academic.schedule", "bi-calendar3-week", "Сабақ кестесі"),
        ("academic.grades", "bi-mortarboard", "Бағалар"),
        ("academic.attendance", "bi-clipboard-check", "Қатысу"),
        ("academic.homework", "bi-journal-check", "Үй тапсырмалары"),
    ]),
    ("Мектеп әлемі", [
        ("campus.navigator", "bi-map", "Smart Navigator"),
        ("campus.library", "bi-book-half", "Кітапхана"),
        ("comms.assistant", "bi-robot", "AI Assistant"),
        ("campus.live", "bi-broadcast", "UNIMAP Live"),
        ("campus.clubs", "bi-stars", "Үйірмелер"),
        ("campus.achievements", "bi-trophy", "Жетістіктер"),
        ("campus.calendar", "bi-calendar-event", "Күнтізбе"),
        ("comms.notifications", "bi-bell", "Хабарламалар"),
    ]),
    ("Басқару", [
        ("analytics.index", "bi-graph-up-arrow", "Аналитика"),
        ("studio.index", "bi-sliders", "UNIMAP Studio"),
    ]),
]


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    app.json.ensure_ascii = False
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    from routes import register_blueprints
    register_blueprints(app)

    @app.before_request
    def csrf_protect():
        if request.method == "POST":
            token = session.get("csrf_token")
            sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
            if not token or not sent or not secrets.compare_digest(token, sent):
                abort(400, description="CSRF токені жарамсыз. Бетті жаңартып, қайта көріңіз.")

    @app.context_processor
    def inject_globals():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        sid = session.get("student_id", 1)
        me = school.student(sid) or school.student(1)
        return {
            "nav": NAV,
            "site": content.settings(),
            "unread_count": content.unread_count(),
            "csrf_token": session["csrf_token"],
            "me": me,
            "all_students": school.students(),
            "studio_ok": session.get("studio_ok", False),
        }

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("error.html", code=404, message="Бұл бет табылмады."), 404

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("error.html", code=400, message=e.description), 400

    @app.route("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()


def free_port(host, start, attempts=10):
    """5000 порты бос болмаса, келесі бос портты табады (5001, 5002, ...)."""
    for port in range(start, start + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((host, port))
                return port
            except OSError:
                continue
    return start


if __name__ == "__main__":
    host = app.config["HOST"]
    port = free_port(host, app.config["PORT"])
    url = f"http://{host}:{port}/"
    print("=" * 56)
    print(" UNIMAP іске қосылды:", url)
    print(" Тоқтату үшін: Ctrl + C")
    print("=" * 56)
    if "--open" in sys.argv:
        threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    app.run(host=host, port=port, debug=False, use_reloader=False)
