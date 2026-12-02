"""Tests for stack operations and data memory."""

import unittest

from uvm.assembler import assemble_text
from uvm.codec import encode_program
from uvm.interpreter import Machine


class InterpreterTests(unittest.TestCase):
    """Check that basic instructions can copy values through memory."""

    def test_store_then_load(self):
        source = "push(54)\npush(101)\nstore()\npush(101)\nload()"
        machine = Machine(encode_program(assemble_text(source)))
        machine.run()
        self.assertEqual(machine.stack, [54])
        self.assertEqual(machine.memory[101], 54)


if __name__ == "__main__":
    unittest.main()
