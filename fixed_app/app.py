"""
Fixed application - solves all localization drift issues.

Key improvements:
1. Proper backend/frontend locale synchronization
2. SPA re-formatting after partial HTML injection
3. Datepicker locale-aware configuration
4. Proper Vary: Accept-Language header
5. Full page reload on locale change for client/server sync
"""
from datetime import datetime, timedelta
from flask import Flask, render_template, request, session, jsonify
from flask_babel import Babel, get_locale
from flask_moment import Moment
from flask_caching import Cache

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = "dev-secret-key-fixed"

# Cache configuration with proper headers
app.config["CACHE_TYPE"] = "simple"
app.config["CACHE_DEFAULT_TIMEOUT"] = 60
app.config["BABEL_DEFAULT_LOCALE"] = "en"
app.config["BABEL_DEFAULT_TIMEZONE"] = "UTC"

def select_locale():
    """
    Locale selector with clear precedence:
    1. Session language (user explicitly set)
    2. Accept-Language header
    3. Default to 'en'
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
    Inject current locale and configuration into templates.
    """
    current_locale = str(get_locale())
    # Map Flask locale to moment.js locale
    moment_locale = "zh-cn" if current_locale.startswith("zh") else "en"
    # Map to datepicker locale
    datepicker_locale = "zh-CN" if current_locale.startswith("zh") else "en"
    datepicker_format = "yyyy-mm-dd" if current_locale.startswith("zh") else "mm/dd/yyyy"
    
    return {
        "current_locale": current_locale,
        "moment_locale": moment_locale,
        "datepicker_locale": datepicker_locale,
        "datepicker_format": datepicker_format,
    }


@app.after_request
def add_cache_headers(response):
    """
    FIX: Add proper cache headers for localized content.
    - Add Vary: Accept-Language to prevent cross-locale cache issues
    - Choose appropriate Cache-Control for content
    """
    # For HTML responses, add Vary header and conservative cache
    if response.content_type and "text/html" in response.content_type:
        response.headers["Vary"] = "Accept-Language"
        response.headers["Cache-Control"] = "public, max-age=300"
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
    
    FIX: Partial fragments are properly formatted and include necessary
    data attributes for client-side re-formatting after injection.
    """
    page = request.args.get("page", 1, type=int)
    partial = request.args.get("partial", 0, type=int)

    posts = _get_mock_posts()

    if partial:
        # Return only the posts list to be injected by SPA
        # Use explicit template for partial to avoid extends issues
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
    
    FIX: Returns a JSON response with a 'reload' hint so the client
    knows to reload the page to sync frontend and backend locales.
    This ensures consistency after language change.
    """
    if lang not in ("en", "zh"):
        return jsonify({"ok": False, "error": "unsupported locale"}), 400

    session["lang"] = lang
    session.modified = True

    # FIX: Signal client to reload
    return jsonify({"ok": True, "lang": lang, "should_reload": True})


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
