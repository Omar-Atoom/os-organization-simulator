import unittest

from core.interrupts import InterruptController


class TestInterruptController(unittest.TestCase):
    def test_priority_ordering_higher_priority_first(self) -> None:
        ctrl = InterruptController()
        # Raise lowest priority first (Keyboard=P3), then Disk=P2, then Timer=P1
        ctrl.trigger("Keyboard", cycle=1)
        ctrl.trigger("Disk I/O", cycle=1)
        ctrl.trigger("Timer", cycle=1)

        ctx = {"PC": 5, "IR": "NOP", "ACC": 1, "R0": 1, "R1": 2, "R2": 0, "R3": 0, "FLAGS": {"Z": 0, "N": 0, "HALT": 0}}
        first = ctrl.accept_next(ctx, cycle=2)
        self.assertIsNotNone(first)
        self.assertEqual(first.device, "Timer")
        self.assertEqual(len(ctrl.stack), 1)

        restored = ctrl.finish_isr(cycle=3)
        self.assertEqual(restored["PC"], 5)
        self.assertEqual(len(ctrl.stack), 0)

        second = ctrl.accept_next(ctx, cycle=4)
        self.assertEqual(second.device, "Disk I/O")
        ctrl.finish_isr(cycle=5)

        third = ctrl.accept_next(ctx, cycle=6)
        self.assertEqual(third.device, "Keyboard")
        restored_third = ctrl.finish_isr(cycle=7)
        self.assertEqual(restored_third["R1"], 2)

    def test_auto_timer_and_multi_irq_system_context_preservation(self) -> None:
        from core.system import ComputerSystem

        sys_sim = ComputerSystem(cache_capacity=4, cache_policy="LRU")
        sys_sim.load_preset("Interrupts & Priority Loop")
        sys_sim.interrupts.auto_timer_enabled = True
        sys_sim.interrupts.auto_timer_interval = 4

        phases = []
        for _ in range(12):
            rep = sys_sim.step()
            phases.append((rep.phase, rep.interrupt_event))

        self.assertIn(("INTERRUPT", "Timer IRQ (P1)"), phases)
        self.assertIn(("IRET", "IRET from Timer"), phases)

        # Finish cleanly and ensure program result is intact despite interrupts
        guard = 0
        while not sys_sim.last_report.halted and guard < 200:
            sys_sim.step()
            guard += 1
        self.assertTrue(sys_sim.last_report.halted)
        self.assertEqual(sys_sim.cpu.registers["R0"], 20)
        self.assertEqual(sys_sim.cpu.ram[25], 20)


if __name__ == "__main__":
    unittest.main()
