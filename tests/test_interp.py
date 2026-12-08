"""Тесты интерпретатора УВМ"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from asm import build_binary, build_intermediate
from interp import UVM, MEM_SIZE 

T_W_T_R_1 = 555
T_W_T_R_2 = 10
T_W_T_R_3 = 0
T_W_T_R_4 = 10

T_R_W_O_1 = 77
T_R_W_O_2 = 5
T_R_W_O_3 = 3
T_R_W_O_4 = 2

T_C_A_1 = 10
T_C_A_2 = 11
T_C_A_3 = 12
T_C_A_4 = 20
T_C_A_5 = 21
T_C_A_6 = 22
T_C_A_7 = 111
T_C_A_8 = 222
T_C_A_9 = 333
T_C_A_10 = 0

T_M_O_O_R_1 = 255
T_M_O_O_R_2 = 10

T_D_X_1 = 42
T_D_X_2 = 7

T_S_A_1 = 4
T_S_A_2 = 10
T_S_A_3 = 256
T_S_A_4 = 10
T_S_A_5 = 20
T_S_A_6 = 16

T_S_Z_1 = 0
T_S_Z_2 = 10
T_S_Z_3 = 1234

T_L_C = 1234

def run(program: list) -> UVM:
    vm = UVM()
    vm.load_program(build_binary(build_intermediate(program)))
    vm.run()
    return vm


def test_load_const():
    vm = run([{"op": "load", "arg": T_L_C}])
    assert vm.reg == T_L_C


def test_write_then_read():
    vm = run([
        {"op": "load", "arg": T_W_T_R_1},
        {"op": "write", "arg": T_W_T_R_2},
        {"op": "load", "arg": T_W_T_R_3},
        {"op": "read", "arg": T_W_T_R_4},
    ])
    assert vm.mem[10] == T_W_T_R_1
    assert vm.reg == T_W_T_R_1


def test_read_with_offset():
    vm = run([
        {"op": "load", "arg": T_R_W_O_1},
        {"op": "write", "arg": T_R_W_O_2},
        {"op": "load", "arg": T_R_W_O_3},
        {"op": "read", "arg": T_R_W_O_4},
    ])
    assert vm.reg == T_R_W_O_1


def test_copy_array():
    src = [T_C_A_1, T_C_A_2, T_C_A_3]
    dst = [T_C_A_4, T_C_A_5, T_C_A_6]
    values = [T_C_A_7, T_C_A_8, T_C_A_9]

    program = []
    for addr, v in zip(src, values):
        program += [
            {"op": "load", "arg": v},
            {"op": "write", "arg": addr},
        ]
    for s, d in zip(src, dst):
        program += [
            {"op": "load", "arg": s},
            {"op": "read", "arg": T_C_A_10},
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
        {"op": "load", "arg": T_M_O_O_R_1},
        {"op": "read", "arg": T_M_O_O_R_2}, 
    ])))
    with pytest.raises(IndexError):
        vm.run()


def test_dump_xml(tmp_path):
    vm = run([
        {"op": "load", "arg": T_D_X_1},
        {"op": "write", "arg": T_D_X_2},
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
        {"op": "load", "arg": T_S_A_1},
        {"op": "write", "arg": T_S_A_2},
        {"op": "load", "arg": T_S_A_3},
        {"op": "shr", "arg": T_S_A_4},
        {"op": "write", "arg": T_S_A_5},
    ])
    assert vm.reg == T_S_A_6
    assert vm.mem[T_S_A_5] == T_S_A_6

def test_shr_zero():
    """Тест АЛУ: сдвиг на 0 не меняет число"""
    vm = run([
        {"op": "load", "arg": T_S_Z_1},
        {"op": "write", "arg": T_S_Z_2},
        {"op": "load", "arg": T_S_Z_3},
        {"op": "shr", "arg": T_S_Z_2},
    ])
    assert vm.reg == T_S_Z_3