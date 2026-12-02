"""Tests for stack operations and data memory."""

import unittest

from uvm.assembler import assemble_text
from uvm.codec import encode_program
from uvm.interpreter import Machine
from pathlib import Path


class InterpreterTests(unittest.TestCase):
    """Check that basic instructions can copy values through memory."""

    def test_store_then_load(self):
        source = "push(54)\npush(101)\nstore()\npush(101)\nload()"
        machine = Machine(encode_program(assemble_text(source)))
        machine.run()
        self.assertEqual(machine.stack, [54])
        self.assertEqual(machine.memory[101], 54)

    def test_greater_than_reads_memory_by_stack_address(self):
        source = "push(150)\npush(100)\nstore()\npush(92)\npush(0)\ngt(100)"
        machine = Machine(encode_program(assemble_text(source)))
        machine.run()
        self.assertEqual(machine.stack, [1])

    def test_vector_task_matches_expected_memory(self):
        source_path = Path("examples/vector_gt.asm")
        source = source_path.read_text(encoding="utf-8")
        machine = Machine(encode_program(assemble_text(source)))
        memory = machine.run()
        self.assertEqual(memory[200:206], [0, 0, 1, 0, 1, 0])


if __name__ == "__main__":
    unittest.main()
