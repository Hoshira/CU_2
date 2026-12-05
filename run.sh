#!/usr/bin/env bash
set -e
python -m pip install -r requirements.txt
python src/asm.py examples/uvm_input.yaml out.yaml --test