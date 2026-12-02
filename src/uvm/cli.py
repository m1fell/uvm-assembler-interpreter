"""Command-line entry point for assembling VM source programs."""

import argparse
import json
from pathlib import Path

from .assembler import COMMANDS, NO_ARGUMENT, assemble_text
from .codec import encode_program


def _fields(instruction) -> dict[str, int]:
    """Convert an instruction into the documented A/B field mapping."""
    if instruction.operation in NO_ARGUMENT:
        return {"A": NO_ARGUMENT[instruction.operation]}
    opcode = COMMANDS[instruction.operation][0]
    return {"A": opcode, "B": instruction.operand}


def main() -> int:
    """Read assembly source and save its intermediate representation."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 3")
    parser.add_argument("source", type=Path, help="Исходная программа")
    parser.add_argument("output", type=Path, help="Файл результата")
    parser.add_argument("--test", action="store_true", help="Показать поля")
    args = parser.parse_args()
    program = assemble_text(args.source.read_text(encoding="utf-8"))
    fields = [_fields(instruction) for instruction in program]
    rendered = json.dumps(fields, ensure_ascii=False, indent=2)
    machine_code = encode_program(program)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(machine_code)
    print(f"Размер двоичного файла: {len(machine_code)} байт")
    if args.test:
        print(rendered)
        print(" ".join(f"0x{byte:02X}" for byte in machine_code))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
