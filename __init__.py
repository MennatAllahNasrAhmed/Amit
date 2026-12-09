.PHONY: install train run test lint ui-test check
install:        ; pip install -r requirements-dev.txt
train:          ; python train_model.py
run:            ; python wsgi.py
test:           ; python -m pytest
lint:           ; ruff check .
ui-test:        ; cd tests/ui && npm install --silent && npm test   # needs the app running on :8124 (see README)
check: lint test
