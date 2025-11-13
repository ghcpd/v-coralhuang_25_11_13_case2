"""
Legacy buggy demo application.

THIS IS THE INTENTIONALLY BUGGY VERSION - DO NOT FIX.

This app demonstrates multiple localization drift problems:
1. Backend/frontend locale desynchronization
2. SPA partial rendering not re-formatting timestamps
3. Bootstrap datepicker not integrated with locale
4. Missing Vary: Accept-Language header causing cache misses
"""
from datetime import datetime, timedelta

from flask import Flask, render_template, request, session, jsonify
from flask_babel import Babel, get_locale
from flask_moment import Moment
from flask_caching import Cache

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = "dev-secret-key"
app.config["BABEL_DEFAULT_LOCALE"] = "en"
app.config["BABEL_DEFAULT_TIMEZONE"] = "UTC"

# Basic cache configuration to simulate caching issues
app.config["CACHE_TYPE"] = "simple"
app.config["CACHE_DEFAULT_TIMEOUT"] = 60

def select_locale():
    """
    Locale selector:
    - If user has chosen a language in session, use that.
    - Otherwise, fall back to Accept-Language.
    """
    if "lang" in session:
        return session["lang"]
    return request.accept_languages.best_match(["en", "zh"]) or "en"

babel = Babel(app, locale_selector=select_locale)
moment = Moment(app)
cache = Cache(app)


@app.context_processor
def inject_locale():
    """
    Inject current locale into Jinja context.
    This itself is fine; the drift problem is on the frontend side.
    """
    return {
        "current_locale": str(get_locale())
    }


@app.after_request
def add_cache_headers(response):
    """
    Intentionally buggy caching:
    - We add aggressive caching.
    - We do NOT add `Vary: Accept-Language`, which will cause
      cross-locale leakage when cached by browser/CDN.
    """
    response.headers["Cache-Control"] = "public, max-age=60"
    # BUG: missing Vary: Accept-Language
    # Correct would be:
    # response.headers["Vary"] = "Accept-Language"
    return response


def _get_mock_posts():
    """
    Generate a few mock posts with timestamps.
    """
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


@app.route("/")
def index():
    """
    Index page with mixed server/client datetime rendering.
    """
    posts = _get_mock_posts()
    server_time = datetime.utcnow()
    return render_template("index.html", posts=posts, server_time=server_time)


@app.route("/explore")
def explore():
    """
    Explore page:
    - Full page render for normal navigation.
    - Partial HTML fragment for SPA-style loading when `?partial=1`.
    """
    page = request.args.get("page", 1, type=int)
    partial = request.args.get("partial", 0, type=int)

    posts = _get_mock_posts()

    if partial:
        # Return only the posts list to be injected by SPA
        return render_template("explore_partial.html", posts=posts, page=page)
    else:
        # Full page render
        server_time = datetime.utcnow()
        return render_template(
            "explore_full.html",
            posts=posts,
            page=page,
            server_time=server_time,
        )


@app.route("/set_locale/<lang>", methods=["POST"])
def set_locale(lang):
    """
    Update locale in session via AJAX.
    Buggy behavior:
    - Only updates server-side session.
    - Does NOT trigger full page reload.
    - Does NOT sync frontend moment.js locale.
    """
    if lang not in ("en", "zh"):
        return jsonify({"ok": False, "error": "unsupported locale"}), 400

    session["lang"] = lang

    # Intentionally only return JSON; no redirect or reload hint
    return jsonify({"ok": True, "lang": lang})


@app.route("/debug_locale")
def debug_locale():
    """
    Debug endpoint to show current server locale and time.
    """
    return jsonify(
        {
            "server_locale": str(get_locale()),
            "server_time_utc": datetime.utcnow().isoformat() + "Z",
        }
    )


if __name__ == "__main__":
    app.run(debug=True)
