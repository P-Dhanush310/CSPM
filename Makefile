run:
	uvicorn Backend.main:app --reload

test:
	python3 -m unittest discover -s Backend/tests

compile:
	python3 -m py_compile Backend/__init__.py Backend/config.py Backend/main.py Backend/routers/*.py Backend/services/*.py Backend/utils/*.py Backend/opa/opa_runner.py Backend/tools/prowler_runner.py Backend/tests/*.py
