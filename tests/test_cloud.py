"""Cloud models: the service's key and answers, and the gateway in front of it (cloud.py).

A small HTTP server on 127.0.0.1 stands in for the service, and a script for llama-swap."""
import json
import os
import subprocess
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest, flat, terminal, too_wide

from bonsai import cli, cloud, harness, preflight, proc
from bonsai.config import Settings

MODELS = {"data": [
    {"id": "qwen/qwen3.8-27b", "context_length": 1_000_000,
     "pricing": {"prompt": "0.000000425", "completion": "0.00000255", "input_cache_read": "0.000000085"},
     "top_provider": {"context_length": 262_144, "max_completion_tokens": 131_072}},
    {"id": "qwen/qwen3.8-9b", "context_length": 32_768},
    {"id": "lab/mystery"}]}
ENDPOINTS = {"data": {"endpoints": [
    {"tag": "alibaba", "context_length": 262_144, "max_completion_tokens": 8_000, "quantization": "unknown",
     "supports_implicit_caching": False,
     "pricing": {"prompt": "0.0000005", "completion": "0.000003", "input_cache_read": "0.0000001"}},
    {"tag": "deepinfra/fp8", "context_length": 131_072, "quantization": "fp8",
     "supports_implicit_caching": True,
     "pricing": {"prompt": "0.0000001", "completion": "0.000001", "input_cache_read": "0.00000002"}},
    {"tag": "deepinfra/turbo", "context_length": 65_536, "pricing": {}}]}}


class CloudTest(IsolatedTest):
    """With a service on 127.0.0.1, which counts as OpenRouter."""

    def setUp(self):
        super().setUp()
        seen = self.seen = []

        class Service(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                seen.append((self.path, self.headers.get("Authorization")))
                if self.path == "/api/v1/moved":
                    self.send_response(302)
                    self.send_header("Location", "/elsewhere")
                    self.end_headers()
                    return
                answer = (ENDPOINTS if self.path == "/api/v1/models/qwen/qwen3.8-27b/endpoints" else
                          MODELS if self.path == "/api/v1/models" else None)
                body = json.dumps(answer).encode()
                self.send_response(200 if answer else 404)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
        http = ThreadingHTTPServer(("127.0.0.1", 0), Service)
        threading.Thread(target=http.serve_forever, daemon=True).start()
        self.addCleanup(http.server_close)
        self.addCleanup(http.shutdown)
        os.environ["BONSAI_CLOUD_URL"] = f"http://127.0.0.1:{http.server_port}/api/v1"
        p = mock.patch.object(cloud, "OPENROUTER", "127.0.0.1")
        p.start()
        self.addCleanup(p.stop)
        self.settings = Settings.load()

    def configure(self, **data):
        path = Settings.path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
        self.settings = Settings.load()


class RedirectTests(CloudTest):
    def test_the_key_does_not_follow_a_redirect(self):
        os.environ["BONSAI_CLOUD_KEY"] = "sk-test"
        self.assertIsNone(cloud._get(self.settings, "/moved"))
        self.assertEqual(self.seen, [("/api/v1/moved", "Bearer sk-test"), ("/elsewhere", None)])


class KeyTests(IsolatedTest):
    def test_a_key_only_goes_to_the_service_it_was_given_for(self):
        s = Settings.load()
        self.assertEqual(s.cloud_url, "https://openrouter.ai/api/v1")
        self.assertEqual(cloud.find_key(s), ("", ""))
        with self.assertRaisesRegex(cloud.CloudError, "no key for openrouter.ai"):
            cloud.require_key(s)
        path = cloud.save_key(s, "sk-saved")
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(cloud.find_key(s), ("sk-saved", "saved"))
        os.environ["OPENROUTER_API_KEY"] = "sk-env"
        self.assertEqual(cloud.find_key(s), ("sk-env", "OPENROUTER_API_KEY"))
        s.cloud_url = "https://models.example.com/v1"
        self.assertEqual(cloud.find_key(s), ("", ""))             # neither is for this one
        os.environ["BONSAI_CLOUD_KEY"] = "sk-any"
        self.assertEqual(cloud.find_key(s)[0], "sk-any")
        cloud.save_key(s, "")
        self.assertFalse(path.exists())

    def test_the_agent_cannot_read_the_saved_key(self):
        readable = harness._pi_paths()
        self.assertFalse([p for p in readable if p == cloud.key_file() or p in cloud.key_file().parents])

    def test_addresses(self):
        self.assertEqual(cloud.check_url("https://openrouter.ai/api/v1/"), "https://openrouter.ai/api/v1")
        self.assertEqual(cloud.check_url("http://localhost:8000/v1"), "http://localhost:8000/v1")
        for bad in ("openrouter.ai/api/v1", "ftp://x.org/v1", "https://me:pw@x.org/v1", "https://x.org/v1?key=1",
                    "http://x.org/v1"):
            with self.assertRaises(cloud.CloudError, msg=bad):
                cloud.check_url(bad)

    def test_the_command_saves_and_forgets_a_key(self):
        with mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: False, readline=lambda: "sk-typed\n")):
            rc, out = self.capture(cli.main, ["cloud", "--key"])
        self.assertEqual(rc, 0, out)
        self.assertNotIn("sk-typed", out)
        self.assertEqual(cloud.find_key(Settings.load())[0], "sk-typed")
        with terminal(60):
            rc, out = self.capture(cli.main, ["cloud"])
        self.assertIn("saved", out)
        self.assertEqual(too_wide(out, 60), [])
        rc, out = self.capture(cli.main, ["cloud", "--forget-key"])
        self.assertEqual(cloud.find_key(Settings.load()), ("", ""))
        rc, out = self.capture(cli.main, ["cloud", "--url", "http://x.org/v1"])
        self.assertEqual(rc, 1)
        self.assertIn("not encrypted", out)
        rc, out = self.capture(cli.main, ["cloud", "--url", "https://x.org/v1"])
        self.assertEqual((rc, Settings.load().cloud_url), (0, "https://x.org/v1"))


class LookUpTests(CloudTest):
    def test_window_answer_limit_and_price_come_from_the_service(self):
        os.environ["BONSAI_CLOUD_KEY"] = "sk-test"
        m = cloud.look_up(self.settings, "qwen/qwen3.8-27b")
        # the main provider's window, not the model's own; answers capped at bonsai's 32,000
        self.assertEqual((m.context, m.output, m.price), (262_144, 32_000, cloud.Price(0.425, 2.55, 0.085)))
        self.assertEqual(self.seen, [("/api/v1/models", "Bearer sk-test")])
        self.assertEqual(cloud.last_price(self.settings, "qwen/qwen3.8-27b"), m.price)     # for offline lists
        self.assertEqual(cloud.look_up(self.settings, "qwen/qwen3.8-27b:nitro").id, "qwen/qwen3.8-27b:nitro")
        self.assertEqual(cloud.look_up(self.settings, "qwen/qwen3.8-9b").output, 32_768 // 4)

    def test_a_named_provider_is_the_only_one_and_its_limits_hold(self):
        m = cloud.look_up(self.settings, "qwen/qwen3.8-27b@alibaba")
        self.assertEqual((m.id, m.provider, m.name), ("qwen/qwen3.8-27b", "alibaba", "qwen/qwen3.8-27b@alibaba"))
        self.assertEqual((m.context, m.output, m.price), (262_144, 8_000, cloud.Price(0.5, 3.0)))
        # several variants of one provider: any may answer, so the smallest window counts
        self.assertEqual(cloud.look_up(self.settings, "qwen/qwen3.8-27b@deepinfra").context, 65_536)
        self.assertEqual(cloud.look_up(self.settings, "qwen/qwen3.8-27b@deepinfra/fp8").context, 131_072)
        with self.assertRaisesRegex(cloud.CloudError, "no provider `acme`") as caught:
            cloud.look_up(self.settings, "qwen/qwen3.8-27b@acme")
        self.assertIn("alibaba, deepinfra/fp8", caught.exception.hint)

    def test_a_cached_price_counts_only_where_prompts_are_cached_unasked(self):
        end = ENDPOINTS["data"]["endpoints"][0]
        self.assertIsNone(cloud._provider_price(end, "qwen/qwen3.8-27b").cache_read)
        self.assertEqual(cloud._provider_price(end, "anthropic/some-model").cache_read, 0.1)   # Pi marks these
        self.assertEqual(cloud.look_up(self.settings, "qwen/qwen3.8-27b@deepinfra/fp8").price.cache_read, 0.02)

    def test_an_unknown_model_names_similar_ones(self):
        with self.assertRaisesRegex(cloud.CloudError, "has no model `qwen3.8`") as caught:
            cloud.look_up(self.settings, "qwen3.8")
        self.assertIn("qwen/qwen3.8-27b", caught.exception.hint)

    def test_config_says_what_the_service_does_not(self):
        with self.assertRaisesRegex(cloud.CloudError, "how large lab/mystery's context window is"):
            cloud.look_up(self.settings, "lab/mystery")
        self.configure(cloud_models={"lab/mystery": {"context": 64_000, "output": 4_000,
                                                     "price": {"input": 1, "output": 2}},
                                     "lab/bad": {"context": 64_000, "price": {"input": 1}}})
        m = cloud.look_up(self.settings, "lab/mystery")
        self.assertEqual((m.context, m.output, m.price), (64_000, 4_000, cloud.Price(1.0, 2.0)))
        with self.assertRaisesRegex(cloud.CloudError, "`output` is missing"):
            cloud.look_up(self.settings, "lab/bad")
        # a service without a model list
        with mock.patch.object(cloud, "_get", side_effect=cloud.CloudError("no")):
            self.assertEqual(cloud.look_up(self.settings, "lab/mystery").context, 64_000)

    def test_another_service_has_no_providers(self):
        with mock.patch.object(cloud, "OPENROUTER", "openrouter.ai"):
            self.assertEqual(cloud.split_name(self.settings, "team@v2"), ("team@v2", ""))
            self.assertEqual(cloud.providers(self.settings, "qwen/qwen3.8-27b"), [])

    def test_the_command_lists_the_providers_cheapest_first(self):
        with terminal(60):
            rc, out = self.capture(cli.main, ["cloud", "qwen/qwen3.8-27b"])
        self.assertEqual(rc, 0, out)
        self.assertEqual(too_wide(out, 60), [])
        self.assertLess(out.index("deepinfra/fp8"), out.index("alibaba"))
        self.assertIn("$0.425 in, $2.55 out, $0.085 from the cache", flat(out))
        self.assertNotIn("unknown", out)
        self.assertIn("no cached price", out)


# Stands in for llama-swap: answers /v1/models with the key from its config, keeps a copy of it.
FAKE_SWAP = """#!{python}
import http.server, json, os, re, sys
if "-version" in sys.argv:
    sys.exit("version: 286")
config = open(sys.argv[sys.argv.index("-config") + 1]).read()
port = int(sys.argv[sys.argv.index("-listen") + 1].rsplit(":", 1)[1])
open({home!r} + "/swap.json", "w").write(json.dumps({{"pid": os.getpid(), "config": config, "env": dict(os.environ)}}))
key = json.loads(re.search(r"^apiKeys: (.*)$", config, re.M).group(1))[0]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        self.send_response(200 if self.headers.get("Authorization") == "Bearer " + key else 401)
        self.send_header("Content-Length", "0")
        self.end_headers()
http.server.HTTPServer(("127.0.0.1", port), H).serve_forever()
"""


class GatewayTests(CloudTest):
    def setUp(self):
        super().setUp()
        swap = self.tmp / "llama-swap"
        swap.write_text(FAKE_SWAP.format(python=sys.executable, home=str(self.home)))
        swap.chmod(0o755)
        os.environ["BONSAI_LLAMA_SWAP"] = str(swap)
        os.environ["BONSAI_CLOUD_KEY"] = "sk-service"
        self.settings = Settings.load()
        self.model = cloud.CloudModel("qwen/qwen3.8-27b", "alibaba", 262_144, 8_000, cloud.Price(0.5, 3.0))

    def swap(self):
        return json.loads((self.home / "swap.json").read_text())

    def gone(self, pid, seconds=10):
        until = time.monotonic() + seconds
        while proc.pid_alive(pid) and time.monotonic() < until:
            time.sleep(0.05)
        return not proc.pid_alive(pid)

    def test_it_serves_one_model_and_leaves_no_key_behind(self):
        g = cloud.Gateway(self.settings, self.model).start()
        try:
            self.assertTrue(g.is_up())
            config = self.swap()["config"]
            self.assertIn('apiKey: "sk-service"', config)
            self.assertIn('models: ["qwen/qwen3.8-27b"]', config)
            self.assertIn(self.settings.cloud_url[:-len("/v1")], config)      # llama-swap adds /v1/… itself
            self.assertNotEqual(g.key, "sk-service")                          # the agent gets this one
            self.assertEqual(list(cloud.cfg.state_dir().glob("cloud-gateway-*")), [])
            self.assertNotIn("sk-service", json.dumps(self.swap()["env"]))
            self.assertIn("captureBuffer: 0", config)
            self.assertIn("stripParams", config)
        finally:
            g.stop()
        self.assertTrue(self.gone(self.swap()["pid"]))
        self.assertFalse(g.is_up())

    def test_it_runs_nothing_from_the_project(self):
        """Python puts the current folder first on its path: a project's threading.py ran here."""
        project = self.tmp / "proj"
        project.mkdir()
        for module in ("threading", "subprocess", "signal"):
            (project / f"{module}.py").write_text(f"open({str(self.tmp / 'ran')!r}, 'w')\nraise SystemExit(1)\n")
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(project)
        cloud.Gateway(self.settings, self.model).start().stop()
        self.assertFalse((self.tmp / "ran").exists())

    def test_it_ends_with_bonsai_however_that_ends(self):
        code = ("import os, signal, sys; sys.path.insert(0, sys.argv[1])\n"
                "from bonsai import cloud\nfrom bonsai.config import Settings\n"
                "cloud.Gateway(Settings.load(), cloud.CloudModel('a/b', context=1000)).start()\n"
                "os.kill(os.getpid(), signal.SIGKILL)\n")
        src = Path(cloud.__file__).resolve().parents[1]
        subprocess.run([sys.executable, "-c", code, str(src)], timeout=60)
        self.assertTrue(self.gone(self.swap()["pid"]))

    def test_a_gateway_that_does_not_start_says_where_to_look(self):
        Path(os.environ["BONSAI_LLAMA_SWAP"]).write_text("#!/bin/sh\necho broken\nexit 1\n")
        with self.assertRaisesRegex(cloud.CloudError, "did not start") as caught:
            cloud.Gateway(self.settings, self.model).start()
        self.assertIn("cloud.log", caught.exception.hint)
        self.assertEqual(list(cloud.cfg.state_dir().glob("cloud-gateway-*")), [])

    def test_an_old_llama_swap_is_refused(self):
        """Before 184 it ignored stripParams, so a request could name another model."""
        for url, release, needs in ((self.settings.cloud_url, 183, 184),
                                    ("https://api.example.com/openai", 211, 212)):
            self.settings.cloud_url = url
            g = cloud.Gateway(self.settings, self.model)
            with mock.patch("bonsai.install.llama_swap_release", return_value=release), \
                    self.assertRaisesRegex(cloud.CloudError, f"needs llama-swap {needs} or later; this is {release}"):
                g.start()

    def test_what_pi_and_its_sandbox_get(self):
        target = preflight.Target.of_cloud(self.model, self.settings)
        self.assertEqual(target.model_ref, "openrouter/qwen/qwen3.8-27b")
        project = self.tmp / "proj"
        project.mkdir()
        with self.assertRaises(harness.HarnessError):               # no gateway, no session
            harness.ensure_pi_config(project, self.settings, target)
        target.gateway = g = cloud.Gateway(self.settings, self.model)
        g.port, g.key = 4321, "sk-bonsai-x"
        agent = harness.ensure_pi_config(project, self.settings, target)
        text = (agent / "models.json").read_text()
        self.assertNotIn("sk-", text)
        provider = json.loads(text)["providers"]["openrouter"]
        self.assertEqual(provider["baseUrl"], "http://127.0.0.1:4321/v1")
        model = provider["models"][0]
        self.assertEqual((model["contextWindow"], model["maxTokens"]), (262_144, 8_000))
        self.assertEqual(model["compat"], {"openRouterRouting": {"only": ["alibaba"], "allow_fallbacks": False}})
        self.assertEqual(model["cost"]["cacheRead"], 0.5)           # no cache price: billed like any other
        fences = []
        with mock.patch.object(harness, "require", return_value=Path("/bin/pi")), \
                mock.patch.object(harness.sandbox.Sandbox, "kind", new_callable=mock.PropertyMock,
                                  return_value="seatbelt"), \
                mock.patch.object(harness.sandbox.Sandbox, "wrap",
                                  lambda s, argv: fences.append(s) or argv):
            env = harness.task_session(project, self.settings, target, variant="high", title="t", message="go", n=1).env
        self.assertEqual(fences[0].network, ("localhost:4321",))           # the gateway, not the model server
        self.assertEqual(env["BONSAI_PI_API_KEY"], "sk-bonsai-x")
        self.assertNotIn("sk-service", json.dumps(env))

    def test_a_target_starts_its_gateway_and_closes_it(self):
        target = preflight.resolve_target(self.settings, model="qwen/qwen3.8-27b", announce=False)
        preflight.require_cloud(self.settings, target)
        preflight.ensure_target(self.settings, target)
        first = target.gateway
        preflight.ensure_target(self.settings, target)              # still up: kept
        self.assertIs(target.gateway, first)
        target.close()
        self.assertIsNone(target.gateway)
        self.assertTrue(self.gone(self.swap()["pid"]))


if __name__ == "__main__":
    unittest.main()
