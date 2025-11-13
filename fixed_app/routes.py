from datetime import datetime, timedelta

from flask import Blueprint, jsonify, render_template, request, session
from flask_babel import get_locale

from .config import Config
from .i18n import LANGUAGES, datepicker_config_for, moment_locale_for, select_locale

main_bp = Blueprint("main", __name__)


def _get_mock_posts():
    now = datetime.utcnow()
    posts = []
    for i in range(1, 6):
        post_time = now - timedelta(hours=i * 3)
        posts.append(
            {
                "id": i,
                "title": f"Post {i}",
                "created_at": post_time,
                "created_at_iso": post_time.isoformat() + "Z",
            }
        )
    return posts


@main_bp.route("/")
def index():
    server_time = datetime.utcnow()
    posts = _get_mock_posts()
    return render_template("index.html", posts=posts, server_time=server_time)


@main_bp.route("/explore")
def explore():
    page = request.args.get("page", 1, type=int)
    partial = request.args.get("partial", type=int)
    posts = _get_mock_posts()

    if partial:
        return render_template("explore_fragment.html", posts=posts, page=page)

    server_time = datetime.utcnow()
    return render_template(
        "explore.html",
        posts=posts,
        page=page,
        partial=False,
        server_time=server_time,
    )


@main_bp.route("/set_locale/<lang>", methods=["POST"])
def set_locale(lang):
    if lang not in LANGUAGES:
        return jsonify({"ok": False, "error": "unsupported locale"}), 400

    session["locale"] = lang
    return jsonify(
        {
            "ok": True,
            "locale": lang,
            "moment_locale": moment_locale_for(lang),
            "datepicker": datepicker_config_for(lang),
        }
    )


@main_bp.route("/debug_locale")
def debug_locale():
    return jsonify(
        {
            "server_locale": str(get_locale()),
            "server_time_utc": datetime.utcnow().isoformat() + "Z",
        }
    )
