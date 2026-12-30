import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import helpers  # noqa: F401  (puts src/ on the path)

from bonsai import server
from bonsai_evals import report, swapping, timing

SERVER_LOG = """\
1.2.3 I slot launch_slot_: id  0 | task 10 | processing task
1.2.4 I slot print_timing: id  0 | task 10 | prompt eval time =   20000.00 ms /  1000 tokens (   20.00 ms per token,    50.00 tokens per second)
1.2.4 I slot print_timing: id  0 | task 10 |        eval time =   50000.00 ms /   300 tokens (  166.67 ms per token,     6.00 tokens per second)
1.2.5 I slot      release: id  0 | task 10 | stop processing: n_tokens = 18000, truncated = 0
1.2.6 I slot print_timing: id  0 | task 11 | prompt eval time =    1000.00 ms /    50 tokens
1.2.6 I slot print_timing: id  0 | task 11 |        eval time =  100000.00 ms /   400 tokens
1.2.7 I slot      release: id  0 | task 11 | stop processing: n_tokens = 41000, truncated = 0
"""


def finish(ctx, reason="tool-calls", output=100):
    return {"type": "step_finish", "part": {"reason": reason, "tokens": {
        "input": 100, "output": output, "cache": {"read": ctx - 100}}}}


def tool(status="completed", start=1000, end=3000):
    return {"type": "tool_use", "part": {"tool": "bash", "state": {
        "status": status, "time": {"start": start, "end": end}}}}


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.rdir = Path(tempfile.mkdtemp())
        (self.rdir / "logs").mkdir()

    def log(self, name, events):
        (self.rdir / "logs" / name).write_text("\n".join(json.dumps(e) for e in events) + "\n")

    def test_server_log(self):
        (self.rdir / "logs" / "server.log").write_text(SERVER_LOG)
        reqs = timing.server_requests(self.rdir / "logs" / "server.log")
        self.assertEqual([(r.prompt_tokens, r.gen_tokens, r.context) for r in reqs],
                         [(1000, 300, 18000), (50, 400, 41000)])
        st = timing.run_stats(self.rdir)
        self.assertEqual((st["prefill_seconds"], st["decode_seconds"], st["decode_tokens"]), (21, 150, 700))
        self.assertEqual([b[0] for b in st["decode_by_context"]], [16_000, 40_000])
        self.assertEqual(dict(timing.time_rows(st))["speed"],
                         "4.7 tokens/s while writing; by context: 6.0 at 16–24K, 4.0 at 40–48K")

    def test_a_restarted_server_counts_its_tasks_from_zero_again(self):
        (self.rdir / "logs" / "server.log").write_text(SERVER_LOG + SERVER_LOG.replace("task 11", "task 12"))
        reqs = timing.server_requests(self.rdir / "logs" / "server.log")
        self.assertEqual([r.gen_tokens for r in reqs], [300, 400, 300, 400])

    def test_old_kilo_logs_have_a_step_start(self):
        self.log("iter-01.jsonl", [
            {"type": "step_start"},
            {"type": "reasoning", "part": {"text": "think " + server.REASONING_BUDGET_MESSAGE}},
            tool(), finish(20_000),
            {"type": "step_start"},
            {"type": "reasoning", "part": {"text": "abc"}},
            {"type": "text", "part": {"text": "x"}},
            finish(50_000, reason="length"),
            {"type": "step_start"},
            {"type": "reasoning", "part": {"text": "cut off by the end of the session"}},
        ])
        st = timing.steps(self.rdir)
        self.assertEqual([(s["context"], s["budget"], s["finish"], s["tools"]) for s in st],
                         [(20_000, True, "tool-calls", 1), (50_000, False, "length", 0)])
        stats = timing.run_stats(self.rdir)
        self.assertEqual((stats["steps"], stats["budget_hits"], stats["length_stops"], stats["tool_seconds"]),
                         (2, 1, 1, 2))

    def test_pi_steps_have_no_step_start_and_tools_after_finish(self):
        self.log("iter-01.jsonl", [
            {"type": "session"},
            {"type": "reasoning", "part": {"text": "plan"}},
            finish(10_000),
            tool(status="error"), tool(),
            {"type": "reasoning", "part": {"text": "next"}},
            {"type": "text", "part": {"text": "done"}},
            finish(12_000, reason="stop"),
        ])
        st = timing.steps(self.rdir)
        self.assertEqual([(s["context"], s["reasoning"], s["tools"], s["tool_errors"]) for s in st],
                         [(10_000, 4, 2, 1), (12_000, 4, 0, 0)])

    def test_no_logs(self):
        self.assertEqual(timing.run_stats(self.rdir), {})
        self.assertEqual(timing.time_rows({}), [])


class DisturbedTests(unittest.TestCase):
    """The Mac swaps in the second of three steps: the speeds count the other two."""

    def setUp(self):
        self.rdir = Path(tempfile.mkdtemp())
        self.logs = self.rdir / "logs"
        self.logs.mkdir()
        self.write(cpu_moe=10)

    def write(self, cpu_moe, swap=(0.2, 3.0, 0.9), sessions=1, slept=0):
        (self.rdir / "run.json").write_text(json.dumps({"cpu_moe": cpu_moe}))
        server_log, events, memory = "", [], []
        for part in range(sessions):
            start = 1_000_000 + part * 10_000           # the second part of a session that was interrupted
            events.append({"type": "session_meta", "timestamp": start * 1000})
            for i, (gb, secs) in enumerate(zip(swap, (10, 20, 10))):
                at, out = 300 + 300 * i, 200 + 10 * i   # five minutes apart; 200 tokens in 10 s, or in 20 s
                memory.append({"s": at, "swap_gb": gb, "compressed_gb": 9.0})
                asleep = slept if i else 0              # the Mac slept in the first step; `s` doesn't count it
                events.append({"type": "step_finish", "timestamp": (start + at + asleep) * 1000, "part": {
                    "reason": "stop", "tokens": {"input": 100 + i, "output": out, "cache": {"read": 0}},
                    "metrics": {"generation": out / secs}}})
                task = part * 10 + i
                server_log += (f"I slot print_timing: id  0 | task {task} | prompt eval time = {secs * 100}.00 ms / {100 + i} tokens\n"
                               f"I slot print_timing: id  0 | task {task} |        eval time = {(secs + (0 if i else slept)) * 1000}.00 ms / {out} tokens\n"
                               f"I slot      release: id  0 | task {task} | stop processing: n_tokens = {100 + i + out}, truncated = 0\n")
        (self.logs / "server.log").write_text(server_log)
        for name, rows in (("iter-01.jsonl", events), ("memory-01.jsonl", memory)):
            (self.logs / name).write_text("".join(json.dumps(r) + "\n" for r in rows))
        (self.logs / "iterations.jsonl").write_text(json.dumps({"n": 1, "seconds": 900, "avg_tok_per_s": 17.5}) + "\n")

    def test_the_speeds_leave_that_time_out_and_the_times_dont(self):
        st = timing.run_stats(self.rdir)
        self.assertEqual((st["decode_seconds"], st["decode_tokens"], st["requests"]), (40, 630, 3))
        self.assertEqual(st["decode_by_context"], [[0, 420, 20.0, 2]])
        self.assertEqual(timing.write_speed(st), 21.0)
        self.assertEqual((st["swapping_seconds"], st["swapping_lost_seconds"]), (22, 11))
        self.assertEqual(report.metrics(self.rdir)["avg_tok_per_s"], 21.0)
        self.assertIn("without 0 min in which the Mac was swapping", dict(timing.time_rows(st))["speed"])

    def test_a_model_that_is_wholly_on_the_gpu_counts_all_of_it(self):
        self.write(cpu_moe=None)
        st = timing.run_stats(self.rdir)
        self.assertNotIn("swapping_seconds", st)
        self.assertEqual(timing.write_speed(st), 630 / 40)
        self.assertEqual(report.metrics(self.rdir)["avg_tok_per_s"], 17.5)

    def test_memory_that_is_only_compressed_changes_nothing(self):
        self.write(cpu_moe=10, swap=(0.2, 0.9, 0.2))
        self.assertEqual(swapping.stretches(self.rdir), [])
        self.assertEqual(report.metrics(self.rdir)["avg_tok_per_s"], 17.5)

    def test_a_session_that_went_on_after_an_interruption(self):
        self.write(cpu_moe=10, sessions=2)
        self.assertEqual(swapping.stretches(self.rdir), [(1_000_540, 1_000_660), (1_010_540, 1_010_660)])
        self.assertEqual(timing.run_stats(self.rdir)["swapping_seconds"], 44)

    def test_a_step_runs_from_its_timestamp_on(self):
        self.write(cpu_moe=10, swap=(0.2, 0.2, 0.2))
        with (self.logs / "memory-01.jsonl").open("a") as f:
            f.write(json.dumps({"s": 970, "swap_gb": 3.0}) + "\n")       # the last step began at 900
        self.assertEqual(timing.run_stats(self.rdir)["swapping_seconds"], 11)

    def test_a_step_in_which_the_mac_slept(self):
        self.write(cpu_moe=None, slept=1200)
        st = timing.run_stats(self.rdir)
        self.assertEqual((st["decode_seconds"], st["slept_seconds"]), (40, 1200))
        self.assertEqual(st["decode_by_context"], [[0, 430, 30.0, 2]])
        self.assertEqual(report.metrics(self.rdir)["avg_tok_per_s"], 16.25)
        self.assertIn("without a step in which the Mac slept for 20 min", dict(timing.time_rows(st))["speed"])

    def test_memory_readings_after_a_sleep(self):
        self.write(cpu_moe=10, slept=1200)
        st = timing.run_stats(self.rdir)
        self.assertEqual((st["swapping_seconds"], st["slept_seconds"]), (22, 1200))
        self.assertEqual(st["decode_by_context"], [[0, 220, 10.0, 1]])

    def test_no_speed_if_the_mac_was_swapping_all_the_time(self):
        self.write(cpu_moe=10, swap=(3, 3, 3))
        st = timing.run_stats(self.rdir)
        self.assertEqual((timing.write_speed(st), st["swapping_lost_seconds"]), (None, 0))
        self.assertIsNone(report.metrics(self.rdir)["avg_tok_per_s"])
        self.assertTrue(dict(timing.time_rows(st))["speed"].startswith("not known; without 1 min in which"))

    def test_runs_of_older_versions_are_counted_again_once(self):
        old = {"cpu_moe": 10, "metrics": {"avg_tok_per_s": 17.5}}
        (self.rdir / "run.json").write_text(json.dumps(old))
        report.recount_disturbed(self.rdir, info := dict(old))
        self.assertEqual(info["metrics"]["avg_tok_per_s"], 21.0)
        self.assertEqual(json.loads((self.rdir / "run.json").read_text())["metrics"], info["metrics"])
        with mock.patch.object(report, "metrics") as again:
            report.recount_disturbed(self.rdir, info)
        again.assert_not_called()


if __name__ == "__main__":
    unittest.main()
