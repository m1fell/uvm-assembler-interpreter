"""Instruction definitions and validation for the variant 3 VM."""

from dataclasses import dataclass

PUSH_OPCODE = 89
LOAD_OPCODE = 48
STORE_OPCODE = 72
GT_OPCODE = 111
PUSH_MIN = 0
PUSH_MAX = (1 << 32) - 1
OFFSET_MIN = 0
OFFSET_MAX = (1 << 13) - 1


@dataclass(frozen=True)
class Instruction:
    """Represent one validated VM instruction and its optional operand."""

    operation: str
    operand: int | None = None


class AssemblyError(ValueError):
    """Report invalid assembly source with its line number."""
