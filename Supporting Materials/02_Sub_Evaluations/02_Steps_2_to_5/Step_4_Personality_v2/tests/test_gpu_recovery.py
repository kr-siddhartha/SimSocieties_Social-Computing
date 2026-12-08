"""Offline recovery checks; GPU/model calls are mocked and all fixtures are temporary."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import Mock,patch
from battery import jobs,cases,messages
from transport import StudyError,payload,sha,write_json
import runner
import gpu_recovery as recovery

ROOT=Path(__file__).resolve().parents[1]

class DriverChecks(unittest.TestCase):
    def test_lost_gpu_is_blocked(self):
        result=subprocess.CompletedProcess([],1,"GPU is lost. Reboot the system to recover this GPU","")
        with patch("gpu_recovery.subprocess.run",return_value=result):
            with self.assertRaises(StudyError):recovery.driver_query()
    def test_healthy_gpu_is_recognized(self):
        result=subprocess.CompletedProcess([],0,"NVIDIA Test GPU, GPU-test-uuid, 999.0, 200, 12000, 10\n","")
        with patch("gpu_recovery.subprocess.run",return_value=result):
            self.assertEqual(recovery.driver_query()["gpus"][0]["name"],"NVIDIA Test GPU")

class RecoveryChecks(unittest.TestCase):
    def setUp(self):
        parent=ROOT/"results";parent.mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(prefix="offline_test_recovery_",dir=parent)
        self.root=Path(self.temp.name)
        (self.root/"config").mkdir()
        for name in runner.fingerprint(ROOT):
            shutil.copy2(ROOT/name,self.root/name)
        self.cfg,self.models=runner.load(self.root)
        self.path=self.root/"results"/"confirmation_OFFLINE_FIXTURE"
        self.path.mkdir(parents=True)
        self.plan=jobs("confirmation",3,["clean","reworded","history"],self.cfg["base_seed"],("revised",))[:2]
        self.model=self.models[0];self.digest="a"*64;self.job=self.plan[0]
        protocol=dict(source_hashes=runner.fingerprint(self.root),
            confirmation_cases_sha256=sha(cases("confirmation")),settings=self.cfg,models=self.models,
            schedule_sha256=sha(self.plan),digests={m["id"]:self.digest for m in self.models})
        protocol["seal"]=sha(protocol)
        self.manifest=dict(stage="confirmation",source_hashes=runner.fingerprint(self.root),settings=self.cfg,
            models=self.models,protocol=protocol,schedule_sha256=sha(self.plan),digests={self.model["id"]:self.digest})
        write_json(self.path/"manifest.json",self.manifest)
        write_json(self.path/"schedule.json",self.plan)
        write_json(self.path/"status.json",dict(status="stopped",error="GPU residency required; runtime reported CPU-only execution"))
        self.raw=self.path/"calls"/self.model["id"]/self.job["job_id"]/"0"/"response.json"
        self.items=messages(self.job)
        endpoint,body=payload(self.model,self.cfg,self.items,self.job["seed"])
        write_json(self.raw.parent/"messages.json",self.items)
        write_json(self.raw.parent/"request.json",dict(endpoint=endpoint,payload=body))
        write_json(self.raw,dict(response={"response":'{"choice":"B"}'},wall_seconds=1,
            runtime={"models":[dict(digest=self.digest,size_vram=0)]}))
    def tearDown(self):
        self.assertTrue(self.root.resolve().is_relative_to((ROOT/"results").resolve()))
        self.temp.cleanup()
    def candidates(self):
        return recovery.rejected_candidates(self.path,self.manifest,self.plan)
    def test_archive_preserves_response_and_frozen_definition(self):
        before=recovery.file_hash(self.raw)
        manifest_hash=recovery.file_hash(self.path/"manifest.json")
        schedule_hash=recovery.file_hash(self.path/"schedule.json")
        batch=recovery.preserve_cpu_rejections(self.path,self.manifest,self.plan,self.candidates())
        receipt=json.loads((batch/"receipt.json").read_text(encoding="utf-8"))
        self.assertEqual(len(receipt["excluded"]),1)
        backup=self.path/receipt["excluded"][0]["archive_path"]
        self.assertEqual(recovery.file_hash(backup),before)
        self.assertFalse(self.raw.exists())
        self.assertEqual(recovery.file_hash(self.path/"manifest.json"),manifest_hash)
        self.assertEqual(recovery.file_hash(self.path/"schedule.json"),schedule_hash)
        self.assertTrue(receipt["excluded"][0]["cache_removed"])
    def test_committed_choice_is_never_changed(self):
        write_json(self.path/"decisions"/self.model["id"]/(self.job["job_id"]+".json"),{"choice":"B"})
        with self.assertRaises(StudyError):self.candidates()
        self.assertTrue(self.raw.exists())
    def test_gpu_eligible_cached_response_is_not_retried(self):
        write_json(self.raw,dict(runtime={"models":[dict(digest=self.digest,size_vram=1000)]}))
        with self.assertRaises(StudyError):self.candidates()
        self.assertTrue(self.raw.exists())
    def test_changed_request_is_rejected(self):
        req=json.loads((self.raw.parent/"request.json").read_text(encoding="utf-8"))
        req["payload"]["options"]["seed"]+=1
        write_json(self.raw.parent/"request.json",req)
        with self.assertRaises(StudyError):self.candidates()
    def test_failed_gpu_check_leaves_all_evidence_untouched(self):
        before=recovery.file_hash(self.raw)
        checker=Mock(side_effect=StudyError("GPU unavailable"));resumer=Mock()
        with self.assertRaises(StudyError):recovery.recover(self.path,self.root,checker,resumer)
        self.assertEqual(recovery.file_hash(self.raw),before)
        self.assertFalse((self.path/"recovery").exists())
        resumer.assert_not_called()
    def test_success_resumes_same_confirmation_once(self):
        checker=Mock();resumer=Mock(return_value=(self.path,"completed"))
        result=recovery.recover(self.path,self.root,checker,resumer)
        self.assertEqual(result,(self.path,"completed"))
        checker.assert_called_once()
        resumer.assert_called_once()
        self.assertEqual(resumer.call_args.kwargs["resume"],self.path)
        self.assertEqual(resumer.call_args.args[3],"confirmation")
        self.assertFalse(self.raw.exists())
    def test_changed_frozen_source_is_rejected(self):
        with (self.root/"battery.py").open("a",encoding="utf-8") as f:f.write("\n# altered\n")
        with self.assertRaises(StudyError):recovery.validate_target(self.path,self.root)
        self.assertTrue(self.raw.exists())
    def test_changed_frozen_protocol_is_rejected(self):
        self.manifest["protocol"]["settings"]=dict(self.cfg,temperature=.123)
        write_json(self.path/"manifest.json",self.manifest)
        with self.assertRaises(StudyError):recovery.validate_target(self.path,self.root)
    def test_real_probe_blocks_before_ollama_when_driver_is_lost(self):
        client=Mock()
        with patch("gpu_recovery.driver_query",side_effect=StudyError("GPU is lost")):
            with self.assertRaises(StudyError):
                recovery.technical_gpu_check(self.root,self.manifest,self.model,client)
        client.call.assert_not_called()
        self.assertTrue(self.raw.exists())
    def test_driver_healthy_but_cpu_probe_still_blocks(self):
        def reply(endpoint,body=None):
            if endpoint=="/api/tags":return {"models":[{"name":self.model["runtime_reference"],"digest":self.digest}]}
            if endpoint=="/api/show":return {"details":{"family":"llama","quantization_level":"Q4_K_M"},"model_info":{"llama.context_length":131072}}
            if endpoint=="/api/version":return {"version":"FAKE_OFFLINE_GPU_TEST"}
            if endpoint=="/api/generate":return {"done":True,"done_reason":"stop","response":'{"choice":"A"}',"prompt_eval_count":100}
            if endpoint=="/api/ps":return {"models":[{"digest":self.digest,"size_vram":0,"context_length":16384}]}
            raise AssertionError(endpoint)
        client=Mock();client.call.side_effect=reply
        with patch("gpu_recovery.driver_query",return_value={"gpus":[{"name":"OFFLINE_TEST_GPU"}]}):
            with self.assertRaises(StudyError):
                recovery.technical_gpu_check(self.root,self.manifest,self.model,client)
        self.assertTrue(self.raw.exists())
    def test_active_run_is_not_interfered_with(self):
        (self.root/".step4_running.lock").write_text("OFFLINE LOCK FIXTURE")
        checker=Mock();resumer=Mock()
        with self.assertRaises(StudyError):recovery.recover(self.path,self.root,checker,resumer)
        checker.assert_not_called();resumer.assert_not_called()
        self.assertTrue(self.raw.exists())

if __name__=="__main__":unittest.main()

