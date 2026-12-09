{% extends "base.html" %}
{% block body %}
<div class="shell">
  {% include "_header.html" %}
  <progress id="progress" class="progress" max="100" value="0" data-ui-aria="progress"
            aria-label="{{ ui[lang].progress }}"></progress>
  <main id="main" class="chat-wrap" tabindex="-1">
    <section id="chat" class="chat" role="log" aria-live="polite" aria-relevant="additions"
             aria-label="{{ ui[lang].chat_label }}" data-ui-aria="chat_label"></section>
    <noscript><p class="noscript">This chatbot needs JavaScript. / هذا الشات بوت يحتاج تفعيل JavaScript.</p></noscript>
    <div id="options" class="options" role="group" aria-label="{{ ui[lang].options_label }}" data-ui-aria="options_label"></div>
    <form id="form" class="composer" autocomplete="off">
      <input id="input" type="text" dir="auto" maxlength="500" enterkeyhint="send" autocapitalize="off"
             aria-label="{{ ui[lang].message_label }}" data-ui-aria="message_label"
             placeholder="{{ ui[lang].placeholder }}">
      <button type="submit" id="send" class="btn-primary" data-ui="send">{{ ui[lang].send }}</button>
    </form>
  </main>
  {% include "_footer.html" %}
</div>
<script type="application/json" id="ui-data">{{ ui|tojson }}</script>
<script src="{{ url_for('static', filename='app.js') }}" defer></script>
{% endblock %}
