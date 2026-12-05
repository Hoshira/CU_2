"""Тесты для ассемблера УВМ"""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from asm import (
    build_binary,
    build_intermediate,
    encode_instruction,
    parse_instruction,
)


def test_load_fields():
    ir = parse_instruction({"op": "load", "arg": 1005})
    assert ir["fields"][0]["value"] == 0xAF
    assert ir["fields"][1]["value"] == 0x03ED


def test_read_fields():
    ir = parse_instruction({"op": "read", "arg": 133})
    assert ir["fields"][0]["value"] == 0x4A
    assert ir["fields"][1]["value"] == 0x85


def test_write_fields():
    ir = parse_instruction({"op": "write", "arg": 345})
    assert ir["fields"][0]["value"] == 0xEF
    assert ir["fields"][1]["value"] == 0x159


def test_shr_fields():
    ir = parse_instruction({"op": "shr", "arg": 898})
    assert ir["fields"][0]["value"] == 0x37
    assert ir["fields"][1]["value"] == 0x382


def test_load_bytes():
    ir = parse_instruction({"op": "load", "arg": 1005})
    assert encode_instruction(ir) == bytes([0xAF, 0xED, 0x03])


def test_read_bytes():
    ir = parse_instruction({"op": "read", "arg": 133})
    assert encode_instruction(ir) == bytes([0x4A, 0x85, 0x00])


def test_write_bytes():
    ir = parse_instruction({"op": "write", "arg": 345})
    assert encode_instruction(ir) == bytes([0xEF, 0x59, 0x01])


def test_shr_bytes():
    ir = parse_instruction({"op": "shr", "arg": 898})
    assert encode_instruction(ir) == bytes([0x37, 0x82, 0x03])


def test_build_binary_full_program():
    program = [
        {"op": "load", "arg": 1005},
        {"op": "read", "arg": 133},
        {"op": "write", "arg": 345},
        {"op": "shr", "arg": 898},
    ]
    ir = build_intermediate(program)
    binary = build_binary(ir)
    expected = bytes([
        0xAF, 0xED, 0x03,
        0x4A, 0x85, 0x00,
        0xEF, 0x59, 0x01,
        0x37, 0x82, 0x03,
    ])
    assert binary == expected
    assert len(binary) == 12

def test_unknown_op():
    with pytest.raises(ValueError):
        parse_instruction({"op": "unknown", "arg": 0})