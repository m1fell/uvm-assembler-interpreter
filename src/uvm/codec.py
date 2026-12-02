"""Encode and decode the little-endian variable-width VM instructions."""

from .assembler import COMMANDS, NO_ARGUMENT
from .isa import AssemblyError, Instruction

BYTE_ORDER = "little"
PUSH_BYTES = 5
LOAD_BYTES = 1
STORE_BYTES = 1
GT_BYTES = 3
OPCODE_BITS = 7


def encode_instruction(instruction: Instruction) -> bytes:
    """Encode one instruction using the field widths from variant 3."""
    if instruction.operation in NO_ARGUMENT:
        opcode = NO_ARGUMENT[instruction.operation]
        size = LOAD_BYTES if instruction.operation == "load" else STORE_BYTES
        value = opcode
    else:
        opcode, _, _ = COMMANDS[instruction.operation]
        size = PUSH_BYTES if instruction.operation == "push" else GT_BYTES
        value = (instruction.operand << OPCODE_BITS) | opcode
    return value.to_bytes(size, BYTE_ORDER)


def encode_program(program: list[Instruction]) -> bytes:
    """Join the encoded bytes for every instruction in a program."""
    return b"".join(encode_instruction(item) for item in program)


def decode_field(
    data: bytes,
    offset: int,
    size: int,
) -> int:
    """Read an unsigned little-endian field or report truncation."""
    end = offset + size
    if end > len(data):
        raise AssemblyError("Файл заканчивается внутри команды.")
    return int.from_bytes(data[offset:end], BYTE_ORDER)
