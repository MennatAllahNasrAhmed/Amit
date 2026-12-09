"""HTTP routes: pages + the JSON chat API."""
from flask import Blueprint, current_app, jsonify, make_response, render_template, request

from . import __version__, chatbot
from .i18n import S, norm_lang

bp = Blueprint("main", __name__)


# ----------------------------------------------------------------------------- helpers
def _page_lang() -> str:
    """?lang= wins, then the gc_lang cookie, then Accept-Language, default Arabic."""
    q = request.args.get("lang") or request.cookies.get("gc_lang")
    if q in ("ar", "en"):
        return q
    return request.accept_languages.best_match(["ar", "en"]) or "ar"


def _ui_strings() -> dict:
    return {lang: {k[3:]: v[lang] for k, v in S.items() if k.startswith("ui_")} for lang in ("ar", "en")}


def _load_state() -> dict:
    cfg = current_app.config
    return current_app.extensions["codec"].unseal(request.cookies.get(cfg["SESSION_COOKIE_NAME"])) or {}


def _json_with_state(payload: dict, state: dict, status: int = 200):
    cfg = current_app.config
    resp = make_response(jsonify(payload), status)
    resp.set_cookie(cfg["SESSION_COOKIE_NAME"], current_app.extensions["codec"].seal(state),
                    max_age=cfg["SESSION_MINUTES"] * 60, httponly=True, secure=cfg["SESSION_COOKIE_SECURE"],
                    samesite=cfg["SESSION_COOKIE_SAMESITE"], path="/")
    return resp


def _lang_from(payload) -> str:
    lang = payload.get("lang") if isinstance(payload, dict) else None
    return norm_lang(lang if lang in ("ar", "en") else request.cookies.get("gc_lang"))


# ----------------------------------------------------------------------------- pages
@bp.get("/")
def index():
    lang = _page_lang()
    return render_template("index.html", lang=lang, ui=_ui_strings(), page="chat")


@bp.get("/privacy")
def privacy():
    lang = _page_lang()
    return render_template("privacy.html", lang=lang, ui=_ui_strings(), page="privacy",
                           minutes=current_app.config["SESSION_MINUTES"],
                           llm_enabled=chatbot.llm.available())


@bp.get("/about")
def about():
    lang = _page_lang()
    model = current_app.extensions["model"]
    return render_template("about.html", lang=lang, ui=_ui_strings(), page="about",
                           m=model.meta, manifest=model.manifest, version=__version__)


# ----------------------------------------------------------------------------- API
@bp.post("/api/start")
def start():
    payload = request.get_json(silent=True) or {}
    state = {}
    reply = current_app.extensions["engine"].start(state, _lang_from(payload))
    return _json_with_state(reply, state)


@bp.post("/api/lang")
def set_lang():
    """Switch language mid-conversation; the current question is re-asked in the new language."""
    payload = request.get_json(silent=True) or {}
    state = _load_state()
    reply = current_app.extensions["engine"].set_lang(state, _lang_from(payload))
    return _json_with_state(reply, state)


@bp.post("/api/chat")
def chat():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("message"), str):
        return jsonify({"error": {"code": "bad_request"}}), 400
    engine = current_app.extensions["engine"]
    state = _load_state()
    if not state:                                   # no / expired / tampered session -> start over
        state = {}
        reply = engine.start(state, _lang_from(payload))
        reply["expired"] = True
        return _json_with_state(reply, state)
    reply = engine.handle(state, payload["message"])
    return _json_with_state(reply, state)


# ----------------------------------------------------------------------------- ops
@bp.get("/health")
def health():
    """Liveness: the process is up."""
    return jsonify({"status": "ok", "version": __version__})


@bp.get("/ready")
def ready():
    """Readiness: the model is loaded and verified."""
    model = current_app.extensions.get("model")
    if model is None:
        return jsonify({"status": "unavailable"}), 503
    return jsonify({"status": "ready", "version": __version__, "model_sha256": model.manifest["sha256"][:12],
                    "llm_enabled": chatbot.llm.available()})
