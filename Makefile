.PHONY: install test run clean

install:
	python -m pip install -r requirements.txt

test:
	python -m pytest tests/ -v

run:
	python src/asm.py examples/uvm-input.yaml out.yaml --test

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ .pytest_cache out.yaml