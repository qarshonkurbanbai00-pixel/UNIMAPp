"""UNIMAP Studio — сайт мазмұнын басқару (CMS). Құпиясөзбен қорғалған."""
import secrets
from functools import wraps

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from models import campus, content
from routes.helpers import to_int

bp = Blueprint("studio", __name__, url_prefix="/studio")


def studio_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("studio_ok"):
            return redirect(url_for("studio.login"))
        return view(*args, **kwargs)
    return wrapper


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        expected = current_app.config["STUDIO_PASSWORD"]
        if secrets.compare_digest(request.form.get("password", ""), expected):
            session["studio_ok"] = True
            flash("UNIMAP Studio-ға қош келдіңіз!", "success")
            return redirect(url_for("studio.index"))
        flash("Құпиясөз қате.", "danger")
    return render_template("studio_login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.pop("studio_ok", None)
    flash("Studio-дан шықтыңыз.", "info")
    return redirect(url_for("main.dashboard"))


@bp.route("/")
@studio_required
def index():
    edit_id = to_int(request.args.get("edit"))
    return render_template("studio.html", settings_labels=content.EDITABLE_SETTINGS, posts=content.live_posts(limit=100),
                           categories=content.LIVE_CATEGORIES, edit=content.live_post(edit_id) if edit_id else None,
                           audiences=content.AUDIENCES, event_categories=campus.EVENT_CATEGORIES,
                           events=campus.upcoming_events(8))


@bp.route("/settings", methods=["POST"])
@studio_required
def save_settings():
    content.save_settings({k: request.form.get(k, "") for k in content.EDITABLE_SETTINGS})
    flash("Сайт баптаулары сақталды.", "success")
    return redirect(url_for("studio.index"))


@bp.route("/posts", methods=["POST"])
@studio_required
def save_post():
    title = (request.form.get("title") or "").strip()
    body = (request.form.get("body") or "").strip()
    if not title or not body:
        flash("Жазбаның тақырыбы мен мәтінін толтырыңыз.", "danger")
        return redirect(url_for("studio.index"))
    post_id = to_int(request.form.get("id"))
    pinned = bool(request.form.get("pinned"))
    if post_id:
        content.update_live_post(post_id, title, body, request.form.get("category"), pinned)
        flash("Жазба жаңартылды.", "success")
    else:
        content.add_live_post(title, body, request.form.get("category"), pinned)
        flash("UNIMAP Live-қа жаңа жазба жарияланды.", "success")
    return redirect(url_for("studio.index"))


@bp.route("/posts/<int:post_id>/delete", methods=["POST"])
@studio_required
def delete_post(post_id):
    content.delete_live_post(post_id)
    flash("Жазба өшірілді.", "info")
    return redirect(url_for("studio.index"))
