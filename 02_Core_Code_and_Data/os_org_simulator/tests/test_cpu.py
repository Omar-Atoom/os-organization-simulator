import unittest

from core.cpu import CPU, PRESET_PROGRAMS


class TestCPU(unittest.TestCase):
    def test_sum_preset_executes_to_halt(self) -> None:
        cpu = CPU()
        cpu.load_program(PRESET_PROGRAMS["Sum 1..5 (CPU Basics)"])
        steps = 0
        while cpu.flags["HALT"] == 0 and steps < 100:
            cpu.step()
            steps += 1
        self.assertEqual(cpu.flags["HALT"], 1)
        self.assertEqual(cpu.registers["R0"], 15)
        self.assertEqual(cpu.ram[20], 15)
        self.assertEqual(cpu.registers["R1"], 0)

    def test_load_store_add_sub_flags(self) -> None:
        prog = (
            "#DATA 5=12\n"
            "LOAD R0, [5]\n"
            "SUB R0, 12\n"
            "JZ IS_ZERO\n"
            "MOV R2, 99\n"
            "IS_ZERO: MOV R2, 42\n"
            "STORE R2, [6]\n"
            "HALT\n"
        )
        cpu = CPU()
        cpu.load_program(prog)
        for _ in range(20):
            if cpu.flags["HALT"]:
                break
            cpu.step()
        self.assertEqual(cpu.flags["HALT"], 1)
        self.assertEqual(cpu.registers["R2"], 42)
        self.assertEqual(cpu.ram[6], 42)

    def test_invalid_instruction_raises(self) -> None:
        cpu = CPU()
        with self.assertRaises(ValueError):
            cpu.load_program("FOOBAR R0, 1")
        with self.assertRaises(ValueError):
            cpu.load_program("LOAD R0, [999]")
        with self.assertRaises(ValueError):
            cpu.load_program("#DATA 999=10\nHALT")

    def test_jz_not_taken_jmp_nop_and_negative_flag(self) -> None:
        prog = (
            "MOV R0, 2\n"
            "SUB R0, 5\n"
            "JZ SKIP\n"
            "NOP\n"
            "JMP FINISH\n"
            "SKIP: MOV R1, 99\n"
            "FINISH: HALT\n"
        )
        cpu = CPU()
        cpu.load_program(prog)
        for _ in range(15):
            if cpu.flags["HALT"]:
                break
            cpu.step()
        self.assertEqual(cpu.flags["HALT"], 1)
        self.assertEqual(cpu.flags["Z"], 0)
        self.assertEqual(cpu.flags["N"], 1)
        self.assertEqual(cpu.registers["R0"], -3)
        self.assertEqual(cpu.registers["R1"], 0)


if __name__ == "__main__":
    unittest.main()
