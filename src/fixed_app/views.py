from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, session, jsonify, current_app
from flask_babel import get_locale

bp = Blueprint("main", __name__)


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


@bp.app_context_processor
def inject_locale():
    return {"current_locale": str(get_locale())}


@bp.after_app_request
def add_cache_headers(response):
    # Safer caching: include Vary: Accept-Language to avoid cross-locale leakage
    response.headers["Cache-Control"] = "no-store, must-revalidate"
    response.headers["Vary"] = "Accept-Language"
    return response


@bp.route("/")
def index():
    posts = _get_mock_posts()
    server_time = datetime.utcnow()
    return render_template("index.html", posts=posts, server_time=server_time)


@bp.route("/explore")
def explore():
    page = request.args.get("page", 1, type=int)
    partial = request.args.get("partial", 0, type=int)

    posts = _get_mock_posts()

    if partial:
        return render_template("explore_partial.html", posts=posts, page=page)

    server_time = datetime.utcnow()
    return render_template("explore.html", posts=posts, page=page, server_time=server_time)


@bp.route("/set_locale/<lang>", methods=["POST"])
def set_locale(lang):
    if lang not in ("en", "zh"):
        return jsonify({"ok": False, "error": "unsupported locale"}), 400

    session["lang"] = lang

    # Return an explicit hint for the client to update moment.js locale and reformat
    # This avoids reliance on page reloads or implicit behavior.
    client_locale = "zh-cn" if lang.startswith("zh") else "en"
    return jsonify({"ok": True, "lang": lang, "client_locale": client_locale})


@bp.route("/debug_locale")
def debug_locale():
    return jsonify({
        "server_locale": str(get_locale()),
        "server_time_utc": datetime.utcnow().isoformat() + "Z",
    })
