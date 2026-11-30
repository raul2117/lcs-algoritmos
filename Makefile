PYTHON ?= python3

.PHONY: all test experimentos demo limpiar

# "make" ejecuta los tests y después los experimentos
all: test experimentos

test:
	$(PYTHON) tests.py

experimentos:
	$(PYTHON) experimentos.py

demo:
	$(PYTHON) lcs.py ABCBDAB BDCABA

limpiar:
	rm -rf resultados __pycache__
