from datetime import datetime, timedelta

from flask import Blueprint, render_template, request, session, jsonify
from flask_babel import get_locale, Babel

blueprint = Blueprint("fixed_app", __name__)


@blueprint.record_once
def _on_register(state):
    # Sample: we rely on the app's babel to be configured
    pass


@blueprint.app_context_processor
def inject_locale():
    return {"current_locale": str(get_locale())}


@blueprint.route("/")
def index():
    posts = _get_mock_posts()
    server_time = datetime.utcnow()
    return render_template("index.html", posts=posts, server_time=server_time)


@blueprint.route("/explore")
def explore():
    page = request.args.get("page", 1, type=int)
    partial = request.args.get("partial", 0, type=int)
    posts = _get_mock_posts()

    if partial:
        # Partial includes data-locale for client JS to pick up and reformat
        return render_template("explore_fragment.html", posts=posts, page=page, partial=True)
    else:
        server_time = datetime.utcnow()
        return render_template("explore.html", posts=posts, page=page, partial=False, server_time=server_time)


@blueprint.route("/set_locale/<lang>", methods=["POST"])
def set_locale(lang):
    if lang not in ("en", "zh"):
        return jsonify({"ok": False, "error": "unsupported locale"}), 400
    session["lang"] = lang
    # Return a flag for the client to re-apply locale and re-run formatting
    return jsonify({"ok": True, "lang": lang})


@blueprint.route("/debug_locale")
def debug_locale():
    return jsonify({"server_locale": str(get_locale()), "server_time_utc": datetime.utcnow().isoformat() + "Z"})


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
