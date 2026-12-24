"""`bonsai setup` and `bonsai uninstall`."""
import hashlib
import io
import os
import shutil
import tarfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest, flat

from bonsai import config as cfg
from bonsai import cli, harness, install, models, server
from bonsai.models import FILES, File


class ModelDirHintTests(IsolatedTest):
    def test_names_other_apps_folders_that_exist(self):
        (self.home / ".lmstudio/models").mkdir(parents=True)
        _, out = self.capture(install.model_dir_hint, self.home / "m")
        out = flat(out)
        self.assertIn("bonsai setup --model-dir", out)
        self.assertIn("LM Studio keeps its models in ~/.lmstudio/models", out)
        self.assertNotIn("Hugging Face", out)


class PiInstallTests(IsolatedTest):
    def test_old_node_without_homebrew_only_says_what_to_do(self):
        with mock.patch.object(install.harness, "node_version", return_value=(20, 1)), \
                mock.patch.object(install.shutil, "which", return_value=None), \
                mock.patch.object(install, "run_logged") as run:
            ok, out = self.capture(install.install_pi, True)
        self.assertFalse(ok)
        run.assert_not_called()
        self.assertIn("Node.js 22.19", out)

    def test_pi_is_installed_in_the_tested_version_without_install_scripts(self):
        with mock.patch.object(install.harness, "node_version", return_value=(24, 1)), \
                mock.patch.object(install, "run_logged", return_value=True) as run, \
                mock.patch.object(install.harness, "executable", return_value=Path("/bin/pi")):
            ok, out = self.capture(install.install_pi, True)
        self.assertTrue(ok)
        self.assertEqual(run.call_args.args[0], ["npm", "install", "-g", "--ignore-scripts",
                                                 f"@earendil-works/pi-coding-agent@{harness.PI_VERSION}"])


class SetupTests(IsolatedTest):
    def setup_with(self, *args, **kw):
        """`bonsai setup` where only the models are missing; the files it downloads."""
        exe = self.tmp / "llama-server"
        exe.write_text("#!/bin/sh\necho 'version: 12720 (33aeb17)'\n")
        exe.chmod(0o755)
        s = cfg.Settings.load()
        s.llama_server = s.llama_swap = s.prismml_server = str(exe)
        self.addCleanup(server.llama_build.cache_clear)
        with mock.patch.object(install, "download", return_value=True) as dl, \
                mock.patch.object(install.harness, "executable", return_value=exe), \
                mock.patch.object(install.harness, "version", return_value="1.11.0"), \
                mock.patch.object(install, "check_pi_sandbox"):
            rc, out = self.capture(install.setup, kw.pop("settings", s), *args, **kw)
        return rc, flat(out), [c.args for c in dl.call_args_list]

    def test_it_downloads_what_the_chosen_model_needs(self):
        folder, f = cfg.data_dir() / "models", FILES["bonsai-ptq1"]
        rc, out, downloads = self.setup_with(assume_yes=True)
        self.assertEqual(rc, 0, out)
        self.assertEqual(downloads, [(f.url(), folder / f.name, f.sha256, f.size)])
        self.assertIn("bonsai setup --model qwen-35b", out)         # the others: only named

    def test_download_fetches_another_file_with_all_its_parts(self):
        rc, out, downloads = self.setup_with(assume_yes=True, download=("qwen-35b",))
        self.assertEqual([d[1].name for d in downloads[1:]], [FILES["qwen-35b"].name, FILES["qwen-35b"].parts[0][0]])
        self.assertEqual(len({d[1].parent for d in downloads}), 1)
        self.assertIn("needs llama.cpp build 12969 or later", out)

    def test_without_the_model(self):
        rc, out, downloads = self.setup_with(assume_yes=True, skip_model=True)
        self.assertEqual((rc, downloads), (1, []), out)
        self.assertIn("1 thing left to fix", out)

    def test_the_model_dir_is_kept(self):
        self.setup_with(assume_yes=True, model_dir=str(self.tmp / "mine"))
        self.assertEqual(cfg.Settings.load().model_dir, str(self.tmp / "mine"))


class UninstallTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        os.environ["BONSAI_PORT"] = "1"  # nothing listens there
        cfg.Settings.load().change(status_minutes=5)
        (cfg.state_dir() / "bench").mkdir(parents=True)
        self.model = cfg.data_dir() / "models" / FILES["bonsai-ptq1"].name
        self.runtime = cfg.prismml_dir() / "llama-server"
        for f in (self.model, self.runtime):
            f.parent.mkdir(parents=True)
            f.write_bytes(b"x" * 100)

    def uninstall(self, **kw):
        rc, out = self.capture(install.uninstall, cfg.Settings.load(), **kw)
        return rc, flat(out)

    def test_removes_all_of_bonsai_and_the_models_only_after_a_question_of_their_own(self):
        rc, out = self.uninstall(assume_yes=True, keep_model=True)
        self.assertEqual(rc, 0, out)
        self.assertFalse(cfg.config_dir().exists() or cfg.state_dir().exists() or self.runtime.exists())
        self.assertTrue(self.model.exists())                      # --keep-model
        self.assertIn("uv tool uninstall bonsai-mac", out)
        self.uninstall(assume_yes=True)
        self.assertFalse(cfg.data_dir().exists())                 # a second run removes the models
        self.assertIn("nothing of bonsai is left", self.uninstall(assume_yes=True)[1])

    def test_nothing_happens_without_confirmation(self):
        rc, out = self.uninstall()                                # stdin is not a TTY: the answer defaults to no
        self.assertEqual(rc, 1)
        self.assertTrue(cfg.config_dir().exists() and self.runtime.exists() and self.model.exists())

    def test_a_running_task_is_named_first(self):
        with mock.patch.object(install.runners, "running_tasks", return_value=[{"project": str(self.home / "proj")}]):
            self.assertIn("a run is going on in ~/proj; this ends it", self.uninstall()[1])

    def test_what_could_not_be_deleted_is_said(self):
        with mock.patch.object(install.shutil, "rmtree"):
            rc, out = self.uninstall(assume_yes=True)
        self.assertEqual(rc, 1)
        self.assertIn("could not delete all of ~/.config/bonsai", out)
        self.assertNotIn("deleted ~/.config/bonsai", out)

    def test_keeps_a_model_dir_of_the_users_own(self):
        mine = self.tmp / "my-models"
        mine.mkdir()
        f = FILES["bonsai"]
        with open(mine / f.name, "wb") as fh:
            fh.truncate(f.size)
        os.environ["BONSAI_MODEL_DIR"] = str(mine)
        rc, out = self.uninstall(assume_yes=True)
        self.assertEqual(rc, 0, out)
        self.assertTrue((mine / f.name).exists())
        self.assertIn(f"bonsai used these files in {mine}: {f.name}", out)

    def test_never_deletes_home_or_foreign_folders(self):
        for folder, ok in ((self.home, False), (self.home.parent, False), (Path("/"), False), (self.home / ".config", False),
                           (self.home / ".config/bonsai", True), (self.home / ".local/state/bonsai/logs", True)):
            self.assertIs(install.safe_to_delete(folder), ok, folder)
        os.environ["BONSAI_CONFIG_DIR"] = str(self.home)
        rc, out = self.uninstall(assume_yes=True, keep_model=True)
        self.assertTrue(self.home.exists())
        self.assertIn("doesn't look like a bonsai folder", out)


class RemoveModelTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        os.environ["BONSAI_PORT"] = "1"  # nothing listens there
        self.own, f = cfg.data_dir() / "models", FILES["qwen-35b"]
        self.files = [f.name, f.parts[0][0]]
        self.place(self.own)

    def place(self, folder):
        folder.mkdir(parents=True)
        for name in (*self.files, FILES["bonsai-ptq1"].name):
            (folder / name).write_bytes(b"x" * 100)

    def left(self, folder=None):
        return sorted(p.name for p in (folder or self.own).iterdir())

    def remove(self, model="qwen-35b", *more):
        with mock.patch.object(cli.ui, "logo"):
            rc, out = self.capture(cli.main, ["setup", "--remove", model, *more])
        return rc, flat(out)

    def test_only_this_models_files_go_and_only_after_a_question(self):
        (self.own / (self.files[0] + ".part")).write_bytes(b"x")
        before = self.left()
        rc, out = self.remove()                             # stdin is not a TTY: the answer defaults to no
        self.assertEqual((rc, self.left()), (1, before), out)
        for name in self.files:
            self.assertIn(name, out)
        rc, out = self.remove("qwen-35b", "-y")
        self.assertEqual((rc, self.left()), (0, [FILES["bonsai-ptq1"].name]), out)
        self.assertIn("bonsai setup --model qwen-35b", out)
        self.assertIn("isn't on this Mac", self.remove("qwen-35b", "-y")[1])
        self.assertEqual(cfg.Settings.load().model, "bonsai")

    def test_the_draft_model_for_splash_goes_too(self):
        draft = self.own / FILES["qwen-35b-splash"].parts[-1][0]
        draft.parent.mkdir()
        draft.write_bytes(b"x")
        rc, out = self.remove("qwen-35b", "-y")
        self.assertEqual((rc, self.left()), (0, [FILES["bonsai-ptq1"].name]), out)

    def test_it_refuses_while_the_model_is_needed(self):
        before, run = self.left(), {"project": str(self.home / "proj"), "profile": "bonsai · fast"}
        self.assertIn("choose another one first", self.remove("bonsai", "-y")[1])
        with mock.patch.object(install.runners, "local_runs", return_value=[run]):
            rc, out = self.remove("qwen-35b", "-y")
        self.assertEqual(rc, 1)
        self.assertIn("a run is going on in ~/proj (bonsai · fast)", out)
        with mock.patch.object(install.server, "running_models", return_value=[{"model": "bonsai-qwen-35b-fast"}]):
            self.assertIn("bonsai stop", self.remove("qwen-35b", "-y")[1])
        self.assertEqual(self.left(), before)

    def test_a_folder_of_the_users_own_is_left_alone(self):
        mine = self.tmp / "lm-studio"
        self.place(mine)
        before = self.left(mine)
        cfg.Settings.load().change(model_dir=str(mine))
        rc, out = self.remove("qwen-35b", "-y")             # both have a copy
        self.assertEqual((rc, self.left(mine), self.left()), (0, before, [FILES["bonsai-ptq1"].name]), out)
        self.assertIn("doesn't delete there", out)
        rc, out = self.remove("qwen-35b", "-y")
        self.assertEqual((rc, self.left(mine)), (1, before))
        self.assertIn("delete it yourself: " + self.files[0], out)


class DownloadTests(IsolatedTest):
    """A model must be the pinned build: downloads and files found elsewhere are hashed."""

    def setUp(self):
        super().setUp()
        self.payload = b"gguf" * 1000
        self.sha = hashlib.sha256(self.payload).hexdigest()
        self.src = self.tmp / "remote.gguf"
        self.src.write_bytes(self.payload)
        self.dest = self.tmp / "models" / "m.gguf"
        self.part = self.tmp / "models" / "m.gguf.part"
        self.file = File("m", "m.gguf", self.sha, len(self.payload), "Q")

    def download(self, sha=""):
        return self.capture(install.download, self.src.as_uri(), self.dest, sha or self.sha, len(self.payload))

    @unittest.skipUnless(shutil.which("curl"), "needs curl")
    def test_it_must_match_the_pin(self):
        ok, out = self.download("0" * 64)
        self.assertFalse(ok)
        self.assertIn("checksum mismatch", out)
        self.assertFalse(self.dest.exists() or self.part.exists())
        ok, out = self.download()
        self.assertTrue(ok, out)
        self.assertEqual(self.dest.read_bytes(), self.payload)
        with mock.patch.object(install, "sha256_file", side_effect=AssertionError("rehashed")):
            self.assertIs(install.verify_model(self.dest, self.file), True)       # remembered

    @unittest.skipUnless(shutil.which("curl"), "needs curl")
    def test_it_resumes(self):
        self.part.parent.mkdir()
        for there in (self.payload[:100], self.payload + b"of a larger file"):
            self.part.write_bytes(there)
            ok, out = self.download()
            self.assertTrue(ok, out)
            self.assertEqual(self.dest.read_bytes(), self.payload)

    def test_a_complete_part_is_only_checked(self):
        """Interrupted during the checksum: curl would fail on a file that is already whole."""
        self.part.parent.mkdir()
        self.part.write_bytes(self.payload)
        with mock.patch.object(install.subprocess, "Popen", side_effect=AssertionError("curl")):
            self.assertTrue(self.download()[0])

    def test_a_disk_without_room_is_said_before(self):
        with mock.patch.object(install.shutil, "disk_usage", return_value=mock.Mock(free=2**30)), \
                mock.patch.object(install, "download", side_effect=AssertionError("downloads")):
            ok, out = self.capture(install.download_model, self.file, self.dest)
        self.assertFalse(ok)
        self.assertIn("this disk has", out)
        (self.tmp / "file").write_text("")
        ok, out = self.capture(install.download_model, self.file, self.tmp / "file" / "m.gguf")
        self.assertFalse(ok)
        self.assertIn("can't use", out)

    def test_a_found_file_is_checked_once(self):
        good, bad = self.tmp / "good.gguf", self.tmp / "bad.gguf"
        good.write_bytes(self.payload)
        bad.write_bytes(b"x" * len(self.payload))
        check = lambda path: self.capture(install.verify_model, path, self.file)[0]
        self.assertIs(check(good), True)
        self.assertIs(check(bad), False)
        with mock.patch.object(install, "sha256_file", side_effect=AssertionError("hashed")):
            self.assertIs(check(good), True)
            bad.write_bytes(b"short")
            self.assertIs(check(bad), False)                    # a wrong size needs no hashing
        good.write_bytes(self.payload[:-1] + b"!")              # changed after the check
        self.assertIs(check(good), False)

    def test_a_wrong_part_fails_verification(self):
        f = File("x", "a.gguf", "aa" * 32, 3, "X", parts=(("b.gguf", "bb" * 32, 3),))
        (self.tmp / "a.gguf").write_bytes(b"aaa")
        (self.tmp / "b.gguf").write_bytes(b"bbb")
        sums = {"a.gguf": "aa" * 32, "b.gguf": "cc" * 32}
        with mock.patch.object(install, "sha256_file", side_effect=lambda p, label: sums[p.name]):
            self.assertIs(install.verify_model(self.tmp / "a.gguf", f), False)
            sums["b.gguf"] = "bb" * 32
            self.assertIs(install.verify_model(self.tmp / "a.gguf", f), True)


@unittest.skipUnless(shutil.which("curl"), "needs curl")
class PrismmlTests(IsolatedTest):
    """The release archive is checked against its pin and unpacked into bonsai's data folder."""

    def install(self, sha=""):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            for name, data in (("llama-x/llama-server", b"#!/bin/sh\nexit 0\n"), ("llama-x/libllama.dylib", b"")):
                info = tarfile.TarInfo(name)
                info.size, info.mode = len(data), 0o755
                tar.addfile(info, io.BytesIO(data))
        path = self.tmp / "release.tar.gz"
        path.write_bytes(buf.getvalue())
        with mock.patch.multiple(models, PRISMML_URL=path.as_uri(), PRISMML_SIZE=path.stat().st_size,
                                 PRISMML_SHA256=sha or hashlib.sha256(buf.getvalue()).hexdigest()), \
                mock.patch.object(install.machine, "is_mac", return_value=True), \
                mock.patch.object(install.os, "uname", return_value=mock.Mock(machine="arm64")):
            return self.capture(install.install_prismml, True)

    def test_unpacked_and_found(self):
        exe, out = self.install()
        self.assertEqual(exe, cfg.prismml_dir() / "llama-server", out)
        self.assertEqual(cfg.find_llama_server(cfg.Settings.load(), "prismml"), exe)
        self.assertTrue((cfg.prismml_dir() / "libllama.dylib").exists())
        self.assertFalse(any(cfg.prismml_dir().parent.glob("*.tar.gz")))   # the archive is gone

    def test_another_archive_is_refused(self):
        exe, out = self.install("0" * 64)
        self.assertIsNone(exe)
        self.assertIn("checksum mismatch", out)
        self.assertFalse(cfg.prismml_dir().exists())
