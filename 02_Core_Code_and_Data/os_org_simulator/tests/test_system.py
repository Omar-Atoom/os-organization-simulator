import unittest

from core.system import ComputerSystem


class TestComputerSystem(unittest.TestCase):
    def test_integrated_cpu_cache_and_interrupt_flow(self) -> None:
        sys_sim = ComputerSystem(cache_capacity=4, cache_policy="LRU")
        sys_sim.load_preset("Interrupts & Priority Loop")

        # Run a few cycles, trigger a Keyboard IRQ mid-execution, observe INTERRUPT -> IRET -> HALT
        for _ in range(5):
            sys_sim.step()
        pc_before_irq = sys_sim.cpu.pc

        sys_sim.trigger_interrupt("Keyboard")
        rep_irq = sys_sim.step()
        self.assertEqual(rep_irq.phase, "INTERRUPT")
        self.assertIn("io_irq", rep_irq.active_paths)
        self.assertEqual(len(sys_sim.interrupts.stack), 1)

        rep_iret = sys_sim.step()
        self.assertEqual(rep_iret.phase, "IRET")
        self.assertEqual(sys_sim.cpu.pc, pc_before_irq)
        self.assertEqual(len(sys_sim.interrupts.stack), 0)

        # Finish program cleanly
        guard = 0
        while not sys_sim.last_report.halted and guard < 200:
            sys_sim.step()
            guard += 1
        self.assertTrue(sys_sim.last_report.halted)
        self.assertEqual(sys_sim.cpu.registers["R0"], 20)
        self.assertEqual(sys_sim.cpu.ram[25], 20)
        self.assertGreater(sys_sim.cache.hits, 0)

    def test_locality_preset_high_hit_ratio(self) -> None:
        sys_sim = ComputerSystem(cache_capacity=4, cache_policy="LRU")
        sys_sim.load_preset("Cache Locality Loop (High Hit Ratio)")
        guard = 0
        while not sys_sim.last_report.halted and guard < 300:
            sys_sim.step()
            guard += 1
        self.assertTrue(sys_sim.last_report.halted)
        self.assertEqual(sys_sim.cpu.ram[20], 210)
        self.assertGreater(sys_sim.cache.hit_ratio, 75.0)

    def test_dual_mode_bit_transitions_user_kernel(self) -> None:
        sys_sim = ComputerSystem(cache_capacity=4, cache_policy="LRU")
        self.assertEqual(sys_sim.cpu.flags["MODE"], 1)

        sys_sim.step()
        sys_sim.step()
        self.assertEqual(sys_sim.cpu.flags["MODE"], 1)

        sys_sim.trigger_interrupt("Timer")
        rep_irq = sys_sim.step()
        self.assertEqual(rep_irq.phase, "INTERRUPT")
        self.assertEqual(sys_sim.cpu.flags["MODE"], 0)
        self.assertEqual(sys_sim.interrupts.stack[-1]["FLAGS"]["MODE"], 1)

        rep_iret = sys_sim.step()
        self.assertEqual(rep_iret.phase, "IRET")
        self.assertEqual(sys_sim.cpu.flags["MODE"], 1)

    def test_disable_interrupts_defers_irq_until_reenabled(self) -> None:
        sys_sim = ComputerSystem(cache_capacity=4, cache_policy="LRU")
        sys_sim.load_preset("Interrupts & Priority Loop")
        sys_sim.interrupts.interrupts_enabled = False

        sys_sim.trigger_interrupt("Timer")
        rep1 = sys_sim.step()
        rep2 = sys_sim.step()
        self.assertEqual(rep1.phase, "EXECUTE")
        self.assertEqual(rep2.phase, "EXECUTE")
        self.assertEqual(len(sys_sim.interrupts.pending), 1)
        self.assertIn("IRQs MASKED", rep2.narration)

        sys_sim.interrupts.interrupts_enabled = True
        rep_irq = sys_sim.step()
        self.assertEqual(rep_irq.phase, "INTERRUPT")
        self.assertEqual(rep_irq.interrupt_event, "Timer IRQ (P1)")

        rep_iret = sys_sim.step()
        self.assertEqual(rep_iret.phase, "IRET")


if __name__ == "__main__":
    unittest.main()
