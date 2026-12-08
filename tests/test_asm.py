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

T_L_F_1 = 0xAF
T_L_F_2 = 0x03ED

T_R_F_1 = 0x4A
T_R_F_2 = 0x85

T_W_F_1 = 0xEF
T_W_F_2 = 0x159

T_S_F_1 = 0x37
T_S_F_2 = 0x382

L = 12
T = [
        0xAF, 0xED, 0x03,
        0x4A, 0x85, 0x00,
        0xEF, 0x59, 0x01,
        0x37, 0x82, 0x03,
    ]
T_1 = [0xAF, 0xED, 0x03]
T_2 = [0x4A, 0x85, 0x00]
T_3 = [0xEF, 0x59, 0x01]
T_4 = [0x37, 0x82, 0x03]
C_1 = 1005
C_2 = 133
C_3 = 345
C_4 = 898

def test_load_fields():
    ir = parse_instruction({"op": "load", "arg": C_1})
    assert ir["fields"][0]["value"] == T_L_F_1
    assert ir["fields"][1]["value"] == T_L_F_2


def test_read_fields():
    ir = parse_instruction({"op": "read", "arg": C_2})
    assert ir["fields"][0]["value"] == T_R_F_1
    assert ir["fields"][1]["value"] == T_R_F_2


def test_write_fields():
    ir = parse_instruction({"op": "write", "arg": C_3})
    assert ir["fields"][0]["value"] == T_W_F_1
    assert ir["fields"][1]["value"] == T_W_F_2


def test_shr_fields():
    ir = parse_instruction({"op": "shr", "arg": C_4})
    assert ir["fields"][0]["value"] == T_S_F_1
    assert ir["fields"][1]["value"] == T_S_F_2


def test_load_bytes():
    ir = parse_instruction({"op": "load", "arg": C_1})
    assert encode_instruction(ir) == bytes(T_1)


def test_read_bytes():
    ir = parse_instruction({"op": "read", "arg": C_2})
    assert encode_instruction(ir) == bytes(T_2)


def test_write_bytes():
    ir = parse_instruction({"op": "write", "arg": C_3})
    assert encode_instruction(ir) == bytes(T_3)


def test_shr_bytes():
    ir = parse_instruction({"op": "shr", "arg": C_4})
    assert encode_instruction(ir) == bytes(T_4)


def test_build_binary_full_program():
    program = [
        {"op": "load", "arg": C_1},
        {"op": "read", "arg": C_2},
        {"op": "write", "arg": C_3},
        {"op": "shr", "arg": C_4},
    ]
    ir = build_intermediate(program)
    binary = build_binary(ir)
    expected = bytes(T)
    assert binary == expected
    assert len(binary) == L

def test_unknown_op():
    with pytest.raises(ValueError):
        parse_instruction({"op": "unknown", "arg": 0})