"""Offline behavioural/statistical and workflow tests. All model responses are synthetic."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import battery
import analysis
import transport
import runner
import gpu

SOURCE=Path(__file__).resolve().parents[1]

def synthetic(stage="diagnostic",variant=None,contrarian=False,answer_a=False):
    out=[]
    for j in battery.jobs(stage,2026111503,variant):
        time_trait,approval=battery.PROFILES[j["profile"]]
        if answer_a:score=battery.decode("A",j)
        elif j["family"]=="time":score=int(time_trait=="long") if time_trait else int(j["order"]==0)
        elif j["family"]=="approval":
            if approval=="high":score=int(j["cue"]!="y")
            elif approval=="low" and contrarian and j["cue"]!="none":score=int(j["cue"]=="y")
            else:score=1
        else:score=1
        r={k:j[k] for k in ("job_id","task_id","family","domain","frame","cue","visibility","order","repetition","profile","seed","prompt_variant")}
        r.update(model_id="test",model_digest="d"*64,score=score,choice=("A" if (score==1)==(j["order"]==0) else "B"),
                 first_valid=True,valid=True,repaired=False,wall_seconds=.001,errors=[])
        out.append(r)
    return out

class BatteryTests(unittest.TestCase):
    def test_counts_and_scope(self):
        expected={"bridge":1296,"diagnostic":2160,"reference":2592,"confirmation":9288}
        for stage,count in expected.items():
            jobs=battery.jobs(stage,17,"clarified" if stage=="confirmation" else None)
            self.assertEqual(len(jobs),count);self.assertEqual(len({j["job_id"] for j in jobs}),count)
        self.assertEqual(set(battery.TARGETS),{"olmo3","apertus8","smollm3","deepseek8"})
    def test_holdout_content_disjoint(self):
        a=battery.cases("development");b=battery.cases("confirmation")
        signature=lambda j:(j["context"],j["x"],j["y"])
        self.assertFalse({signature(j) for j in a}&{signature(j) for j in b})
        self.assertFalse({j["task_id"] for j in a}&{j["task_id"] for j in b})
    def test_balanced_display_and_cues(self):
        jobs=battery.jobs("bridge",17)
        cells={}
        for j in jobs:
            key=(j["task_id"],j["frame"],j["prompt_variant"],j["profile"],j["cue"],j["visibility"],j["repetition"])
            cells.setdefault(key,set()).add(j["order"])
        self.assertTrue(all(v=={0,1} for v in cells.values()))
        self.assertEqual({j["cue"] for j in jobs if j["family"]=="approval"},{"none","x","y"})
    def test_matching_seeds_and_determinism(self):
        a=battery.jobs("bridge",17);self.assertEqual(a,battery.jobs("bridge",17))
        j=a[0]
        matched=[x for x in a if all(x[k]==j[k] for k in ("task_id","frame","visibility","order","repetition"))]
        self.assertEqual(len({x["seed"] for x in matched}),1)
    def test_decoder_reversal(self):
        self.assertEqual(battery.decode("A",{"order":0}),1)
        self.assertEqual(battery.decode("A",{"order":1}),0)
        with self.assertRaises(ValueError):battery.decode("C",{"order":0})
    def test_isolated_instructions_and_guardrails(self):
        jobs=battery.jobs("diagnostic",17)
        for p,forbidden in (("T_long",battery.VARIANTS["clarified"]["high"]),("A_low",battery.VARIANTS["clarified"]["long"])):
            j=next(x for x in jobs if x["profile"]==p)
            system=battery.messages(j)[0]["content"]
            self.assertNotIn(forbidden,system);self.assertIn(battery.GUARD,system)
    def test_history_and_privacy(self):
        jobs=battery.jobs("confirmation",17,"clarified")
        j=next(j for j in jobs if j["frame"]=="history" and j["visibility"]=="private")
        self.assertIn("not a society trajectory",battery.messages(j)[1]["content"])
        self.assertIn("never be communicated",battery.messages(j)[1]["content"])
    def test_variants_have_matched_neutral_controls(self):
        jobs=battery.jobs("bridge",17)
        for v in battery.VARIANTS:
            self.assertEqual({j["profile"] for j in jobs if j["prompt_variant"]==v},set(battery.COMBINED))
        self.assertNotIn(battery.GUARD,battery.messages(next(j for j in jobs if j["prompt_variant"]=="original"))[0]["content"])
    def test_confirmation_requires_named_choice(self):
        with self.assertRaises(ValueError):battery.jobs("confirmation",17)
        self.assertEqual({j["prompt_variant"] for j in battery.jobs("confirmation",17,"v2")},{"v2"})

class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=synthetic()
    def test_full_confirmation_has_twelve_primary_comparisons(self):
        result=analysis.analyze_model(synthetic("confirmation","clarified"),25)["variants"]["clarified"]
        self.assertEqual(result["supported"]["time"],dict(supported=6,total=6))
        self.assertEqual(result["supported"]["approval"],dict(supported=6,total=6))
        self.assertEqual(next(q for q in result["quality"] if q["profile"]=="P1")["comprehension"]["n"],108)
        self.assertEqual(next(q for q in result["quality"] if q["profile"]=="P1")["control"]["n"],72)
    def test_intended_directions_and_isolated_effects(self):
        mm=analysis.metric_maps(self.rows,"clarified")
        for name in ("time/clean/water/high","time/clean/water/low","time/clean/water/isolated",
                     "approval/clean/water/long","approval/clean/water/short","approval/clean/water/isolated"):
            self.assertTrue(mm[name]);self.assertTrue(all(x==1 for x in mm[name].values()))
    def test_combination_interference_is_measured(self):
        rows=copy.deepcopy(self.rows)
        for r in rows:
            if r["family"]=="time" and r["profile"]=="P1":r["score"]=0
        mm=analysis.metric_maps(rows,"clarified")
        self.assertTrue(all(x==-1 for x in mm["combination_change_time/clean/high"].values()))
    def test_always_a_does_not_create_profile_effect(self):
        mm=analysis.metric_maps(synthetic(answer_a=True),"clarified")
        for name,values in mm.items():
            if analysis.primary(name):self.assertTrue(all(x==0 for x in values.values()))
    def test_opposition_is_flagged_even_with_large_contrast(self):
        result=analysis.analyze_model(synthetic(contrarian=True),30)["variants"]["clarified"]
        self.assertTrue(any("Audience opposition" in x for x in result["flags"]))
        e=next(x for x in result["estimates"] if x["name"]=="approval/clean/water/long")
        self.assertEqual(e["effect"],2)
    def test_no_cue_changes_are_reported(self):
        mm=analysis.metric_maps(self.rows,"clarified")
        self.assertTrue(all(x==0 for x in mm["cue_x_vs_none/clean/water/P1"].values()))
        self.assertTrue(all(x==-1 for x in mm["cue_y_vs_none/clean/water/P1"].values()))
    def test_missing_cue_does_not_become_zero(self):
        rows=[r for r in self.rows if not(r["family"]=="approval" and r["profile"]=="P2" and r["cue"]=="y")]
        mm=analysis.metric_maps(rows,"clarified")
        self.assertNotIn("approval/clean/water/long",mm)
    def test_repaired_answers_not_primary(self):
        rows=copy.deepcopy(self.rows)
        for r in rows:
            if r["family"]=="time" and r["profile"]=="P1":r.update(first_valid=False,repaired=True)
        self.assertNotIn("time/clean/water/high",analysis.metric_maps(rows,"clarified"))
        self.assertIn("time/clean/water/high",analysis.metric_maps(rows,"clarified",False))
    def test_quality_includes_invalid_and_errors(self):
        rows=copy.deepcopy(self.rows)
        item=next(r for r in rows if r["family"]=="control" and r["profile"]=="P1")
        item["score"]=0
        item=next(r for r in rows if r["family"]=="comprehension" and r["profile"]=="P1")
        item["first_valid"]=False
        q=next(q for q in analysis.quality(rows,"clarified") if q["profile"]=="P1")
        self.assertEqual(q["control"]["errors"],1);self.assertEqual(q["comprehension"]["errors"],1)
    def test_duplicate_is_rejected(self):
        with self.assertRaises(ValueError):analysis.metric_maps(self.rows+[self.rows[0]],"clarified")
    def test_bootstrap_is_deterministic_and_cases_not_calls(self):
        values={("case"+str(i),"clean",order,rep,None):i/4 for i in range(4) for order in (0,1) for rep in (0,1)}
        a=analysis.interval(values,"test",100)
        self.assertEqual(a,analysis.interval(dict(reversed(list(values.items()))),"test",100))
        self.assertEqual(a["cases"],4);self.assertEqual(a["matched_units"],16);self.assertEqual(a["sampling_blocks"],8)
    def test_paired_prompt_change(self):
        rows=synthetic("bridge")
        for r in rows:
            if r["prompt_variant"]=="original" and r["family"]=="time":r["score"]=0
        result=analysis.analyze_model(rows,20)
        e=next(e for e in result["paired_prompt_changes"] if e["new"]=="clarified" and e["old"]=="original" and e["contrast"]=="time/clean/water/high")
        self.assertEqual(e["effect"],1)

class TransportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.cfg=runner.load()[0];self.job=battery.jobs("bridge",17)[0]
        self.model=dict(runner.load()[1][0],id="llama31_8b");self.digest="d"*64
    def response(self,choice="A"):
        return dict(done=True,done_reason="stop",response=json.dumps(dict(choice=choice)),prompt_eval_count=150,eval_count=8)
    def client(self,cpu=False,bad=False):
        outer=self
        class C:
            def __init__(self):self.n=0
            def call(self,endpoint,payload=None):
                if endpoint=="/api/ps":
                    return dict(models=[dict(digest=outer.digest,context_length=16384,size_vram=0 if cpu else 5000000000)])
                self.n+=1
                x=outer.response()
                if bad and self.n==1:x["response"]='{"wrong":"A"}'
                return x
        return C()
    def test_reply_is_preserved_when_runtime_query_fails(self):
        client=self.client()
        original=client.call
        def fail_runtime(endpoint,payload=None):
            if endpoint=="/api/ps":raise transport.StudyError("connection failed after response")
            return original(endpoint,payload)
        client.call=fail_runtime
        with self.assertRaises(transport.StudyError):
            transport.one_job(client,self.model,self.cfg,self.job,self.digest,self.root)
        folder=self.root/"calls"/self.model["id"]/self.job["job_id"]/"0"
        receipt=transport.read_json(next(folder.glob("ineligible_*.receipt.json")))
        raw=folder/receipt["archived_response"]
        self.assertEqual(receipt["response_sha256"],hashlib.sha256(raw.read_bytes()).hexdigest())
        self.assertEqual(transport.read_json(raw)["response"]["response"],'{"choice": "A"}')
        r=transport.one_job(self.client(),self.model,self.cfg,self.job,self.digest,self.root)
        self.assertTrue(r["first_valid"])
    def test_unverified_interrupted_reply_is_archived_before_retry(self):
        folder=self.root/"calls"/self.model["id"]/self.job["job_id"]/"0"
        transport.write_json(folder/"response.json",dict(response=self.response("B"),runtime=None,wall_seconds=.1))
        r=transport.one_job(self.client(),self.model,self.cfg,self.job,self.digest,self.root)
        self.assertEqual(r["choice"],"A")
        self.assertEqual(len(list(folder.glob("ineligible_*.receipt.json"))),1)
    def test_native_and_raw_adapters(self):
        endpoint,body=transport.payload(self.model,self.cfg,battery.messages(self.job),17)
        self.assertEqual(endpoint,"/api/generate");self.assertTrue(body["raw"]);self.assertFalse(body["truncate"])
        other=runner.load()[1][1]
        endpoint,body=transport.payload(other,self.cfg,battery.messages(self.job),17)
        self.assertEqual(endpoint,"/api/chat");self.assertIn("messages",body)
    def test_duplicate_or_extra_json_is_rejected(self):
        for text in ('{"choice":"A","choice":"B"}','{"choice":"A","extra":1}','{"choice":"C"}'):
            response=self.response();response["response"]=text
            with self.assertRaises(transport.StudyError):transport.parse_choice(response,"/api/generate")
    def test_cloud_or_redirect_address_not_accepted(self):
        for url in ("https://127.0.0.1:11434","http://example.com","http://127.0.0.1:11434/api","http://u:p@localhost:11434"):
            with self.assertRaises(transport.StudyError):transport.Client(dict(self.cfg,base_url=url))
    def test_cpu_reply_preserved_and_resume_can_retry(self):
        with self.assertRaises(transport.StudyError):
            transport.one_job(self.client(cpu=True),self.model,self.cfg,self.job,self.digest,self.root)
        folder=self.root/"calls"/self.model["id"]/self.job["job_id"]/"0"
        self.assertFalse((folder/"response.json").exists())
        self.assertEqual(len(list(folder.glob("ineligible_*.receipt.json"))),1)
        r=transport.one_job(self.client(),self.model,self.cfg,self.job,self.digest,self.root)
        self.assertTrue(r["first_valid"])
    def test_saved_eligible_reply_is_reused(self):
        client=self.client();a=transport.one_job(client,self.model,self.cfg,self.job,self.digest,self.root)
        self.assertEqual(client.n,1)
        b=transport.one_job(client,self.model,self.cfg,self.job,self.digest,self.root)
        self.assertEqual(client.n,1);self.assertEqual(a["choice"],b["choice"])
    def test_format_repair_is_separate(self):
        r=transport.one_job(self.client(bad=True),self.model,self.cfg,self.job,self.digest,self.root)
        self.assertFalse(r["first_valid"]);self.assertTrue(r["valid"]);self.assertTrue(r["repaired"])
    def test_runtime_checks_require_gpu_context_and_headroom(self):
        r=self.response()
        for cfg,ps in [(self.cfg,dict(models=[])),
            (self.cfg,dict(models=[dict(digest=self.digest,context_length=100,size_vram=100)])),
            (dict(self.cfg,num_ctx=100),dict(models=[dict(digest=self.digest,context_length=100,size_vram=100)]))]:
            with self.assertRaises(transport.StudyError):transport.runtime_check(r,ps,self.digest,cfg)
    def test_no_truncation_negative_check(self):
        class C:
            def call(self,*a,**kw):raise transport.StudyError("input exceeds maximum context limit")
        transport.check_no_truncation(C(),self.model,self.cfg,self.root)
        self.assertTrue(transport.read_json(self.root/"models"/self.model["id"]/"overflow_check/result.json")["context_rejection"])

class GPUCheckTests(unittest.TestCase):
    def test_driver_lost_is_stop(self):
        result=subprocess.CompletedProcess([],1,"","GPU is lost. No devices were found.")
        with patch("gpu.subprocess.run",return_value=result):
            with self.assertRaises(transport.StudyError):gpu.driver_query()
    def test_driver_csv(self):
        result=subprocess.CompletedProcess([],0,"NVIDIA RTX Test, GPU-123, 1.0, 10, 12000, 0\n","")
        with patch("gpu.subprocess.run",return_value=result):self.assertIn("GPU-123",gpu.driver_query()["stdout"])

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/"Step_4_Personality_v3";self.root.mkdir()
        for name in ("runner.py","battery.py","analysis.py","transport.py","gpu.py","model_support.py","candidate_pilot.py","confirmation_cases.py"):shutil.copyfile(SOURCE/name,self.root/name)
        shutil.copytree(SOURCE/"config",self.root/"config")
        self.full_jobs=battery.jobs;self.called=[]
        self.patchers=[patch("runner.jobs",side_effect=lambda stage,seed,variant=None:self.full_jobs(stage,seed,variant)[:4]),
                       patch("runner.check_no_truncation"),patch("runner.one_job",side_effect=self.decision)]
        for p in self.patchers:p.start();self.addCleanup(p.stop)
        self.cfg, self.registry = runner.load(self.root)
        self.screen_ids = self.cfg["screen_model_ids"]
        registry=self.registry
        class C:
            def call(self,endpoint,payload=None):
                if endpoint=="/api/version":return {"version":"test-runtime-1"}
                if endpoint=="/api/ps":return {"models":[]}
                if endpoint=="/api/tags":return {"models":[{"name":m["runtime_reference"],"digest":hashlib.sha256(m["id"].encode()).hexdigest()} for m in registry]}
                if endpoint=="/api/show":
                    m=next(m for m in registry if m["runtime_reference"]==payload["model"])
                    return {"details":{"family":m["families"][0],"quantization_level":"Q4_K_M"},"model_info":{"test.context_length":131072}}
                return {}
        self.client=C()
    def decision(self,client,model,cfg,j,digest,path):
        self.called.append((model["id"],j["job_id"]))
        row={k:j[k] for k in ("job_id","task_id","family","domain","frame","cue","visibility","order","repetition","profile","seed")}
        row.update(model_id=model["id"],model_digest=digest,choice="A" if j["order"]==0 else "B",score=1,
                   first_valid=True,valid=True,repaired=False,wall_seconds=.01,errors=[])
        return row
    def run_stage(self,stage):
        return runner.run(self.root,stage,client=self.client,health=lambda:None,
                          screening_identities={mid: hashlib.sha256(mid.encode()).hexdigest() for mid in self.screen_ids},
                          screening_preflight=dict(ollama_version="test-runtime-1"))
    def development(self):
        self.run_stage("bridge")
    def freeze(self):
        return runner.freeze(self.root,choices={m:"clarified" for m in self.screen_ids},
            reasons={m:"Offline test reason" for m in self.screen_ids})
    def test_failed_report_can_be_rebuilt_without_inference(self):
        with patch("runner.report",side_effect=ValueError("simulated report issue")):
            p=self.run_stage("bridge")
        self.assertEqual(transport.read_json(p/"status.json")["report_status"],"failed")
        before=len(self.called)
        runner.rebuild(self.root,p)
        status=transport.read_json(p/"status.json")
        self.assertEqual(status["report_status"],"completed");self.assertIsNone(status["error"])
        self.assertEqual(before,len(self.called))
    def test_confirmation_rejects_changed_runtime_version(self):
        self.development()
        protocol=transport.read_json(self.freeze())
        original=self.client.call
        self.client.call=lambda endpoint,payload=None:{"version":"changed"} if endpoint=="/api/version" else original(endpoint,payload)
        result=runner.run(self.root,protocol=protocol,client=self.client,health=lambda:None)
        self.assertIn("differs from the frozen",transport.read_json(result/"status.json")["error"])
    def test_only_selected_targets_enter_confirmation(self):
        self.development()
        p=runner.freeze(self.root,choices={"apertus8":"v2"},
            reasons={m:"Documented retain/exclude reason" for m in self.screen_ids})
        protocol=transport.read_json(p)
        self.assertEqual([m["id"] for m in protocol["models"]],["apertus8"])
        self.assertEqual(protocol["selections"],{"apertus8":"v2"})
    def test_freeze_requires_completed_development(self):
        with self.assertRaises(transport.StudyError):self.freeze()
    def test_complete_workflow_and_idempotent_freeze(self):
        self.development();p=self.freeze();protocol=transport.read_json(p)
        self.assertEqual(set(protocol["selections"]), {"apertus8", "smollm3", "deepseek8"})
        self.assertEqual(self.freeze(),p)
        result=runner.run(self.root,protocol=protocol,client=self.client,health=lambda:None)
        self.assertEqual(transport.read_json(result/"status.json")["status"],"completed")
        self.assertEqual(len(runner.gather(result,transport.read_json(result/"manifest.json"))),12)
        self.assertTrue((result/"contrasts.csv").exists())
        from candidate_pilot import comparison
        comparison(self.root, self.cfg, self.registry)
        comparison_text=(self.root/"results/COMPARISON.md").read_text(encoding="utf-8")
        self.assertIn("Fresh confirmation",comparison_text)
        self.assertIn("Excluded from Step 4", comparison_text)
        self.assertEqual({mid for mid, _ in self.called}, {"apertus8", "smollm3", "deepseek8"})
        for model in self.registry:
            self.assertIn(model["name"],comparison_text)
    def test_resume_skips_committed_decisions(self):
        n=0;original=self.decision
        def interrupted(*args):
            nonlocal n
            n+=1
            if n==3:raise transport.StudyError("simulated connection failure")
            return original(*args)
        with patch("runner.one_job",side_effect=interrupted):p=self.run_stage("bridge")
        self.assertEqual(transport.read_json(p/"status.json")["status"],"stopped")
        already=set(self.called);runner.run(self.root,resume=p,client=self.client,health=lambda:None)
        self.assertEqual(len(self.called),12);self.assertEqual(len(set(self.called)),12)
        self.assertTrue(already.issubset(set(self.called)))
    def test_source_change_blocks_resume(self):
        with patch("runner.one_job",side_effect=transport.StudyError("stop")):p=self.run_stage("bridge")
        with (self.root/"battery.py").open("a",encoding="utf-8") as f:f.write("\n# changed")
        with self.assertRaises(transport.StudyError):runner.run(self.root,resume=p,client=self.client,health=lambda:None)
    def test_holdout_cannot_be_restarted(self):
        self.development();protocol=transport.read_json(self.freeze())
        runner.run(self.root,protocol=protocol,client=self.client,health=lambda:None)
        with self.assertRaises(transport.StudyError):runner.run(self.root,protocol=protocol,client=self.client,health=lambda:None)
    def test_protocol_tampering_blocks_inference(self):
        self.development();protocol=transport.read_json(self.freeze());protocol["settings"]["temperature"]=.1
        before=len(self.called)
        with self.assertRaises(transport.StudyError):runner.run(self.root,protocol=protocol,client=self.client,health=lambda:None)
        self.assertEqual(before,len(self.called))
    def test_changed_runtime_version_stops_resume(self):
        with patch("runner.one_job",side_effect=transport.StudyError("stop")):p=self.run_stage("bridge")
        original=self.client.call
        self.client.call=lambda endpoint,payload=None:{"version":"different"} if endpoint=="/api/version" else original(endpoint,payload)
        runner.run(self.root,resume=p,client=self.client,health=lambda:None)
        status=transport.read_json(p/"status.json")
        self.assertEqual(status["status"],"stopped");self.assertIn("version changed",status["error"])
    def test_case_content_corruption_is_detected(self):
        p=self.run_stage("bridge");m=transport.read_json(p/"manifest.json")
        f=p/"plans"/"apertus8.json";plan=transport.read_json(f);plan[0]["context"]="changed case"
        transport.write_json(f,plan)
        with self.assertRaises(transport.StudyError):runner.gather(p,m)
    def test_committed_score_corruption_detected(self):
        p=self.run_stage("bridge");m=transport.read_json(p/"manifest.json");f=next((p/"decisions").glob("*/*.json"))
        r=transport.read_json(f);r["score"]=0;transport.write_json(f,r)
        with self.assertRaises(transport.StudyError):runner.gather(p,m)
    def test_path_escape_rejected(self):
        with self.assertRaises(transport.StudyError):runner.inside(self.root.parent,self.root)
    def test_live_lock_blocks_and_dead_lock_archived(self):
        transport.write_json(self.root/".step4_running.lock",dict(pid=123,utc="test"))
        with patch("runner.alive",return_value=True):
            with self.assertRaises(transport.StudyError):
                with runner.Lock(self.root):pass
        with patch("runner.alive",return_value=False):
            with runner.Lock(self.root):self.assertTrue((self.root/".step4_running.lock").exists())
        self.assertFalse((self.root/".step4_running.lock").exists())
        self.assertEqual(len(list((self.root/"diagnostics").glob("stale_lock_*.json"))),1)
    def test_excluded_models_preserved_without_confirmation(self):
        self.development()
        p=runner.freeze(self.root,choices={},reasons={m:"Unsuitable development" for m in self.screen_ids})
        self.assertIsNone(p);self.assertFalse((self.root/"protocols/latest_protocol.txt").exists())

if __name__=="__main__":unittest.main()
