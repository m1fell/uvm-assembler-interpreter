"""Tests for assembly parsing and validation."""

import unittest

from uvm.assembler import assemble_text
from uvm.codec import encode_program
from uvm.isa import AssemblyError, Instruction


class AssemblerTests(unittest.TestCase):
    """Check source syntax and parameter validation."""

    def test_parses_commands_and_comments(self):
        source = "push(54)\nload() # read\nstore()\ngt(689)"
        self.assertEqual(
            assemble_text(source),
            [
                Instruction("push", 54),
                Instruction("load"),
                Instruction("store"),
                Instruction("gt", 689),
            ],
        )

    def test_rejects_invalid_offset(self):
        with self.assertRaises(AssemblyError):
            assemble_text("gt(9000)")

    def test_specification_bytes(self):
        cases = [("push(54)", bytes.fromhex("59 1B 00 00 00")),
                 ("load()", bytes.fromhex("30")),
                 ("store()", bytes.fromhex("48")),
                 ("gt(689)", bytes.fromhex("EF 58 01"))]
        for source, expected in cases:
            with self.subTest(source=source):
                result = encode_program(assemble_text(source))
                self.assertEqual(result, expected)


if __name__ == "__main__":
    unittest.main()
