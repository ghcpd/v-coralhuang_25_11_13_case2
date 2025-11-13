from flask import Flask, request
from flask_babel import Babel
from flask_moment import Moment
from flask_caching import Cache

babel = Babel()
moment = Moment()
cache = Cache()


def create_app(test_config=None):
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config["SECRET_KEY"] = "dev-secret-key"
    app.config["CACHE_TYPE"] = "simple"
    app.config["CACHE_DEFAULT_TIMEOUT"] = 60

    babel.init_app(app)
    moment.init_app(app)
    cache.init_app(app)

    # Initialize Babel with the selector (compatible with Flask-Babel 3.x and 2.x)
    def select_locale():
        from flask import session
        if "lang" in session:
            return session["lang"]
        return request.accept_languages.best_match(["en", "zh"]) or "en"
    babel.init_app(app, locale_selector=select_locale)

    from . import views
    app.register_blueprint(views.bp)

    return app
