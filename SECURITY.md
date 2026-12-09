[project]
name = "glucocare"
version = "1.0.0"
description = "Bilingual (Arabic/English) diabetes-risk chatbot. Experimental, not a medical device."
requires-python = ">=3.10"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
addopts = "-q"

[tool.ruff]
line-length = 120
target-version = "py310"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "S"]
ignore = ["S101"]            # asserts are fine in tests

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S", "E501"]
"glucocare/i18n.py" = ["E501"]
"glucocare/chatbot.py" = ["E501"]
"glucocare/knowledge_base.py" = ["E501"]
"glucocare/templates/*" = ["E501"]
