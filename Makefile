.PHONY: install test run run-interp clean

install:
	python -m pip install -r requirements.txt

test:
	python -m pytest tests/ -v

run:
	python src/asm.py examples/uvm-input.yaml out.bin --test

run-interp:
	python src/interp.py out.bin dump.xml -r 0:32

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ \
	       .pytest_cache out.bin dump.xml