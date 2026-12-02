"""Command-line entry point for assembling VM source programs."""

import argparse
import json
from pathlib import Path

from .assembler import assemble_text


def _fields(instruction) -> dict[str, int]:
    """Convert an instruction into the documented A/B field mapping."""
    from .isa import COMMANDS, NO_ARGUMENT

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
    args.output.write_text(rendered + "\n", encoding="utf-8")
    if args.test:
        print(rendered)
    return 0
