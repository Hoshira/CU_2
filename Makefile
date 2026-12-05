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
test-vectors:
	python src/asm.py examples/vector_shift_1.yaml v1.bin
	python src/interp.py v1.bin v1.xml -r 10:28
	python src/asm.py examples/vector_shift_2.yaml v2.bin
	python src/interp.py v2.bin v2.xml -r 10:28
	python src/asm.py examples/vector_shift_3.yaml v3.bin
	python src/interp.py v3.bin v3.xml -r 10:28