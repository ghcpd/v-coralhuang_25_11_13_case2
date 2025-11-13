from flask import Flask
from flask_babel import Babel
from flask_moment import Moment
from flask_caching import Cache

babel = Babel()
moment = Moment()
cache = Cache()


def create_app(config=None):
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.update({
        "SECRET_KEY": "fixed-secret",
        "CACHE_TYPE": "simple",
        "CACHE_DEFAULT_TIMEOUT": 60,
        # minimal babel config
        "BABEL_DEFAULT_LOCALE": "en",
        "BABEL_SUPPORTED_LOCALES": ["en", "zh"],
    })

    if config:
        app.config.update(config)

    # Locale selection: Session override > Accept-Language
    from flask import request, session as _session

    def _select_locale():
        if "lang" in _session:
            return _session["lang"]
        return request.accept_languages.best_match(["en", "zh"]) or "en"

    babel.init_app(app, locale_selector=_select_locale)
    moment.init_app(app)
    cache.init_app(app)

    # Import views at runtime to avoid circular imports
    from .views import blueprint
    app.register_blueprint(blueprint)

    # Fix caching headers: include Vary: Accept-Language
    @app.after_request
    def _after_request(resp):
        resp.headers["Cache-Control"] = "public, max-age=10"
        vary = resp.headers.get("Vary")
        if vary:
            if "Accept-Language" not in vary:
                resp.headers["Vary"] = vary + ", Accept-Language"
        else:
            resp.headers["Vary"] = "Accept-Language"
        return resp

    return app
