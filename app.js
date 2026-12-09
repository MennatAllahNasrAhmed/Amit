{% extends "base.html" %}
{% block title %}{{ ui[lang].privacy }} | GlucoCare{% endblock %}
{% block body %}
<div class="shell doc">
  {% include "_header.html" %}
  <main id="main" class="doc-body" tabindex="-1">
  {% if lang == 'ar' %}
    <h1>سياسة الخصوصية</h1>
    <p class="lead">GlucoCare مشروع تجريبي. صُمّم بمبدأ <strong>أقل قدر من البيانات</strong>: بنحتاج إجاباتك بس عشان نحسب التقدير، ومبنخزنهاش.</p>
    <h2>إيه اللي بنجمعه؟</h2>
    <ul>
      <li>إجاباتك أثناء المحادثة: السن، النوع، الطول، الوزن، ضغط الدم، النشاط، التدخين، التاريخ العائلي، الحمل (للإناث)، الأعراض، وتحاليل السكر لو دخلتها.</li>
      <li>تفضيل اللغة (عربي/إنجليزي).</li>
    </ul>
    <h2>بنستخدمها في إيه؟</h2>
    <p>لحساب تقدير الخطر في نفس الجلسة وعرض النصايح. مفيش قاعدة بيانات، ومفيش تحليلات (analytics)، ومفيش إعلانات أو متتبّعات خارجية، ومفيش خطوط أو مكتبات بتتحمّل من مواقع تانية.</p>
    <h2>الكوكيز</h2>
    <ul>
      <li><code>gc_session</code>: بتحمل حالة المحادثة <strong>مشفّرة وموقّعة</strong>، فالمتصفح مش بيقدر يقراها أو يعدّلها. بتنتهي بعد {{ minutes }} دقيقة من عدم النشاط. HttpOnly.</li>
      <li><code>gc_lang</code>: تفضيل اللغة فقط، لمدة سنة، ومفيهاش بيانات شخصية.</li>
    </ul>
    <h2>سجلات السيرفر</h2>
    <p>بنسجّل بس نوع الطلب والمسار وكود الاستجابة والزمن ورقم عشوائي للطلب. <strong>مبنسجّلش</strong> محتوى رسايلك ولا إجاباتك. ممكن مزوّد الاستضافة يسجّل بيانات شبكة (زي عنوان IP) في سجلاته الخاصة.</p>
    <h2>المساعد الذكي (اختياري)</h2>
    {% if llm_enabled %}
    <p>المساعد الذكي <strong>مفعّل</strong> في النسخة دي. بعد موافقتك، الأسئلة الحرة اللي بتكتبها (مش إجابات الأسئلة الصحية) بتتبعت لمزوّد النموذج (Anthropic) عشان يرد عليك. متكتبش اسمك أو بيانات تعريفية في الأسئلة دي.</p>
    {% else %}
    <p>المساعد الذكي <strong>غير مفعّل</strong> في النسخة دي، والردود على الأسئلة العامة بتيجي من أسئلة وأجوبة جاهزة. ولو فعّله مسؤول النظام، هيتبعت له نص السؤال الحر بس وبعد موافقتك.</p>
    {% endif %}
    <h2>تحكمك في بياناتك</h2>
    <ul>
      <li>زرار <strong>ابدأ من جديد</strong> بيمسح إجاباتك فوراً.</li>
      <li>قفل المتصفح أو انتظار {{ minutes }} دقيقة بينهوا الجلسة، وتقدر تمسح الكوكيز في أي وقت.</li>
      <li>مفيش حاجة تتحذف من السيرفر لأنه مش محتفظ بحاجة.</li>
    </ul>
    <p class="muted">لو هتستخدم النظام مع مستخدمين حقيقيين، لازم مراجعة قانونية حسب بلدك (زي قانون حماية البيانات الشخصية المصري رقم 151 لسنة 2020 أو GDPR)، لأن الصفحة دي مش استشارة قانونية.</p>
  {% else %}
    <h1>Privacy notice</h1>
    <p class="lead">GlucoCare is an experimental project built around <strong>data minimisation</strong>: we need your answers only to compute the estimate, and we don't store them.</p>
    <h2>What we collect</h2>
    <ul>
      <li>Your answers during the chat: age, sex, height, weight, blood pressure, activity, smoking, family history, pregnancy (if applicable), symptoms, and blood sugar results if you enter them.</li>
      <li>Your language preference (Arabic/English).</li>
    </ul>
    <h2>What we use it for</h2>
    <p>Only to compute the risk estimate within the same session and show tips. There is no database, no analytics, no ads or third-party trackers, and no fonts or libraries loaded from other sites.</p>
    <h2>Cookies</h2>
    <ul>
      <li><code>gc_session</code>: carries the conversation state, <strong>encrypted and signed</strong>, so your browser cannot read or alter it. It expires after {{ minutes }} minutes of inactivity. HttpOnly.</li>
      <li><code>gc_lang</code>: language preference only, kept for a year, no personal data.</li>
    </ul>
    <h2>Server logs</h2>
    <p>We log only the request method, path, status code, duration and a random request ID. We <strong>do not</strong> log your messages or answers. Your hosting provider may keep its own network logs (for example IP addresses).</p>
    <h2>Optional AI assistant</h2>
    {% if llm_enabled %}
    <p>The AI assistant is <strong>enabled</strong> in this deployment. After you consent, free-text questions you type (not your health answers) are sent to the model provider (Anthropic) to generate a reply. Don't include your name or other identifying details in those questions.</p>
    {% else %}
    <p>The AI assistant is <strong>not enabled</strong> in this deployment; general questions are answered from a built-in FAQ. If an administrator enables it, only the free-text question is sent, and only after your consent.</p>
    {% endif %}
    <h2>Your control</h2>
    <ul>
      <li><strong>Start over</strong> erases your answers immediately.</li>
      <li>Closing the browser or waiting {{ minutes }} minutes ends the session; you can clear cookies at any time.</li>
      <li>Nothing needs deleting on the server because nothing is retained there.</li>
    </ul>
    <p class="muted">If you operate this with real users you need a legal review for your jurisdiction (for example Egypt's Personal Data Protection Law No. 151 of 2020, or GDPR). This page is not legal advice.</p>
  {% endif %}
  </main>
  {% include "_footer.html" %}
</div>
{% endblock %}
