<!doctype html>
<html lang="{{ lang }}" dir="{{ 'rtl' if lang == 'ar' else 'ltr' }}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="color-scheme" content="light dark">
  <meta name="description" content="{{ ui[lang].tagline }}">
  <meta name="theme-color" content="#0a6a62">
  <title>{% block title %}{{ ui[lang].title }}{% endblock %}</title>
  <link rel="icon" href="{{ url_for('static', filename='favicon.svg') }}" type="image/svg+xml">
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body class="page-{{ page }}">
  <a class="skip" href="#main" data-ui="skip">{{ ui[lang].skip }}</a>
  {% block body %}{% endblock %}
</body>
</html>
