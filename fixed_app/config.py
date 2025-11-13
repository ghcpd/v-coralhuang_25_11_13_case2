class Config:
    """Central configuration for the fixed Flask application."""

    SECRET_KEY = "dev-secret-key"
    CACHE_TYPE = "simple"
    CACHE_DEFAULT_TIMEOUT = 60
    LANGUAGES = ["en", "zh"]
    BABEL_DEFAULT_LOCALE = "en"
