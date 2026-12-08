"""Offline tests for candidate-specific download and short-interface handling."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import candidate_pilot
import finish_step3
import runner
from model_support import _DEEPSEEK_ASSISTANT, _DEEPSEEK_USER
from transport import StudyError, payload, read_json, write_json


class DownloadChecks(unittest.TestCase):
    def setUp(self):
        self.cfg, self.registry = runner.load()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_download_falls_through_failures_and_uses_local_server(self):
        first, second, third, fourth = self.registry
        installed = [
            {"name": first["runtime_reference"], "digest": "a"*64},
            {"name": third["runtime_reference"].lower(), "digest": "c"*64},
        ]

        def inspect(endpoint, body=None):
            if endpoint == "/api/tags":
                return {"models": installed}
            self.assertEqual(endpoint, "/api/show")
            model = next(item for item in self.registry if item["runtime_reference"] == body["model"])
            return {"details": {"family": model["families"][0], "quantization_level": "Q4_K_M"}}

        from subprocess import CompletedProcess
        def pull(args, env, check):
            self.assertEqual(args[1], "pull")
            self.assertEqual(env["OLLAMA_HOST"], self.cfg["base_url"])
            if args[-1] == second["runtime_reference"]:
                return CompletedProcess(args, 1)
            self.assertEqual(args[-1], fourth["runtime_reference"])
            installed.append({"model": args[-1], "digest": "d"*64})
            return CompletedProcess(args, 0)

        from types import SimpleNamespace
        fake = SimpleNamespace(call=inspect)
        with patch("candidate_pilot.shutil.which", return_value="ollama"), patch("candidate_pilot.subprocess.run", side_effect=pull) as subprocess_run:
            self.assertEqual(candidate_pilot.download(self.root, self.cfg, self.registry, fake), 1)
        self.assertEqual(subprocess_run.call_count, 2)
        receipt = read_json(self.root / "results/downloads.json")["models"]
        self.assertEqual(receipt[second["id"]]["status"], "failed")
        self.assertEqual(receipt[fourth["id"]]["digest"], "d"*64)
        self.assertTrue((self.root / "model_locks/smollm3.json").exists())

    def test_screen_only_probes_the_three_selected_candidates(self):
        expected = ["apertus8", "smollm3", "deepseek8"]
        identities = {model_id: "a" * 64 for model_id in expected}
        preflight = {"ollama_version": "synthetic"}
        with (patch("candidate_pilot.Client") as client,
              patch("candidate_pilot.screen_preflight", return_value=(identities, preflight)) as probe,
              patch("candidate_pilot.runner.run", return_value=self.root) as run,
              patch("candidate_pilot.run_exit", return_value=0),
              patch("builtins.input", side_effect=AssertionError("No partial confirmation needed"))):
            self.assertEqual(candidate_pilot.screen(self.root, self.cfg, self.registry), 0)
        self.assertEqual([model["id"] for model in probe.call_args.args[2]], expected)
        run.assert_called_once_with(self.root, "bridge", client=client.return_value,
                                    screening_identities=identities, screening_preflight=preflight)

    def test_short_screen_can_record_partial_preflight(self):
        first, second = self.registry[:2]

        def probe(root, cfg, model, client):
            if model == second:
                raise StudyError("Invalid JSON")
            directory = root / "diagnostics" / model["id"]
            write_json(directory / "status.json", {"digest": "a"*64})
            return directory

        class Fake:
            def call(self, endpoint, body=None):
                return {"version": "synthetic"}

        with patch("candidate_pilot.driver_query"), patch("candidate_pilot.technical_check", side_effect=probe), patch("candidate_pilot.check_no_truncation"):
            identities, preflight = candidate_pilot.screen_preflight(self.root, self.cfg, [first, second], Fake())
        self.assertEqual(identities, {first["id"]: "a"*64})
        self.assertEqual(preflight["candidates"][second["id"]]["error"], "Invalid JSON")

    def test_deepseek_repair_uses_the_same_adapter_in_both_suites(self):
        from types import SimpleNamespace

        model = next(item for item in self.registry if item["id"] == "deepseek8")
        items = [{"role": "system", "content": "System instruction"}, {"role": "user", "content": "Choose"},
                 {"role": "assistant", "content": _DEEPSEEK_USER + "<think>bad reply</think>"},
                 {"role": "user", "content": "Repair the reply"}]
        endpoint, body = payload(model, self.cfg, items, 1)
        settings, _ = finish_step3.load_settings()
        run = SimpleNamespace(config=dict(settings, model=model["runtime_reference"]), metadata={}, notes=[])
        suite = finish_step3.FinishSuite(run, model, object())
        step3_endpoint, action = suite.payload(items, body["format"], 16384, 1)
        self.assertEqual(endpoint, step3_endpoint)
        self.assertEqual(endpoint, "/api/generate")
        self.assertEqual(body["format"], action["format"])
        self.assertEqual(body["prompt"], action["prompt"])
        self.assertEqual(body["prompt"].count(_DEEPSEEK_USER), 2)
        self.assertEqual(body["prompt"].count("<think>"), 1)
        self.assertTrue(body["prompt"].endswith(_DEEPSEEK_ASSISTANT + "<think>\n\n</think>\n\n"))

    def test_smollm_preamble_is_consistent_in_both_suites(self):
        model = next(m for m in self.registry if m["id"] == "smollm3")
        items = [{"role": "system", "content": "System instruction"}, {"role": "user", "content": "Choose"}]
        _, body = payload(model, self.cfg, items, 1)
        self.assertEqual(body["messages"][0]["content"], "/no_think\nSystem instruction")
        settings, _ = finish_step3.load_settings()
        from types import SimpleNamespace
        run = SimpleNamespace(config=dict(settings, model=model["runtime_reference"]), metadata={}, notes=[])
        suite = finish_step3.FinishSuite(run, model, object())
        _, action = suite.payload(items, {"type": "object"}, 16384, 1)
        self.assertEqual(action["messages"], body["messages"])
        self.assertEqual(items[0]["content"], "System instruction")
