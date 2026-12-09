# Copy to .env. Never commit the real file.
GLUCOCARE_ENV=production
# python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=
# Production sends the session cookie over HTTPS only. For plain-HTTP local testing set 0.
COOKIE_SECURE=1
# Set to 1 when running behind a reverse proxy / load balancer that sets X-Forwarded-For
TRUST_PROXY=0
SESSION_MINUTES=30
RATE_LIMIT_PER_MIN=60
RATE_LIMIT_START_PER_MIN=20
LOG_LEVEL=INFO
# Optional: enables LLM answers to free-text questions (only after the user consents)
# ANTHROPIC_API_KEY=
# ANTHROPIC_MODEL=claude-sonnet-5-5
