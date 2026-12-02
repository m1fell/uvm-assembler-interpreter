"""Execute the stack VM and write selected data memory as CSV."""

import argparse
import csv
from pathlib import Path

from .codec import decode_field
from .isa import (
    AssemblyError,
    GT_OPCODE,
    LOAD_OPCODE,
    PUSH_OPCODE,
    STORE_OPCODE,
)

MEMORY_SIZE = 65536
CSV_ENCODING = "utf-8"


class Machine:
    """Hold separated instruction and data memory plus the VM stack."""

    def __init__(self, code: bytes):
        """Initialize a machine with immutable program bytes and empty data."""
        self.code = code
        self.memory = [0] * MEMORY_SIZE
        self.stack: list[int] = []

    def _pop(self) -> int:
        """Pop one stack value or report malformed program behavior."""
        if not self.stack:
            raise AssemblyError("Стек пуст: невозможно выполнить команду.")
        return self.stack.pop()

    def _check_address(self, address: int) -> None:
        """Ensure an address belongs to the data memory range."""
        if not 0 <= address < len(self.memory):
            raise AssemblyError(f"Адрес памяти вне диапазона: {address}.")

    def _execute_base(self, opcode: int, operand: int | None) -> None:
        """Execute constant, memory read, or memory write instructions."""
        if opcode == PUSH_OPCODE:
            self.stack.append(operand)
        elif opcode == LOAD_OPCODE:
            address = self._pop()
            self._check_address(address)
            self.stack.append(self.memory[address])
        elif opcode == STORE_OPCODE:
            address = self._pop()
            value = self._pop()
            self._check_address(address)
            self.memory[address] = value
        elif opcode == GT_OPCODE:
            self._execute_greater_than(operand)

    def _execute_greater_than(self, offset: int | None) -> None:
        """Compare memory at popped address plus offset with next stack item."""
        address = self._pop() + offset
        self._check_address(address)
        first = self.memory[address]
        second = self._pop()
        self.stack.append(int(first > second))

    def run(self) -> list[int]:
        """Decode and execute all instructions, returning final data memory."""
        pc = 0
        widths = {PUSH_OPCODE: 5, LOAD_OPCODE: 1, STORE_OPCODE: 1,
                  GT_OPCODE: 3}
        while pc < len(self.code):
            opcode = self.code[pc] & 0x7F
            if opcode not in widths:
                raise AssemblyError(f"Неизвестная команда: {opcode}.")
            width = widths[opcode]
            packed = decode_field(self.code, pc, width)
            operand = packed >> 7 if width > 1 else None
            self._execute_base(opcode, operand)
            pc += width
        return self.memory


def write_dump(memory: list[int], path: Path, start: int, end: int) -> None:
    """Write an inclusive address interval to a two-column CSV file."""
    if not 0 <= start <= end < len(memory):
        raise AssemblyError("Неверный диапазон адресов дампа.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding=CSV_ENCODING) as stream:
        writer = csv.writer(stream)
        writer.writerow(("address", "value"))
        writer.writerows((address, memory[address])
                         for address in range(start, end + 1))


def main() -> int:
    """Run a binary program and save the requested memory range."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("binary", type=Path, help="Файл машинного кода")
    parser.add_argument("dump", type=Path, help="Выходной CSV дамп")
    parser.add_argument("start", type=int, help="Первый адрес дампа")
    parser.add_argument("end", type=int, help="Последний адрес дампа")
    args = parser.parse_args()
    machine = Machine(args.binary.read_bytes())
    write_dump(machine.run(), args.dump, args.start, args.end)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
