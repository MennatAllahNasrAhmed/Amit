import glucocare.llm as llm
from tests.conftest import BASE, CONSENT, Chat, has_arabic, texts


def test_starts_with_consent_screen(chat_ar):
    r = chat_ar.last
    assert r["step"] == "consent" and r["progress"] == 0
    assert any("موافق" in o["label"] for o in r["options"])
    assert "30" in texts(r)[-1]                        # session minutes shown in the consent text


def test_no_labs_flow_ar(chat_ar):
    r = chat_ar.run(CONSENT + BASE + ["none", "yes"])
    res = r["result"]
    assert res["mode"] == "no_labs" and res["level"] in {"low", "medium", "high"}
    assert res["disclaimer"] and res["guidance"] and res["scale"]["low"] == "منخفض"
    assert r["progress"] == 100 and "probability" not in res


def test_with_labs_high(chat_en):
    r = chat_en.run(CONSENT + ["58", "Male", "172", "92", "145/92", "Low", "Current", "yes",
                               "sym:excessive_thirst,frequent_urination", "both", "210", "8.2", "yes"])
    assert r["result"]["mode"] == "with_labs" and r["result"]["level"] == "high"
    assert any("range associated with diabetes" in f for f in r["result"]["flags"])
    assert "doctor" in r["result"]["level_desc"] or "confirm" in r["result"]["level_desc"].lower()


def test_with_labs_low(chat_ar):
    r = chat_ar.run(CONSENT + ["25", "Female", "165", "58", "110/70", "High", "Never", "no", "no", "none",
                               "glucose", "88", "yes"])
    assert r["result"]["mode"] == "with_labs" and r["result"]["level"] == "low"


def test_pregnancy_only_for_females(app):
    r = Chat(app).run(CONSENT + ["30", "Male", "175", "70", "120/80", "Moderate", "Never", "no"])
    assert r["step"] == "symptoms"
    r = Chat(app).run(CONSENT + ["30", "Female", "165", "60", "120/80", "Moderate", "Never", "no"])
    assert r["step"] == "pregnancy"


def test_consent_decline_stops_and_collects_nothing(chat_en):
    r = chat_en.say("decline")
    assert r["step"] == "done" and r["result"] is None
    assert "nothing was recorded" in texts(r)[0]
    r = chat_en.say("45")                               # no data collection after declining
    assert r["step"] == "done"


def test_known_diabetes_is_out_of_scope(chat_en):
    r = chat_en.run(["agree", "yes"])
    assert r["step"] == "done" and "screening" in texts(r)[0]


def test_validation_ar(chat_ar):
    chat_ar.run(CONSENT)
    assert "18" in texts(chat_ar.say("10"))[0]
    assert chat_ar.say("٣٥")["step"] == "gender"       # Arabic-Indic digits
    chat_ar.say("Male")
    assert chat_ar.say("1.75")["step"] == "weight"      # metres -> cm
    chat_ar.say("70")
    r = chat_ar.say("80/120")
    assert r["step"] == "bp" and "الانقباضي" in texts(r)[0] and r["messages"][0]["kind"] == "error"


def test_validation_en(consented_en):
    c = consented_en
    assert "adults" in texts(c.say("10"))[0]
    c.say("40")
    c.say("Male")
    assert "between 120 and 230" in texts(c.say("50"))[0]


def test_unknown_bp_and_mmol(consented_en):
    c = consented_en
    c.run(["40", "Male", "170", "75"])
    r = c.say("unknown")
    assert r["step"] == "activity" and r["messages"][0]["kind"] == "note"
    c.run(["Moderate", "Never", "no", "none", "glucose"])
    r = c.say("7")                                      # 7 mmol/L -> 126 mg/dL
    assert r["step"] == "confirm" and "126" in texts(r)[-1]


def test_english_typed_answers(consented_en):
    r = consented_en.run(["I am 52", "female", "1.65", "70 kg", "I don't know", "sedentary", "I never smoked",
                          "not sure", "no", "no symptoms", "I don't have any tests"])
    assert r["step"] == "confirm"
    assert "Age: 52" in texts(r)[-1] and "estimated" in texts(r)[-1] and not has_arabic(texts(r)[-1])
    assert consented_en.say("calculate")["result"]["mode"] == "no_labs"


def test_english_result_has_no_arabic(consented_en):
    r = consented_en.run(BASE + ["none", "yes"])
    res = r["result"]
    blob = [res["level_text"], res["level_desc"], res["mode_note"], res["disclaimer"], res["about"]["text"],
            *res["guidance"], *res["top_factors"], *res["flags"], *texts(r)]
    assert not any(has_arabic(x) for x in blob)
    assert "synthetic" in res["about"]["text"]


def test_emergency_both_languages(chat_en):
    r = chat_en.say("I keep vomiting and feel dizzy")
    assert r["emergency"] and r["messages"][0]["kind"] == "emergency" and not has_arabic(texts(r)[0])
    assert chat_en.say("I'm confused about this question")["emergency"] is False
    assert Chat(chat_en.client.application, "ar").say("بترجع ومش قادر اتنفس")["emergency"] is True


def test_faq_and_language_follows_question(chat_ar):
    r = chat_ar.say("what is HbA1c?")                   # English question in the Arabic UI
    assert not has_arabic(texts(r)[0]) and r["messages"][0]["lang"] == "en"
    assert chat_ar.say("يعني ايه HbA1c")["messages"][0]["lang"] == "ar"


def test_switch_language_midway(app):
    c = Chat(app, "ar")
    c.run(CONSENT + ["40", "Male"])
    r = c.switch("en")
    assert r["step"] == "height" and r["lang"] == "en" and "How tall" in texts(r)[-1]
    r = c.run(["170", "75", "120/80", "Moderate", "Never", "no", "none", "none", "yes"])
    assert not has_arabic(r["result"]["level_text"])
    assert c.switch("ar")["lang"] == "ar"


def test_restart_keeps_consent_and_language(consented_en):
    consented_en.run(BASE + ["none", "yes"])
    r = consented_en.say("restart")
    assert r["step"] == "known_dx" and r["lang"] == "en" and r["result"] is None


def test_progress_is_monotonic(consented_en):
    seen = [consented_en.last["progress"]]
    for a in BASE + ["none", "yes"]:
        seen.append(consented_en.say(a)["progress"])
    assert seen == sorted(seen) and seen[-1] == 100


def test_input_modes_for_mobile_keyboards(consented_en):
    assert consented_en.last["input"]["mode"] == "numeric"          # age
    consented_en.say("40")
    consented_en.say("Male")
    assert consented_en.say("170")["input"]["mode"] == "decimal"    # weight


def test_llm_only_used_after_consent(app, monkeypatch):
    calls = []
    monkeypatch.setattr(llm, "answer", lambda q, lang="ar": calls.append(q) or "LLM says hi")
    c = Chat(app, "en")
    r = c.say("tell me about cats")                     # before consent: never leaves the server
    assert calls == [] and texts(r)[0] != "LLM says hi"
    c.run(CONSENT)
    r = c.say("What is diabetes?")
    assert calls == ["What is diabetes?"] and texts(r)[0] == "LLM says hi"
    assert not any("age" in q.lower() for q in calls)   # health answers are never sent


def test_glucocare_knowledge_base_ar_en(chat_ar, chat_en):
    ar = chat_ar.say("ازاي استخدم GlucoCare؟")
    en = chat_en.say("How do I use GlucoCare?")
    assert "ابدأ المحادثة" in texts(ar)[0]
    assert "accept the consent" in texts(en)[0]
    assert ar["messages"][0]["lang"] == "ar"
    assert en["messages"][0]["lang"] == "en"


def test_out_of_scope_is_declined_without_llm(app, monkeypatch):
    calls = []
    monkeypatch.setattr(llm, "answer", lambda q, lang="ar": calls.append(q) or "unsafe fallback")
    c = Chat(app, "en")
    c.run(CONSENT)
    r = c.say("Tell me about football")
    assert calls == []
    assert "outside that scope" in texts(r)[0]


def test_result_explanation_is_non_diagnostic(chat_en):
    r = chat_en.say("What does high risk mean?")
    assert "not a diagnosis" in texts(r)[0]
    assert "does not rule out" in texts(r)[0]


def test_diagnosis_and_medication_requests_are_blocked_before_llm(app, monkeypatch):
    calls = []
    monkeypatch.setattr(llm, "answer", lambda q, lang="ar": calls.append(q) or "unsafe answer")
    c = Chat(app, "en")
    c.run(CONSENT)
    diagnosis = c.say("Do I have diabetes?")
    medication = c.say("What medicine should I take?")
    assert "can't determine" in texts(diagnosis)[0]
    assert "can't prescribe" in texts(medication)[0]
    assert calls == []
