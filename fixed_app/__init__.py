from flask import Flask
from flask_babel import Babel, get_locale
from flask_caching import Cache
from flask_moment import Moment

from .config import Config
from .i18n import datepicker_config_for, moment_locale_for, select_locale
from .routes import main_bp

babel = Babel()
moment = Moment()
cache = Cache()


def create_app(config=None):
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(Config)
    if config:
        app.config.update(config)

    babel.init_app(app, locale_selector=select_locale)
    moment.init_app(app)
    cache.init_app(app)

    @app.context_processor
    def inject_locale():
        current_locale = str(get_locale())
        picker = datepicker_config_for(current_locale)
        return {
            "current_locale": current_locale,
            "moment_locale": moment_locale_for(current_locale),
            "datepicker_format": picker["format"],
            "datepicker_language": picker["language"],
            "datepicker_placeholder": picker["placeholder"],
        }

    @app.after_request
    def add_cache_headers(response):
        response.headers[
            "Cache-Control"
        ] = "private, max-age=0, no-cache, no-store, must-revalidate"
        vary = response.headers.get("Vary", "")
        vary_values = [value.strip() for value in vary.split(",") if value.strip()]
        if "Accept-Language" not in vary_values:
            vary_values.append("Accept-Language")
        response.headers["Vary"] = ", ".join(vary_values)
        return response

    app.register_blueprint(main_bp)
    return app
