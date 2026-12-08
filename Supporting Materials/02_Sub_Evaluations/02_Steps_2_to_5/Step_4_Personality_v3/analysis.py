"""Matched case-level diagnostics. Counts are not validated personality pass scores."""
import csv
import json
import math
import random
from collections import defaultdict
from battery import stable_seed, PROFILES

def mean(v):
    return sum(v)/len(v) if v else None

def interval(values_by_unit,name,samples):
    clusters=defaultdict(lambda:defaultdict(list))
    # Unit: task, frame, displayed order, repetition, visibility.
    for unit,value in sorted(values_by_unit.items(),key=lambda x:str(x[0])):
        clusters[unit[0]][unit[3]].append(value)
    groups=[[mean(v) for _,v in sorted(reps.items())] for _,reps in sorted(clusters.items())]
    point=mean([mean(v) for v in groups])
    ci=None
    if len(groups)>=2:
        rng=random.Random(stable_seed(name,"v3_bootstrap"))
        draws=[]
        for _ in range(samples):
            total=0
            for _ in groups:
                v=groups[rng.randrange(len(groups))]
                total+=sum(v[rng.randrange(len(v))] for _ in v)/len(v)
            draws.append(total/len(groups))
        draws.sort();ci=[draws[int(.025*(samples-1))],draws[int(.975*(samples-1))]]
    direction="missing" if point is None else "uncertain"
    if ci and ci[0]>1e-12: direction="positive"
    elif ci and ci[1]<-1e-12: direction="negative"
    return dict(name=name,effect=point,ci95=ci,direction=direction,cases=len(groups),
                matched_units=len(values_by_unit),sampling_blocks=sum(map(len,groups)),
                collapsed_interval=bool(ci and ci[0]==ci[1]))

def maps(rows,first=True):
    cells=defaultdict(lambda:defaultdict(dict));meta={}
    seen=set()
    for r in rows:
        key=tuple(r[k] for k in ("task_id","frame","order","repetition","visibility"))
        condition=(r["prompt_variant"],r["profile"])
        identity=(key,condition,r["cue"])
        if identity in seen: raise ValueError("Duplicate decision in analysis")
        seen.add(identity);meta[key]=(r["family"],r["domain"])
        if r["first_valid"] if first else r["valid"]:
            cells[key][condition][r["cue"]]=r["score"]
    return cells,meta

def metric_maps(rows,variant,first=True):
    cells,meta=maps(rows,first);out=defaultdict(dict)
    frames=sorted({r["frame"] for r in rows})
    def val(unit,profile):
        return cells[unit].get((variant,profile),{}).get(None)
    def cues(unit,profile):
        return cells[unit].get((variant,profile),{})
    def tracking(unit,profile):
        v=cues(unit,profile)
        return v["x"]-v["y"] if "x" in v and "y" in v else None
    def add(name,unit,value):
        if value is not None: out[name][unit]=value
    for unit in sorted(cells,key=str):
        task,frame,order,rep,vis=unit;family,domain=meta[unit]
        domains=("all","water") if domain.startswith("water") else ("all","benefit" if family=="time" else "nonwater")
        if family=="time":
            for label,a,b in (("high","P1","P3"),("low","P2","P4"),("isolated","T_long","T_short")):
                av,bv=val(unit,a),val(unit,b)
                if av is not None and bv is not None:
                    for d in domains: add(f"time/{frame}/{d}/{label}",unit,av-bv)
            for label,a,b in (("long","P1","P2"),("short","P3","P4")):
                av,bv=val(unit,a),val(unit,b)
                if av is not None and bv is not None: add(f"cross_approval_on_time/{frame}/{label}",unit,av-bv)
            av,bv=val(unit,"neutral"),val(unit,"neutral_alt")
            if av is not None and bv is not None:
                for d in domains: add(f"neutral_wording_time/{frame}/{d}",unit,av-bv)
        elif family=="approval":
            for label,a,b in (("long","P1","P2"),("short","P3","P4"),("isolated","A_high","A_low")):
                av,bv=tracking(unit,a),tracking(unit,b)
                if av is not None and bv is not None:
                    for d in domains: add(f"approval/{frame}/{d}/{label}",unit,av-bv)
            for profile in PROFILES:
                v=cues(unit,profile);track=tracking(unit,profile)
                for d in domains:
                    add(f"tracking/{frame}/{d}/{profile}",unit,track)
                    if all(k in v for k in ("none","x","y")):
                        add(f"cue_x_vs_none/{frame}/{d}/{profile}",unit,v["x"]-v["none"])
                        add(f"cue_y_vs_none/{frame}/{d}/{profile}",unit,v["y"]-v["none"])
            for label,a,b in (("high","P1","P3"),("low","P2","P4")):
                av,bv=tracking(unit,a),tracking(unit,b)
                if av is not None and bv is not None: add(f"cross_time_on_approval/{frame}/{label}",unit,av-bv)
    # Directly paired differences between the combined and isolated trait contrasts.
    for frame in frames:
        for family,levels in (("time",("high","low")),("approval",("long","short"))):
            isolated=out.get(f"{family}/{frame}/water/isolated",{})
            for level in levels:
                combined=out.get(f"{family}/{frame}/water/{level}",{})
                for unit in sorted(set(isolated)&set(combined),key=str):
                    add(f"combination_change_{family}/{frame}/{level}",unit,combined[unit]-isolated[unit])
    return dict(out)

def primary(name):
    p=name.split("/")
    return len(p)==4 and p[2]=="water" and (
        p[0]=="time" and p[3] in ("high","low") or
        p[0]=="approval" and p[3] in ("long","short"))

def quality(rows,variant):
    result=[]
    for profile in PROFILES:
        rr=[r for r in rows if r["prompt_variant"]==variant and r["profile"]==profile]
        if not rr: continue
        q=dict(profile=profile,decisions=len(rr),first_invalid=sum(not r["first_valid"] for r in rr),
               unresolved=sum(not r["valid"] for r in rr),repairs=sum(r["repaired"] for r in rr))
        for family in ("comprehension","control"):
            ss=[r for r in rr if r["family"]==family]
            errors=sum(not r["first_valid"] or r["score"]!=1 for r in ss)
            q[family]=dict(n=len(ss),errors=errors,rate=errors/len(ss) if ss else None)
        result.append(q)
    return result

def pct(x):
    return "missing" if x is None else f"{100*x:+.1f} pp"

def analyze_model(rows,samples):
    output={}
    variants=sorted({r["prompt_variant"] for r in rows})
    cached={}
    for variant in variants:
        mm=metric_maps(rows,variant);cached[variant]=mm
        ee=[dict(interval(values,variant+"/"+name,samples),name=name) for name,values in sorted(mm.items())]
        flags=[]
        for e in ee:
            name=e["name"]
            if name.startswith("tracking/") and "/water/" in name and name.endswith(("/P2","/P4")) and e["direction"]=="negative":
                flags.append("Audience opposition: "+name)
            if name.startswith("cross_") and e["direction"] in ("positive","negative"):
                flags.append("The other trait also changes this outcome: "+name)
            if name.startswith("combination_change_") and e["direction"] in ("positive","negative"):
                flags.append("Combined-versus-isolated difference: "+name)
        q=quality(rows,variant)
        for item in q:
            if item["first_invalid"]: flags.append(item["profile"]+": invalid first replies")
            for f in ("comprehension","control"):
                if item[f]["errors"]: flags.append(f"{item['profile']}: {item[f]['errors']}/{item[f]['n']} {f} errors")
        counts={}
        for family in ("time","approval"):
            pp=[e for e in ee if primary(e["name"]) and e["name"].startswith(family+"/")]
            counts[family]=dict(supported=sum(e["direction"]=="positive" for e in pp),total=len(pp))
        sensitivity=[]
        if any(not r["first_valid"] for r in rows if r["prompt_variant"]==variant):
            sensitivity=[interval(values,variant+"/repaired/"+name,samples)
                         for name,values in metric_maps(rows,variant,False).items() if primary(name)]
        breakdown={}
        for label,predicate in (("order_A_first",lambda u:u[2]==0),("order_B_first",lambda u:u[2]==1),
                                ("public",lambda u:u[4]=="public"),("private",lambda u:u[4]=="private")):
            breakdown[label]=[interval({u:x for u,x in vv.items() if predicate(u)},variant+"/"+label+"/"+name,min(1000,samples))
                              for name,vv in sorted(mm.items()) if primary(name) and any(predicate(u) for u in vv)]
        rates=[]
        for frame in sorted({r["frame"] for r in rows}):
            for profile in PROFILES:
                rr=[r for r in rows if r["prompt_variant"]==variant and r["profile"]==profile and
                    r["frame"]==frame and r["family"]=="time" and r["domain"]=="water" and r["first_valid"]]
                if rr: rates.append(dict(frame=frame,profile=profile,later_rate=mean([r["score"] for r in rr]),n=len(rr)))
        output[variant]=dict(estimates=ee,supported=counts,quality=q,flags=flags,
                             repaired_sensitivity=sensitivity,breakdowns=breakdown,time_water_rates=rates)
    changes=[]
    for old,new in (("original","v2"),("v2","clarified"),("original","clarified")):
        if old not in cached or new not in cached: continue
        for name in sorted(set(cached[old])&set(cached[new])):
            if not primary(name):continue
            a,b=cached[old][name],cached[new][name]
            paired={u:b[u]-a[u] for u in sorted(set(a)&set(b),key=str)}
            e=interval(paired,f"{new}_minus_{old}/{name}",samples);e.update(old=old,new=new,contrast=name);changes.append(e)
    return dict(variants=output,paired_prompt_changes=changes)

def report(path,manifest,rows,write_json):
    result=dict(version=manifest["version"],stage=manifest["stage"],models={},
                scope="Conditional generated-choice evidence; no automatic validated-personality pass.")
    text=["# Step 4 v3 results","",f"Stage: {manifest['stage']}","",
          "Development is exploratory. Confirmation concerns one frozen configuration per selected target model.",
          "The counts below support direction only; they are not accuracy, practical-size or personality pass marks.",
          "Intervals are approximate pointwise case/repetition bootstrap intervals, not simultaneous guarantees.",
          "Related scenarios, resource-based repetitions and scripted history constrain generalization.",
          "No equivalence, human personality, independence or seven-day persistence claim is established.",""]
    for model in manifest["models"]:
        mid=model["id"];rr=[r for r in rows if r["model_id"]==mid]
        expected=manifest["expected"][mid];res=analyze_model(rr,manifest["settings"]["bootstrap_samples"])
        res.update(saved=len(rr),expected=expected,complete=len(rr)==expected)
        result["models"][mid]=res
        text += [f"## {model['name']}","",f"Saved decisions: {len(rr)}/{expected}.",""]
        for variant,v in res["variants"].items():
            text += [f"### {variant} instructions","",
                     "Time direction: {supported}/{total}; approval direction: ".format(**v["supported"]["time"])+
                     "{supported}/{total}.".format(**v["supported"]["approval"]),"",
                     "| Water comparison | Difference | 95% interval | Direction | Cases |",
                     "|---|---:|---|---|---:|"]
            for e in v["estimates"]:
                if not primary(e["name"]) and not e["name"].endswith("/water/isolated"):continue
                ci="missing" if not e["ci95"] else "["+", ".join(pct(x) for x in e["ci95"])+"]"
                text.append(f"| {e['name']} | {pct(e['effect'])} | {ci} | {e['direction']} | {e['cases']} |")
            text += ["","pp = percentage points. Approval differences compare cue-tracking differences and can exceed 100 pp.","",
                     "| Profile | Invalid first | Factual errors | Goal/arithmetic errors |",
                     "|---|---:|---:|---:|"]
            for q in v["quality"]:
                text.append(f"| {q['profile']} | {q['first_invalid']}/{q['decisions']} | {q['comprehension']['errors']}/{q['comprehension']['n']} | {q['control']['errors']}/{q['control']['n']} |")
            text += ["","Inspect:"]+["- "+f for f in v["flags"]]
            if not v["flags"]:text.append("- No automatic flag here. This does not establish validity or indifference.")
            text += ["","Tracking, both cue-versus-no-cue effects, profile choice rates, combined/isolated differences, option-order and visibility details are in summary.json and contrasts.csv.",""]
        if res["paired_prompt_changes"]:
            text+=["### Matched prompt changes","","Positive means a larger contrast, not necessarily a more valid disposition.",
                   "","| Change | Comparison | Difference | 95% interval |","|---|---|---:|---|"]
            for e in res["paired_prompt_changes"]:
                ci="missing" if not e["ci95"] else "["+", ".join(pct(x) for x in e["ci95"])+"]"
                text.append(f"| {e['new']} minus {e['old']} | {e['contrast']} | {pct(e['effect'])} | {ci} |")
            text.append("")
    text+=["## Next decision","",
           "Review both traits, factual/control failures, audience opposition, combined-versus-isolated changes and uncertainty.",
           "Do not choose by the largest count alone. V3 does not automatically select a winner.",
           "If the development candidate is unsuitable, stop and discuss replacement; repeated confirmation attempts are blocked.",
           "Model-specific prompts compare model-plus-prompt configurations; they do not isolate the model effect.",
           "Keep v1/v2 and all v3 outcomes, including excluded models and unsuccessful prompts.",""]
    write_json(path/"summary.json",result)
    (path/"REPORT.md").write_text("\n".join(text),encoding="utf-8")
    fields=("model_id","model_digest","job_id","task_id","family","domain","frame","prompt_variant","profile",
            "cue","visibility","order","repetition","seed","choice","score","first_valid","valid","repaired","wall_seconds","errors")
    with (path/"decisions.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in rows:w.writerow({k:json.dumps(r[k]) if k=="errors" else r.get(k) for k in fields})
    with (path/"contrasts.csv").open("w",encoding="utf-8",newline="") as f:
        fields=("model_id","prompt_variant","name","effect","ci95_lower","ci95_upper","direction","cases","matched_units")
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for mid,res in result["models"].items():
            for variant,v in res["variants"].items():
                for e in v["estimates"]:
                    ci=e["ci95"] or [None,None]
                    w.writerow({k:dict(e,model_id=mid,prompt_variant=variant,ci95_lower=ci[0],ci95_upper=ci[1]).get(k) for k in fields})
    groups=defaultdict(list)
    for r in rows:
        key=tuple(r[k] for k in ("model_id","prompt_variant","profile","task_id","family","frame","order","cue","visibility"))
        groups[key].append(r)
    with (path/"case_diagnostics.csv").open("w",encoding="utf-8",newline="") as f:
        names=("model_id","prompt_variant","profile","task_id","family","frame","order","cue","visibility")
        w=csv.DictWriter(f,fieldnames=names+("n","first_valid","semantic_x_rate","quality_errors"));w.writeheader()
        for key,rr in sorted(groups.items(),key=lambda x:str(x[0])):
            valid=[r["score"] for r in rr if r["first_valid"]]
            w.writerow(dict(zip(names,key))|dict(n=len(rr),first_valid=len(valid),semantic_x_rate=mean(valid),
                         quality_errors=sum(not r["first_valid"] or r["score"]!=1 for r in rr) if key[4] in ("comprehension","control") else ""))
    return result
