"""The Mac's memory and power, from the output of its own programs."""
import plistlib
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts src/ on the path)

from bonsai import machine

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
