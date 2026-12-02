"""Parse the readable algebraic assembly language into instructions."""

import re

from .isa import (
    GT_OPCODE,
    LOAD_OPCODE,
    OFFSET_MAX,
    OFFSET_MIN,
    PUSH_OPCODE,
    PUSH_MAX,
    PUSH_MIN,
    STORE_OPCODE,
    Instruction,
    AssemblyError,
)

COMMANDS = {
    "push": (PUSH_OPCODE, PUSH_MIN, PUSH_MAX),
    "gt": (GT_OPCODE, OFFSET_MIN, OFFSET_MAX),
}
NO_ARGUMENT = {"load": LOAD_OPCODE, "store": STORE_OPCODE}
COMMAND_PATTERN = re.compile(r"([a-z]+)\((\d*)\)")


def parse_line(line: str, number: int) -> Instruction | None:
    """Parse one source line, ignoring blank lines and comments."""
    source = line.split("#", 1)[0].strip().lower()
    if not source:
        return None
    match = COMMAND_PATTERN.fullmatch(source)
    if match is None:
        raise AssemblyError(f"Строка {number}: неверный синтаксис.")
    name, raw_value = match.groups()
    if name in NO_ARGUMENT and not raw_value:
        return Instruction(name)
    if name not in COMMANDS or not raw_value:
        raise AssemblyError(f"Строка {number}: неизвестная команда/аргумент.")
    _, minimum, maximum = COMMANDS[name]
    value = int(raw_value)
    if not minimum <= value <= maximum:
        raise AssemblyError(f"Строка {number}: аргумент вне диапазона.")
    return Instruction(name, value)


def assemble_text(source: str) -> list[Instruction]:
    """Translate assembly source into validated instruction objects."""
    program = []
    for number, line in enumerate(source.splitlines(), start=1):
        instruction = parse_line(line, number)
        if instruction is not None:
            program.append(instruction)
    return program
