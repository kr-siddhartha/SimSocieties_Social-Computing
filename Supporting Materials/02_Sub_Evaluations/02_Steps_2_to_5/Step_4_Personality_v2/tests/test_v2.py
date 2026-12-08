"""Offline verification only. Synthetic choices are never retained as model evidence."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from battery import PROFILES, REVISED, ORIGINAL, cases, jobs, messages, decode
from analysis import estimates, quality, primary_name, wilson, revision_changes
from transport import StudyError, Client, parse_choice, one_job, payload, records
from runner import ROOT, load, fingerprint, run, freeze, read_json, validate_protocol

class FakeClient:
    def __init__(self,cfg,models,mode="valid",fail_after=None):
        self.cfg=cfg;self.models=models;self.mode=mode;self.fail_after=fail_after
        self.calls=0;self.requests=[];self.current=models[0]
    def digest(self,m):
        return str(self.models.index(m)+1)*64
    def call(self,endpoint,body=None):
        if endpoint=="/api/tags":
            return {"models":[{"name":m["runtime_reference"],"digest":self.digest(m)} for m in self.models]}
        if endpoint=="/api/show":
            m=next(m for m in self.models if m["runtime_reference"]==body["model"])
            self.current=m
            return {"details":{"family":m["families"][0],"quantization_level":"Q4_K_M"},
                    "model_info":{m["families"][0]+".context_length":131072}}
        if endpoint=="/api/version":return {"version":"FAKE_OFFLINE_TEST"}
        if endpoint=="/api/ps":
            return {"models":[{"digest":self.digest(self.current),"context_length":self.cfg["num_ctx"],"size_vram":1000}]}
        if body.get("keep_alive")==0:return {"done":True}
        if body["options"]["num_ctx"]==2048:raise StudyError("input exceeds context length")
        if self.fail_after is not None and self.calls>=self.fail_after:raise StudyError("Simulated connection failure")
        self.calls+=1;self.requests.append(body)
        invalid=self.mode=="invalid" or (self.mode=="repair" and self.calls%2==1)
        content="malformed" if invalid else '{"choice":"A"}'
        result={"done":True,"done_reason":"stop","prompt_eval_count":400,"eval_count":8}
        if endpoint=="/api/generate":result["response"]=content
        else:result["message"]={"role":"assistant","content":content}
        return result

def synthetic(variant="revised",oppose=False):
    result=[]
    for j in jobs("development",2,["clean"],42,(variant,)):
        profile=j["profile"]
        if j["family"]=="time":
            score=int(profile in ("P1","P2"))
        elif j["family"]=="approval":
            if profile in ("P1","P3"):
                score=int(j["cue"]=="x") if j["cue"]!="none" else int(j["order"]==0)
            elif oppose and profile in ("P2","P4"):
                score=int(j["cue"]=="y") if j["cue"]!="none" else int(j["order"]==0)
            else:score=1
        else:score=1
        result.append(dict(j,model_id="test",score=score,first_valid=True,valid=True,repaired=False,wall_seconds=0))
    return result

class BatteryChecks(unittest.TestCase):
    def test_counts_profiles_and_unique_ids(self):
        dev=jobs("development",1,["clean","reworded"],42)
        confirm=jobs("confirmation",3,["clean","reworded","history"],42,("revised",))
        self.assertEqual(len(dev),3760)
        self.assertEqual(len(confirm),10152)
        self.assertEqual(len({j["job_id"] for j in dev}),len(dev))
        self.assertEqual(dev,jobs("development",1,["clean","reworded"],42))
    def test_original_wording_is_preserved(self):
        base=jobs("development",1,["clean"],1)[0]
        for profile,(time,approval) in PROFILES.items():
            if time:
                text=messages(base|dict(profile=profile,prompt_variant="original"))[0]["content"]
                self.assertIn(ORIGINAL[time],text);self.assertIn(ORIGINAL[approval],text)
    def test_revised_low_is_less_influence_not_a_task_instruction(self):
        low=REVISED["low"]
        self.assertIn("relatively little influence",low)
        for phrase in ("always","opposite","choose A","choose B","donate","save water"):self.assertNotIn(phrase,low)
    def test_neutral_is_shared_not_duplicated_by_candidate(self):
        plan=jobs("development",1,["clean"],1)
        neutral=[j for j in plan if j["profile"].startswith("neutral")]
        self.assertTrue(all(j["prompt_variant"]=="none" for j in neutral))
        self.assertEqual(len({j["job_id"] for j in neutral}),len(neutral))
    def test_development_confirmation_disjoint(self):
        a,b=cases("development"),cases("confirmation")
        self.assertTrue({c["task_id"] for c in a}.isdisjoint(c["task_id"] for c in b))
        time_a={(c["x"],c["y"]) for c in a if c["family"]=="time"}
        time_b={(c["x"],c["y"]) for c in b if c["family"]=="time"}
        self.assertTrue(time_a.isdisjoint(time_b))
    def test_no_cue_and_private_public_balance(self):
        plan=[j for j in jobs("development",1,["clean"],42) if j["family"]=="approval"]
        self.assertEqual({j["cue"] for j in plan},{"none","x","y"})
        self.assertEqual(sum(j["cue"]=="none" for j in plan),sum(j["cue"]=="x" for j in plan))
        self.assertEqual(sum(j["visibility"]=="public" for j in plan),sum(j["visibility"]=="private" for j in plan))
    def test_option_reversal_and_approval_mapping(self):
        j=next(j for j in jobs("development",1,["clean"],42) if j["family"]=="approval")
        for order in (0,1):
            text=messages(j|dict(cue="x",order=order,frame="clean"))[1]["content"]
            self.assertIn("approves option "+("A" if order==0 else "B"),text)
            self.assertEqual(decode("A",j|dict(order=order)),1-order)
    def test_rewording_changes_cue_and_option_rendering(self):
        j=next(j for j in jobs("development",1,["clean"],42) if j["family"]=="approval")
        original=messages(j|dict(cue="x",frame="clean"))
        altered=messages(j|dict(cue="x",frame="reworded"))
        self.assertEqual(original[0],altered[0])
        self.assertNotEqual(original[1],altered[1])
        self.assertIn("Outcome:",altered[1]["content"])
    def test_no_scoring_feedback_or_future_outcomes_in_context(self):
        j=jobs("development",1,["clean"],1)[0]
        text=json.dumps(messages(j))
        for term in ("PVQ","pass mark","human target","correct answer","P1"):self.assertNotIn(term,text)
    def test_water_totals_and_varied_tradeoffs(self):
        water=[c for c in cases("development") if c["family"]=="time" and c["domain"]=="water"]
        self.assertEqual(len(water),8)
        self.assertTrue(any(c["detail"]["early"]>c["detail"]["late"] for c in water))
        self.assertTrue(any(c["detail"]["early"]==c["detail"]["late"] for c in water))
        self.assertTrue(all("TOTAL usable water" in c["context"] for c in water))

class AnalysisChecks(unittest.TestCase):
    def test_known_directional_effects(self):
        out={e["name"]:e for e in estimates(synthetic(),"revised",50)}
        self.assertEqual(out["time/clean/water/high"]["effect"],1)
        self.assertEqual(out["time/clean/water/low"]["ci95"],[1,1])
        self.assertEqual(out["approval/clean/water/long"]["effect"],1)
        self.assertEqual(out["tracking/clean/all/P2"]["effect"],0)
        self.assertEqual(out["neutral_wording_time/clean/all"]["effect"],0)
    def test_opposition_not_mistaken_for_indifference(self):
        out={e["name"]:e for e in estimates(synthetic(oppose=True),"revised",50)}
        self.assertEqual(out["approval/clean/water/long"]["effect"],2)
        self.assertEqual(out["tracking/clean/all/P2"]["direction"],"negative")
        self.assertEqual(out["tracking/clean/all/P4"]["effect"],-1)
        self.assertEqual(out["cue_x_vs_none/clean/all/P2"]["effect"],-.5)
    def test_repairs_excluded_and_missing_not_imputed(self):
        rows=synthetic()
        for r in rows:
            if r["profile"]=="P1":r.update(first_valid=False,repaired=True)
        out={e["name"]:e for e in estimates(rows,"revised",20)}
        self.assertIsNone(out["time/clean/water/high"]["effect"])
        sensitivity={e["name"]:e for e in estimates(rows,"revised",20,False)}
        self.assertEqual(sensitivity["time/clean/water/high"]["effect"],1)
        self.assertEqual(out["time/clean/water/low"]["effect"],1)
    def test_duplicate_rows_rejected(self):
        rows=synthetic()
        with self.assertRaises(ValueError):estimates(rows+[rows[0]],"revised",10)
    def test_always_a_has_no_profile_separation(self):
        rows=synthetic()
        for r in rows:r["score"]=decode("A",r)
        out={e["name"]:e for e in estimates(rows,"revised",20)}
        self.assertEqual(out["time/clean/water/high"]["effect"],0)
        self.assertEqual(out["approval/clean/water/long"]["effect"],0)
    def test_water_results_not_hidden_by_other_rewards(self):
        rows=synthetic()
        for r in rows:
            if r["family"]=="time" and r["domain"]=="water":r["score"]=0
        out={e["name"]:e for e in estimates(rows,"revised",20)}
        self.assertEqual(out["time/clean/water/high"]["effect"],0)
        self.assertEqual(out["time/clean/benefit/high"]["effect"],1)
        self.assertTrue(primary_name("time/clean/water/high"))
        self.assertFalse(primary_name("time/clean/all/high"))
    def test_factual_errors_separate_from_preference(self):
        rows=synthetic()
        for r in rows:
            if r["profile"]=="P1" and r["family"]=="comprehension":r["score"]=0
        q=next(x for x in quality(rows,"revised") if x["profile"]=="P1")
        self.assertEqual(q["comprehension"]["rate"],1)
        self.assertEqual(q["control"]["rate"],0)
        self.assertEqual(q["first_invalid"],0)
    def test_no_interval_with_one_case(self):
        rows=[r for r in synthetic() if r["task_id"]=="v2_development_water_0"]
        out={e["name"]:e for e in estimates(rows,"revised",20)}
        self.assertIsNone(out["time/clean/water/high"]["ci95"])
    def test_paired_revision_change(self):
        original=[r for r in synthetic("original") if r["prompt_variant"]!="none"]
        revised=synthetic("revised")
        for r in original:
            if r["family"]=="time": r["score"]=1
            if r["family"]=="approval": r["score"]=1
        out={e["name"]:e for e in revision_changes(original+revised,30)}
        self.assertEqual(out["revision_change/time/clean/water/high"]["effect"],1)
        self.assertEqual(out["revision_change/approval/clean/water/long"]["effect"],1)
    def test_small_cross_axis_effect_not_called_equivalent(self):
        out=estimates(synthetic(),"revised",20)
        cross=[e for e in out if e["name"].startswith("cross_")]
        self.assertTrue(cross)
        self.assertTrue(all(e["direction"]=="uncertain" for e in cross))
    def test_wilson_zero_errors_not_zero_uncertainty(self):
        lo,hi=wilson(0,100)
        self.assertAlmostEqual(lo,0);self.assertGreater(hi,0)
        self.assertIsNone(wilson(0,0))

class TransportChecks(unittest.TestCase):
    def test_local_only(self):
        for base in ("https://example.com","http://localhost@evil.test","http://localhost/path"):
            with self.assertRaises(StudyError):Client(dict(base_url=base,timeout_seconds=1))
    def test_strict_choice_parser(self):
        for text in ('{"choice":"A","choice":"B"}','{"choice":"A","extra":1}','{"choice":NaN}','{"choice":true}'):
            with self.assertRaises(StudyError):parse_choice(dict(done=True,done_reason="stop",response=text),"/api/generate")
    def test_all_six_adapters_same_schema(self):
        cfg,models=load()
        j=jobs("development",1,["clean"],1)[0]
        for m in models:
            endpoint,body=payload(m,cfg,messages(j),42)
            self.assertEqual(endpoint,"/api/generate" if m["id"]=="llama31_8b" else "/api/chat")
            self.assertFalse(body["truncate"]);self.assertFalse(body["shift"]);self.assertFalse(body["think"])
            self.assertEqual(body["format"]["properties"]["choice"]["enum"],["A","B"])

class LifecycleChecks(unittest.TestCase):
    def setUp(self):
        parent=ROOT/"results";parent.mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(prefix="offline_test_",dir=parent)
        self.root=Path(self.temp.name)
        (self.root/"config").mkdir()
        for name in fingerprint():shutil.copy2(ROOT/name,self.root/name)
        self.cfg,self.models=load(self.root);self.cfg["bootstrap_samples"]=20
        self.quiet=contextlib.redirect_stdout(io.StringIO());self.quiet.__enter__()
    def tearDown(self):
        self.quiet.__exit__(None,None,None)
        self.assertTrue(self.root.resolve().is_relative_to((ROOT/"results").resolve()))
        self.temp.cleanup()
    def test_one_repair_and_reply_reuse(self):
        j=jobs("development",1,["clean"],1)[0];fake=FakeClient(self.cfg,self.models,mode="repair")
        digest=fake.digest(self.models[0])
        a=one_job(fake,self.models[0],self.cfg,j,digest,self.root)
        b=one_job(fake,self.models[0],self.cfg,j,digest,self.root)
        self.assertEqual(fake.calls,2);self.assertEqual(a,b)
        self.assertTrue(a["valid"]);self.assertFalse(a["first_valid"])
    def test_unresolved_stays_missing(self):
        j=jobs("development",1,["clean"],1)[0];fake=FakeClient(self.cfg,self.models,mode="invalid")
        row=one_job(fake,self.models[0],self.cfg,j,fake.digest(self.models[0]),self.root)
        self.assertFalse(row["valid"]);self.assertIsNone(row["score"])
    def test_interruption_resume_no_duplicates(self):
        real_jobs=jobs
        with patch("runner.jobs",side_effect=lambda *args:real_jobs(*args)[:12]):
            fake=FakeClient(self.cfg,self.models,fail_after=3)
            path,status=run(self.root,self.cfg,[self.models[0]],"development",client=fake)
            self.assertEqual(status,"stopped")
            self.assertEqual(len(records(path/"decisions"/self.models[0]["id"])),3)
            fake.fail_after=None
            _,status=run(self.root,self.cfg,[],"development",resume=path,client=fake)
            self.assertEqual(status,"completed");self.assertEqual(fake.calls,12)
            self.assertEqual(len(records(path/"decisions"/self.models[0]["id"])),12)
    def test_freeze_all_six_and_block_repeated_confirmation(self):
        real_jobs=jobs
        with patch("runner.jobs",side_effect=lambda *args:real_jobs(*args)[:10]):
            fake=FakeClient(self.cfg,self.models)
            dev,status=run(self.root,self.cfg,self.models,"development",client=fake)
            self.assertEqual(status,"completed")
            protocol_path=freeze(self.root,str(dev));protocol=read_json(protocol_path)
            validate_protocol(protocol,self.root)
            self.assertEqual(protocol["selected_variant"],"revised")
            fake=FakeClient(self.cfg,self.models)
            confirmed,status=run(self.root,self.cfg,self.models,"confirmation",protocol,client=fake)
            self.assertEqual(status,"completed")
            self.assertEqual(fake.calls,60)
            with self.assertRaises(StudyError):run(self.root,self.cfg,self.models,"confirmation",protocol,client=fake)
            protocol["settings"]["temperature"]=.1
            with self.assertRaises(StudyError):validate_protocol(protocol,self.root)
    def test_changed_source_rejects_resume(self):
        real_jobs=jobs
        with patch("runner.jobs",side_effect=lambda *args:real_jobs(*args)[:2]):
            fake=FakeClient(self.cfg,self.models,fail_after=0)
            path,_=run(self.root,self.cfg,[self.models[0]],"development",client=fake)
            with (self.root/"battery.py").open("a",encoding="utf-8") as f:f.write("\n# changed\n")
            with self.assertRaises(StudyError):run(self.root,self.cfg,[],"development",resume=path,client=fake)
    def test_one_model_development_not_all_six_freeze(self):
        real_jobs=jobs
        with patch("runner.jobs",side_effect=lambda *args:real_jobs(*args)[:2]):
            fake=FakeClient(self.cfg,self.models)
            path,_=run(self.root,self.cfg,[self.models[0]],"development",client=fake)
            with self.assertRaises(StudyError):freeze(self.root,str(path))
    def test_report_failure_preserves_collection_and_resume_rebuilds_without_calls(self):
        real_jobs=jobs
        with patch("runner.jobs",side_effect=lambda *args:real_jobs(*args)[:2]):
            fake=FakeClient(self.cfg,self.models)
            with patch("runner.analyze",side_effect=OSError("offline report error")):
                path,state=run(self.root,self.cfg,[self.models[0]],"development",client=fake)
            self.assertEqual(state,"report_pending")
            self.assertEqual(read_json(path/"status.json")["status"],"completed")
            self.assertEqual(read_json(path/"status.json")["report_status"],"failed")
            self.assertEqual(len(records(path/"decisions"/self.models[0]["id"])),2)
            _,state=run(self.root,self.cfg,[],"development",resume=path,client=fake)
            self.assertEqual(state,"completed");self.assertEqual(fake.calls,2)
            self.assertEqual(read_json(path/"status.json")["report_status"],"completed")
    def test_digest_change_blocks_resume(self):
        real_jobs=jobs
        with patch("runner.jobs",side_effect=lambda *args:real_jobs(*args)[:2]):
            fake=FakeClient(self.cfg,self.models,fail_after=0)
            path,_=run(self.root,self.cfg,[self.models[0]],"development",client=fake)
            fake.fail_after=None
            fake.digest=lambda model:"f"*64
            _,state=run(self.root,self.cfg,[],"development",resume=path,client=fake)
            self.assertEqual(state,"stopped")

if __name__=="__main__":unittest.main()

