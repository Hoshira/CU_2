"""Ассемблер УВМ — Этап 1.

Разбор текстового представления (YAML) и трансляция
в промежуточное представление.
"""

import argparse
import sys
import yaml

# Коды операций (Вариант 27)
OP_LOAD = 175   # 0xAF
OP_READ = 74    # 0x4A
OP_WRITE = 239  # 0xEF
OP_SHR = 55     # 0x37

MASK_8 = (1 << 8) - 1
MASK_14 = (1 << 14) - 1


def parse_instruction(cmd: dict) -> dict:
    """Преобразует одну команду YAML в промежуточное представление."""
    op = cmd.get("op")
    arg = int(cmd.get("arg", 0))

    instruction = {
        "op_name": op,
        "arg": arg,
        "op_code": None,
        "fields": [],
    }

    if op == "load":
        instruction["op_code"] = OP_LOAD
        instruction["fields"] = [
            {"name": "A", "value": OP_LOAD, "shift": 0,
             "mask": MASK_8},
            {"name": "B", "value": arg & MASK_14, "shift": 8,
             "mask": MASK_14},
        ]
    elif op == "read":
        instruction["op_code"] = OP_READ
        instruction["fields"] = [
            {"name": "A", "value": OP_READ, "shift": 0,
             "mask": MASK_8},
            {"name": "B", "value": arg & MASK_8, "shift": 8,
             "mask": MASK_8},
        ]
    elif op == "write":
        instruction["op_code"] = OP_WRITE
        instruction["fields"] = [
            {"name": "A", "value": OP_WRITE, "shift": 0,
             "mask": MASK_8},
            {"name": "B", "value": arg & MASK_14, "shift": 8,
             "mask": MASK_14},
        ]
    elif op == "shr":
        instruction["op_code"] = OP_SHR
        instruction["fields"] = [
            {"name": "A", "value": OP_SHR, "shift": 0,
             "mask": MASK_8},
            {"name": "B", "value": arg & MASK_14, "shift": 8,
             "mask": MASK_14},
        ]
    else:
        raise ValueError(f"Неизвестная операция: {op}")

    return instruction


def build_intermediate(raw_program: list) -> list:
    """Транслирует всю программу в промежуточное представление."""
    return [parse_instruction(cmd) for cmd in raw_program]


def print_intermediate(ir: list) -> None:
    """Выводит промежуточное представление в читаемом виде."""
    print("=" * 60)
    print("ПРОМЕЖУТОЧНОЕ ПРЕДСТАВЛЕНИЕ ПРОГРАММЫ")
    print("=" * 60)
    for i, instr in enumerate(ir):
        print(
            f"[{i}] op={instr['op_name']}  "
            f"op_code={instr['op_code']}  arg={instr['arg']}"
        )
        for f in instr["fields"]:
            print(
                f"     Поле {f['name']}: value={f['value']} "
                f"(hex={hex(f['value'])}) shift={f['shift']} "
                f"mask={hex(f['mask'])}"
            )
        print("-" * 60)


def run_tests() -> bool:
    """Тесты из спецификации"""
    test_cases = [
        ("load", 1005, {"A": 0xAF, "B": 0x03ED}),
        ("read", 133, {"A": 0x4A, "B": 0x85}),
        ("write", 345, {"A": 0xEF, "B": 0x159}),
        ("shr", 898, {"A": 0x37, "B": 0x382}),
    ]

    print("=" * 60)
    print("ЗАПУСК ТЕСТОВ")
    print("=" * 60)

    all_ok = True
    for op, arg, expected in test_cases:
        ir = parse_instruction({"op": op, "arg": arg})
        actual = {f["name"]: f["value"] for f in ir["fields"]}
        ok = actual == expected
        status = "OK" if ok else "FAIL"
        print(f"[{status}] {op} {arg}: "
              f"ожидалось {expected}, получено {actual}")
        all_ok &= ok

    print("=" * 60)
    print("РЕЗУЛЬТАТ:",
          "ВСЕ ТЕСТЫ ПРОЙДЕНЫ" if all_ok else "ЕСТЬ ОШИБКИ")
    print("=" * 60)
    return all_ok


def main() -> None:
    """Точка входа CLI."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ — Этап 1"
    )
    parser.add_argument(
        "input", help="Путь к исходному YAML-файлу"
    )
    parser.add_argument(
        "output", help="Путь к выходному файлу"
    )
    parser.add_argument(
        "--test", action="store_true", help="Режим тестирования"
    )
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        print(
            f"Ошибка: файл '{args.input}' не найден.",
            file=sys.stderr,
        )
        sys.exit(1)

    raw_program = data.get("program") if isinstance(data, dict) else None
    if not raw_program:
        print("Ошибка: нет ключа 'program'.", file=sys.stderr)
        sys.exit(1)

    try:
        ir = build_intermediate(raw_program)
    except ValueError as e:
        print(f"Ошибка трансляции: {e}", file=sys.stderr)
        sys.exit(1)

    if args.test:
        print_intermediate(ir)
        if not run_tests():
            sys.exit(1)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            yaml.dump(ir, f, allow_unicode=True, sort_keys=False)
        print(f"Сохранено в '{args.output}'.")


if __name__ == "__main__":
    main()