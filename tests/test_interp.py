"""Тесты интерпретатора УВМ"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from asm import build_binary, build_intermediate
from interp import UVM, MEM_SIZE 


def run(program: list) -> UVM:
    vm = UVM()
    vm.load_program(build_binary(build_intermediate(program)))
    vm.run()
    return vm


def test_load_const():
    vm = run([{"op": "load", "arg": 1234}])
    assert vm.reg == 1234


def test_write_then_read():
    vm = run([
        {"op": "load", "arg": 555},
        {"op": "write", "arg": 10},
        {"op": "load", "arg": 0},
        {"op": "read", "arg": 10},
    ])
    assert vm.mem[10] == 555
    assert vm.reg == 555


def test_read_with_offset():
    vm = run([
        {"op": "load", "arg": 77},
        {"op": "write", "arg": 5},
        {"op": "load", "arg": 3},   
        {"op": "read", "arg": 2},   
    ])
    assert vm.reg == 77


def test_copy_array():
    src = [10, 11, 12]
    dst = [20, 21, 22]
    values = [111, 222, 333]

    program = []
    for addr, v in zip(src, values):
        program += [
            {"op": "load", "arg": v},
            {"op": "write", "arg": addr},
        ]
    for s, d in zip(src, dst):
        program += [
            {"op": "load", "arg": s},
            {"op": "read", "arg": 0},
            {"op": "write", "arg": d},
        ]

    vm = run(program)
    for d, v in zip(dst, values):
        assert vm.mem[d] == v


def test_unknown_opcode():
    vm = UVM()
    vm.load_program(bytes([0xFF, 0x00, 0x00]))
    with pytest.raises(ValueError):
        vm.run()


def test_memory_out_of_range():
    vm = UVM()
    vm.load_program(build_binary(build_intermediate([
        {"op": "load", "arg": 255},
        {"op": "read", "arg": 10}, 
    ])))
    with pytest.raises(IndexError):
        vm.run()


def test_dump_xml(tmp_path):
    vm = run([
        {"op": "load", "arg": 42},
        {"op": "write", "arg": 7},
    ])
    path = tmp_path / "dump.xml"
    vm.dump_xml(0, 10, str(path))
    text = path.read_text(encoding="utf-8")
    assert "<memory" in text
    assert 'address="7"' in text
    assert 'value="42"' in text


def test_shr_alu():
    """Тест АЛУ: побитовый сдвиг вправо с сохранением в память"""
    vm = run([
        {"op": "load", "arg": 4},
        {"op": "write", "arg": 10},
        {"op": "load", "arg": 256},
        {"op": "shr", "arg": 10},
        {"op": "write", "arg": 20},
    ])
    
    """Проверяем, что в регистре 16 и в памяти тоже 16"""
    assert vm.reg == 16
    assert vm.mem[20] == 16

def test_shr_zero():
    """Тест АЛУ: сдвиг на 0 не меняет число"""
    vm = run([
        {"op": "load", "arg": 0},
        {"op": "write", "arg": 10},
        {"op": "load", "arg": 1234},
        {"op": "shr", "arg": 10},
    ])
    assert vm.reg == 1234