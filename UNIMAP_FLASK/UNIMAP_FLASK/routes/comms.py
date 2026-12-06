"""Хабарламалар және AI Assistant."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from models import assistant as bot
from models import content
from routes.helpers import back, to_int

bp = Blueprint("comms", __name__)


@bp.route("/notifications", methods=["GET", "POST"])
def notifications():
    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        body = (request.form.get("body") or "").strip()
        if title and body:
            content.add_notification(request.form.get("audience"), title, body,
                                     (request.form.get("sender") or "").strip())
            flash("Хабарлама жіберілді.", "success")
        else:
            flash("Тақырып пен мәтінді толтырыңыз.", "danger")
        return redirect(url_for("comms.notifications"))
    audience = request.args.get("audience") or ""
    return render_template("notifications.html", items=content.notifications(audience), audience=audience,
                           audiences=content.AUDIENCES)


@bp.route("/notifications/read", methods=["POST"])
def notifications_read():
    content.mark_read(to_int(request.form.get("id")))
    return redirect(back(url_for("comms.notifications")))


@bp.route("/notifications/<int:nid>/delete", methods=["POST"])
def notifications_delete(nid):
    content.delete_notification(nid)
    flash("Хабарлама өшірілді.", "info")
    return redirect(back(url_for("comms.notifications")))


@bp.route("/assistant")
def assistant():
    return render_template("assistant.html", suggestions=bot.SUGGESTIONS)
