"""WSGI entry point:  gunicorn wsgi:app"""
from glucocare import create_app

app = create_app()

if __name__ == "__main__":
    import os
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")))
