"""Тесты для ассемблера УВМ"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from asm import parse_instruction  # noqa: E402


def test_load():
    ir = parse_instruction({"op": "load", "arg": 1005})
    assert ir["fields"][0]["value"] == 0xAF
    assert ir["fields"][1]["value"] == 0x03ED


def test_read():
    ir = parse_instruction({"op": "read", "arg": 133})
    assert ir["fields"][0]["value"] == 0x4A
    assert ir["fields"][1]["value"] == 0x85


def test_write():
    ir = parse_instruction({"op": "write", "arg": 345})
    assert ir["fields"][0]["value"] == 0xEF
    assert ir["fields"][1]["value"] == 0x159


def test_shr():
    ir = parse_instruction({"op": "shr", "arg": 898})
    assert ir["fields"][0]["value"] == 0x37
    assert ir["fields"][1]["value"] == 0x382


def test_unknown_op():
    import pytest
    with pytest.raises(ValueError):
        parse_instruction({"op": "unknown", "arg": 0})