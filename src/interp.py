"""Интерпретатор УВМ

Читает бинарный файл, декодирует 3-байтовые команды
(Little-Endian), выполняет load/read/write и сохраняет
дамп памяти в XML.

Размер памяти данных — 256 ячеек (адреса 0..255),
что укладывается в 14-битное поле B и в 8-битное смещение.
"""

import argparse
import sys
from xml.etree import ElementTree as ET
from typing import Optional

""" Коды операций """
OP_LOAD = 175   
OP_READ = 74    
OP_WRITE = 239  
OP_SHR = 55   

MASK_8 = (1 << 8) - 1
MASK_14 = (1 << 14) - 1

CMD_SIZE = 3
MEM_SIZE = 256


class UVM:
    """Модель учебной виртуальной машины"""

    def __init__(self) -> None:
        self.reg = 0
        self.mem = [0] * MEM_SIZE
        self.pc = 0
        self.halted = False

    def load_program(self, code: bytes) -> None:
        """Загружает машинный код в память команд"""
        self.code = code

    def fetch(self) -> Optional[int]:
        """Читает очередную 3-байтовую команду, сдвигает PC"""
        if self.pc + CMD_SIZE > len(self.code):
            return None
        raw = self.code[self.pc:self.pc + CMD_SIZE]
        self.pc += CMD_SIZE
        return int.from_bytes(raw, "little")

    def decode(self, cmd: int) -> dict:
        """Переводит машинную команду в промежуточное представление"""
        op = cmd & MASK_8
        arg = (cmd >> 8) & MASK_14
        return {"op": op, "arg": arg}

    def execute(self, instr: dict) -> None:
        """Выполняет одну команду"""
        op = instr["op"]
        arg = instr["arg"]

        if op == OP_LOAD:
            self.reg = arg
        elif op == OP_READ:
            addr = (self.reg + arg) & MASK_14
            if addr >= MEM_SIZE:
                raise IndexError(f"read out of range: {addr}")
            self.reg = self.mem[addr]
        elif op == OP_WRITE:
            addr = arg & MASK_14
            if addr >= MEM_SIZE:
                raise IndexError(f"write out of range: {addr}")
            self.mem[addr] = self.reg
        elif op == OP_SHR:
            addr = arg & MASK_14
            if addr >= MEM_SIZE:
                raise IndexError(f"shr out of range: {addr}")
            self.reg = self.reg >> self.mem[addr]
        else:
            raise ValueError(f"unknown opcode: {op}")

    def run(self) -> None:
        """Основной цикл интерпретации."""
        while not self.halted:
            raw = self.fetch()
            if raw is None:
                self.halted = True
                break
            instr = self.decode(raw)
            self.execute(instr)

    def dump_xml(self, start: int, end: int, path: str) -> None:
        """Сохраняет дамп памяти [start, end) в XML."""
        root = ET.Element("memory")
        root.set("reg", str(self.reg))
        root.set("pc", str(self.pc))
        root.set("size", str(MEM_SIZE))

        for addr in range(start, end):
            cell = ET.SubElement(root, "cell")
            cell.set("address", str(addr))
            cell.set("value", str(self.mem[addr]))

        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")
        tree.write(path, encoding="utf-8", xml_declaration=True)


def parse_range(text: str) -> tuple[int, int]:
    """Парсит 'start:end' -> (start, end)."""
    try:
        start_s, end_s = text.split(":")
        return int(start_s), int(end_s)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "диапазон должен быть в формате start:end"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ"
    )
    parser.add_argument("binary", help="Путь к .bin-файлу")
    parser.add_argument("dump", help="Путь к XML-файлу дампа")
    parser.add_argument(
        "-r", "--range", dest="range", default=f"0:{MEM_SIZE}",
        help="Диапазон адресов для дампа, формат start:end "
             "(по умолчанию 0:256)"
    )
    args = parser.parse_args()

    try:
        start, end = parse_range(args.range)
    except argparse.ArgumentTypeError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)

    if not (0 <= start <= end <= MEM_SIZE):
        print(
            f"Ошибка: диапазон должен быть в пределах 0..{MEM_SIZE}",
            file=sys.stderr,
        )
        sys.exit(1)

    with open(args.binary, "rb") as f:
        code = f.read()

    vm = UVM()
    vm.load_program(code)
    vm.run()

    vm.dump_xml(start, end, args.dump)
    print(f"Дамп памяти сохранён в '{args.dump}'")
    print(f"Регистр: {vm.reg}, PC: {vm.pc}")


if __name__ == "__main__":
    main()