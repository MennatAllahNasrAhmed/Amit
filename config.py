"""GlucoCare: bilingual (Arabic/English) diabetes-risk chatbot. Experimental, not a medical device."""
__version__ = "1.0.0"


def create_app(overrides: dict = None):
    """Application factory."""
    import logging

    from flask import Flask
    from werkzeug.middleware.proxy_fix import ProxyFix

    from . import chatbot
    from .config import Config
    from .ml import RiskModel
    from .routes import bp
    from .security import init_security
    from .sessions import SessionCodec

    Config.validate()
    app = Flask(__name__)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)

    logging.basicConfig(level=app.config["LOG_LEVEL"], format="%(asctime)s %(levelname)s %(name)s %(message)s")
    if app.config["TRUST_PROXY"]:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    model = RiskModel()                               # raises ModelIntegrityError if files are missing/modified
    chatbot.configure(medians=model.meta.get("medians"), session_minutes=app.config["SESSION_MINUTES"])
    app.extensions["model"] = model
    app.extensions["engine"] = chatbot.ChatEngine(model)
    app.extensions["codec"] = SessionCodec(app.config["SECRET_KEY"], app.config["SESSION_MINUTES"] * 60)

    init_security(app)
    app.register_blueprint(bp)
    return app
