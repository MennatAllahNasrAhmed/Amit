import json
import re
from pathlib import Path

from glucocare.i18n import S

STATIC = Path(__file__).resolve().parents[1] / "glucocare" / "static"
TEMPLATES = Path(__file__).resolve().parents[1] / "glucocare" / "templates"


def test_index_renders_both_languages(app):
    c = app.test_client()
    ar = c.get("/?lang=ar").get_data(as_text=True)
    en = c.get("/?lang=en").get_data(as_text=True)
    assert 'lang="ar" dir="rtl"' in ar and 'lang="en" dir="ltr"' in en
    assert "ابدأ من جديد" in ar and "Start over" in en
    data = re.search(r'<script type="application/json" id="ui-data">(.*?)</script>', en, re.S).group(1)
    ui = json.loads(data.replace("\\u0026", "&"))
    assert set(ui) == {"ar", "en"} and ui["en"]["send"] == "Send" and ui["ar"]["send"] == "إرسال"


def test_language_cookie_and_accept_language(app):
    c = app.test_client()
    assert 'lang="en"' in c.get("/", headers={"Accept-Language": "en-US,en;q=0.9"}).get_data(as_text=True)
    assert 'lang="ar"' in c.get("/", headers={"Accept-Language": "ar-EG,ar;q=0.9"}).get_data(as_text=True)
    c.set_cookie("gc_lang", "en")
    assert 'lang="en"' in c.get("/", headers={"Accept-Language": "ar"}).get_data(as_text=True)


def test_privacy_and_about_pages(app):
    c = app.test_client()
    p_ar, p_en = (c.get(f"/privacy?lang={x}").get_data(as_text=True) for x in ("ar", "en"))
    assert "سياسة الخصوصية" in p_ar and "Privacy notice" in p_en
    assert "gc_session" in p_en and "30 minutes" in p_en and "not enabled" in p_en
    a_en = c.get("/about?lang=en").get_data(as_text=True)
    assert "synthetic data" in a_en and "0.975" in a_en and "0.765" in a_en and "<table>" in a_en
    assert "المقياس" not in a_en and "عن الموديل" in c.get("/about?lang=ar").get_data(as_text=True)


def test_pages_have_no_external_resources_or_inline_code(app):
    c = app.test_client()
    for url in ("/", "/privacy", "/about"):
        html = c.get(url).get_data(as_text=True)
        assert not re.search(r'(src|href)="https?://', html), url          # no CDNs, fonts or trackers
        assert not re.search(r"<script(?![^>]*(src=|type=\"application/json\"))", html), url
        assert " style=" not in html and "onclick=" not in html, url


def test_js_never_writes_html():
    js = (STATIC / "app.js").read_text(encoding="utf-8")
    for banned in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function", "localStorage"):
        assert banned not in js, banned


def test_every_ui_key_used_in_templates_exists():
    used = set()
    for f in TEMPLATES.glob("*.html"):
        used |= set(re.findall(r"ui\[lang\]\.(\w+)", f.read_text(encoding="utf-8")))
        used |= set(re.findall(r'data-ui(?:-aria)?="(\w+)"', f.read_text(encoding="utf-8")))
    js = (STATIC / "app.js").read_text(encoding="utf-8")
    used |= set(re.findall(r'\bui\("(\w+)"\)', js))
    missing = {k for k in used if f"ui_{k}" not in S}
    assert not missing, missing


def test_translation_table_is_complete():
    for key, v in S.items():
        assert set(v) == {"ar", "en"} and v["ar"].strip() and v["en"].strip(), key
        ph = lambda x: set(re.findall(r"\{(\w+)(?::[^}]*)?\}", x))  # noqa: E731
        assert ph(v["ar"]) == ph(v["en"]), f"placeholder mismatch in {key}"
