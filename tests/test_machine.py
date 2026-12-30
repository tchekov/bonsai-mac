"""The Mac's memory and power, from the output of its own programs."""
import plistlib
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts src/ on the path)

from bonsai import machine, rules

VM_STAT = """Mach Virtual Memory Statistics: (page size of 16384 bytes)
Pages free:                               12000.
Pages active:                            300000.
Pages inactive:                          100000.
Pages speculative:                         3000.
Pages wired down:                        700000.
Pages purgeable:                           1000.
Pages stored in compressor:              400000.
Pages occupied by compressor:             50000.
"""


class MachineTests(unittest.TestCase):
    def test_parse_vm_stat(self):
        m = machine.parse_memory(VM_STAT, "total = 2048.00M  used = 1536.50M  free = 511.50M", 16 * 2**30, "1")
        self.assertEqual(m.wired, 700000 * 16384)
        self.assertEqual(m.free, (12000 + 100000 + 3000 + 1000) * 16384)
        self.assertEqual(m.compressed, 50000 * 16384)
        self.assertEqual(m.stored, 400000 * 16384)
        self.assertEqual(m.swap_used, int(1536.5 * 2**20))
        self.assertEqual(m.pressure, "normal")
        self.assertEqual(machine.parse_memory(VM_STAT + "Pageins:  1000.\n", "").pageins, 1000 * 16384)

    def test_parse_vm_stat_comma_decimal_swap(self):
        m = machine.parse_memory(VM_STAT, "total = 2,00G  used = 1,25G  free = 0,75G")
        self.assertEqual(m.swap_used, int(1.25 * 2**30))

    def test_parse_power(self):
        entry = {"ExternalConnected": True, "PowerTelemetryData": {
            "SystemLoad": 32259, "SystemPowerIn": 32259, "SystemVoltageIn": 19922, "SystemCurrentIn": 1619,
            "AccumulatedSystemLoad": 5626599737, "SystemLoadAccumulatorCount": 160692,
            "AccumulatedSystemPowerIn": 5601593495, "SystemPowerInAccumulatorCount": 158430}}
        p = machine.parse_power(plistlib.dumps([entry]))
        self.assertEqual((p.watts, p.source, p.accumulated, p.count), (32.259, "adapter", 5626599737, 160692))
        battery = {"ExternalConnected": False, "PowerTelemetryData": {"SystemLoad": 9500, "SystemPowerIn": 0}}
        self.assertEqual(machine.parse_power(plistlib.dumps([battery])), machine.Power(9.5, "battery"))   # no sums
        self.assertIsNone(machine.parse_power(plistlib.dumps([{"ExternalConnected": True}])))   # older macOS
        self.assertIsNone(machine.parse_power(b""))                                           # no battery
        self.assertIsNone(machine.parse_power(b"not a plist"))
        with mock.patch.object(machine, "is_mac", return_value=False):
            self.assertIsNone(machine.power())

    def test_parse_gpu_load(self):
        def entry(**stats):
            return {"IOClass": "AGXAcceleratorG13X", "PerformanceStatistics": stats}
        busy = entry(**{"Device Utilization %": 97, "Renderer Utilization %": 95})
        self.assertEqual(machine.parse_gpu_load(plistlib.dumps([busy])), 97)
        self.assertEqual(machine.parse_gpu_load(plistlib.dumps([entry(**{"Device Utilization %": 0}), busy, {}])), 97)
        self.assertEqual(machine.parse_gpu_load(plistlib.dumps([entry(**{"Device Utilization %": 0})])), 0)
        for unknown in (plistlib.dumps([entry(), {"IOClass": "x"}]), b"", b"not a plist"):
            self.assertIsNone(machine.parse_gpu_load(unknown))
        with mock.patch.object(machine, "is_mac", return_value=False):
            self.assertIsNone(machine.gpu_load())

    def test_the_cpu_load_is_the_share_since_the_last_look(self):
        near = 2**32 - 10       # user time passes the end of its counter
        readings = [(near, 0, 0, 0), (90, 50, 650, 200), (90, 50, 1650, 200), (90, 50, 1650, 200), None]
        clock = mock.Mock(monotonic=mock.Mock(side_effect=range(100)))
        with mock.patch.object(machine, "cpu_ticks", side_effect=readings), mock.patch.object(machine, "time", clock):
            meter = machine.CpuMeter()
            self.assertEqual([meter.percent() for _ in range(4)], [35, 0, None, None])
        with mock.patch.object(machine, "cpu_ticks", return_value=None):
            self.assertIsNone(machine.CpuMeter().percent())

    @unittest.skipUnless(machine.is_mac(), "macOS's own counters")
    def test_this_mac_says_its_load(self):
        meter = machine.CpuMeter()
        self.assertTrue(0 <= meter.percent() <= 100)
        self.assertIn(machine.gpu_load(), [None, *range(101)])      # CI's virtual Macs may have no such entry

    def test_a_warning_only_when_wired_memory_nears_the_limit(self):
        gb = 2**30
        def level(wired, free, pressure="warn", total=16):
            return machine.Memory(wired=int(wired * gb), free=int(free * gb), total=total * gb, pressure=pressure).level
        self.assertEqual(level(11.5, 1.0), "")              # macOS warns here: normal with a model loaded
        self.assertEqual(level(11.5, 0.2), "")              # other apps' memory can be swapped out
        self.assertEqual(level(13.84, 0.35), "")            # Muse Glimmer at its normal speed
        self.assertEqual(level(14.35, 0.24), "low")
        self.assertEqual(level(14.5, 0.24), "critical")
        self.assertGreater(machine.CRITICAL_ROOM_GB, rules.MEMORY_HEADROOM_GB)      # before MemoryGuard acts
        self.assertEqual(level(9.0, 2.0, "critical"), "critical")
        self.assertEqual(level(14.6, 0.4, total=0), "")     # physical memory unknown

    def test_footprint_counts_compressed_memory(self):
        ps = " 10 102400 /System/Library/VTDecoderXPCService\n 11 2048000 /Applications/Safari\n" \
             " 12 102400 /usr/bin/node\n 13 102400 /usr/bin/node\n"
        sizes = {10: 5 * 2**30, 11: 0}          # Safari: footprint unknown, so RSS
        with mock.patch.object(machine.subprocess, "run", return_value=mock.Mock(stdout=ps)), \
                mock.patch.object(machine, "process_footprint", side_effect=lambda pid: sizes.get(pid, 0)):
            hogs = machine.memory_hogs(3)
        self.assertEqual([n for n, _ in hogs], ["VTDecoderXPCService", "Safari", "node"])
        self.assertAlmostEqual(hogs[0][1], 5.0)
        self.assertAlmostEqual(hogs[2][1], 0.2, places=2)   # two node processes added up
