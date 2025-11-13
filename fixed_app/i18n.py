from flask import request, session

from .config import Config


LANGUAGES = Config.LANGUAGES


def select_locale():
    """Choose locale by session override, then Accept-Language, then fallback."""
    lang = session.get("locale")
    if lang in LANGUAGES:
        return lang
    return request.accept_languages.best_match(LANGUAGES) or Config.BABEL_DEFAULT_LOCALE


def moment_locale_for(locale):
    """Return the moment.js locale identifier for a given Flask locale."""
    if locale and locale.startswith("zh"):
        return "zh-cn"
    return "en"


def datepicker_config_for(locale):
    """Return the datepicker options that match the current locale."""
    if locale and locale.startswith("zh"):
        return {
            "language": "zh-CN",
            "format": "yyyy-mm-dd",
            "placeholder": "选择日期",
        }
    return {
        "language": "en",
        "format": "mm/dd/yyyy",
        "placeholder": "Pick a date",
    }
