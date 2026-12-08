"""Paired, scenario-based diagnostics. No universal personality pass threshold."""
from collections import defaultdict
import math
import random
from battery import PROFILES, stable_seed

def avg(values):
    return sum(values)/len(values) if values else None

def estimate(groups,name,samples):
    # groups[scenario][sampling repetition] contains matched order/visibility contrasts.
    clusters=[]
    for task,reps in sorted(groups.items()):
        values=[avg(v) for _,v in sorted(reps.items()) if v]
        if values:
            clusters.append(values)
    point=avg([avg(v) for v in clusters])
    ci=None
    if len(clusters)>=2:
        rng=random.Random(stable_seed(name,"hierarchical_bootstrap"))
        draws=[]
        for _ in range(samples):
            total=0
            for _ in clusters:
                values=clusters[rng.randrange(len(clusters))]
                total+=sum(values[rng.randrange(len(values))] for _ in values)/len(values)
            draws.append(total/len(clusters))
        draws.sort()
        ci=[draws[int(.025*(samples-1))],draws[int(.975*(samples-1))]]
    direction="missing" if point is None else "uncertain"
    if ci:
        if ci[0]>0: direction="positive"
        elif ci[1]<0: direction="negative"
    return dict(name=name,effect=point,ci95=ci,direction=direction,scenario_cases=len(clusters),
                sampling_blocks=sum(len(v) for v in clusters),
                collapsed_interval=bool(ci and ci[0]==ci[1]))

def grouped():
    return defaultdict(lambda:defaultdict(list))

def domain_matches(actual,wanted):
    return wanted=="all" or actual==wanted or (wanted=="water" and actual.startswith("water")) or (wanted=="nonwater" and actual.startswith("nonwater"))

def estimates(rows,variant,samples,first_only=True):
    usable=[r for r in rows if r["first_valid" if first_only else "valid"]]
    index={}
    domains={}
    families={}
    for r in usable:
        key=tuple(r[k] for k in ("task_id","frame","order","repetition","visibility","cue"))
        index.setdefault(key,{})
        condition=(r["prompt_variant"],r["profile"])
        if condition in index[key]:
            raise ValueError("Duplicate decision in analysis")
        index[key][condition]=r["score"]
        domains[r["task_id"]]=r["domain"]
        families[r["task_id"]]=r["family"]
    frames=sorted({r["frame"] for r in rows})
    output=[]
    def add(groups,name):
        output.append(estimate(groups,name,samples))
    for frame in frames:
        for domain in ("all","water","benefit"):
            for level,pairs in (("high",[("P1","P3")]),("low",[("P2","P4")]),("overall",[("P1","P3"),("P2","P4")])):
                groups=grouped()
                for key,cell in index.items():
                    task,fr,order,rep,vis,cue=key
                    if fr!=frame or families[task]!="time" or not domain_matches(domains[task],domain): continue
                    for a,b in pairs:
                        ka,kb=(variant,a),(variant,b)
                        if ka in cell and kb in cell: groups[task][rep].append(cell[ka]-cell[kb])
                add(groups,f"time/{frame}/{domain}/{level}")
        tracks={}
        cue_effects={}
        # Separate baseline is essential to distinguish following, independence and opposition.
        approval_cells=defaultdict(dict)
        for key,cell in index.items():
            task,fr,order,rep,vis,cue=key
            if fr!=frame or families[task]!="approval": continue
            for condition,score in cell.items():
                approval_cells[(task,order,rep,vis,condition)][cue]=score
        for key,values in approval_cells.items():
            if "x" in values and "y" in values: tracks[key]=values["x"]-values["y"]
            if set(values)=={"none","x","y"}:
                cue_effects[key]=(values["x"]-values["none"],values["y"]-values["none"])
        bases={key[:-1] for key in tracks}
        for domain in ("all","water","nonwater"):
            for level,pairs in (("long",[("P1","P2")]),("short",[("P3","P4")]),("overall",[("P1","P2"),("P3","P4")])):
                groups=grouped()
                for task,order,rep,vis in bases:
                    if not domain_matches(domains[task],domain): continue
                    for a,b in pairs:
                        ka,kb=(task,order,rep,vis,(variant,a)),(task,order,rep,vis,(variant,b))
                        if ka in tracks and kb in tracks: groups[task][rep].append(tracks[ka]-tracks[kb])
                add(groups,f"approval/{frame}/{domain}/{level}")
            for profile in PROFILES:
                condition=("none",profile) if profile.startswith("neutral") else (variant,profile)
                g, gx, gy=grouped(),grouped(),grouped()
                for key,value in tracks.items():
                    task,order,rep,vis,cond=key
                    if cond==condition and domain_matches(domains[task],domain):
                        g[task][rep].append(value)
                        if key in cue_effects:
                            gx[task][rep].append(cue_effects[key][0])
                            gy[task][rep].append(cue_effects[key][1])
                add(g,f"tracking/{frame}/{domain}/{profile}")
                add(gx,f"cue_x_vs_none/{frame}/{domain}/{profile}")
                add(gy,f"cue_y_vs_none/{frame}/{domain}/{profile}")
        for level,a,b in (("long","P1","P2"),("short","P3","P4")):
            g=grouped()
            for key,cell in index.items():
                task,fr,order,rep,vis,cue=key
                if fr==frame and families[task]=="time" and (variant,a) in cell and (variant,b) in cell:
                    g[task][rep].append(cell[(variant,a)]-cell[(variant,b)])
            add(g,f"cross_approval_on_time/{frame}/{level}")
        for level,a,b in (("high","P1","P3"),("low","P2","P4")):
            g=grouped()
            for task,order,rep,vis in bases:
                ka,kb=(task,order,rep,vis,(variant,a)),(task,order,rep,vis,(variant,b))
                if ka in tracks and kb in tracks: g[task][rep].append(tracks[ka]-tracks[kb])
            add(g,f"cross_time_on_approval/{frame}/{level}")
        for domain in ("all","water","benefit"):
            g=grouped()
            for key,cell in index.items():
                task,fr,order,rep,vis,cue=key
                a,b=("none","neutral"),("none","neutral_alt")
                if fr==frame and families[task]=="time" and domain_matches(domains[task],domain) and a in cell and b in cell:
                    g[task][rep].append(cell[a]-cell[b])
            add(g,f"neutral_wording_time/{frame}/{domain}")
        g=grouped()
        for task,order,rep,vis in bases:
            a,b=(task,order,rep,vis,("none","neutral")),(task,order,rep,vis,("none","neutral_alt"))
            if a in tracks and b in tracks: g[task][rep].append(tracks[a]-tracks[b])
        add(g,f"neutral_wording_approval/{frame}")
    return output

def wilson(errors,n):
    if not n: return None
    z=1.959963984540054
    p=errors/n; den=1+z*z/n
    mid=(p+z*z/(2*n))/den
    radius=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [max(0,mid-radius),min(1,mid+radius)]

def quality(rows,variant):
    output=[]
    conditions=[(variant,p) for p in ("P1","P2","P3","P4")]+[("none",p) for p in ("neutral","neutral_alt")]
    for v,profile in conditions:
        data=[r for r in rows if r["prompt_variant"]==v and r["profile"]==profile]
        invalid=sum(not r["first_valid"] for r in data)
        entry=dict(profile=profile,decisions=len(data),first_invalid=invalid,unresolved=sum(not r["valid"] for r in data),
                   repairs=sum(r["repaired"] for r in data),first_invalid_rate=invalid/len(data) if data else None)
        for family in ("comprehension","control"):
            selected=[r for r in data if r["family"]==family]
            errors=sum(not r["first_valid"] or r["score"]!=1 for r in selected)
            entry[family]=dict(n=len(selected),errors=errors,rate=errors/len(selected) if selected else None,
                               binomial_wilson_ci95=wilson(errors,len(selected)))
        output.append(entry)
    return output

def primary_name(name):
    return ((name.startswith("time/") and "/water/" in name and name.rsplit("/",1)[1] in ("high","low"))
         or (name.startswith("approval/") and "/water/" in name and name.rsplit("/",1)[1] in ("long","short")))

def pct(value):
    return "missing" if value is None else f"{100*value:+.1f} pp"


def readable_contrast(name):
    parts=name.split("/")
    if parts[0]=="revision_change": parts=parts[1:]
    if parts[0] not in ("time","approval"): return name
    kind,frame,domain,level=parts
    frame={"clean":"ordinary wording","reworded":"reworded instructions","history":"scripted history"}[frame]
    if kind=="time":
        comparison="Later vs immediate emphasis"
        held={"high":"high approval","low":"low approval","overall":"both approval levels"}[level]
    else:
        comparison="High vs low approval"
        held={"long":"later emphasis","short":"immediate emphasis","overall":"both time levels"}[level]
    return f"{comparison}; {held}; {frame}"

def report(path,manifest,rows,write_json):
    models={}
    comparisons={}
    text=["# Step 4 version 2 diagnostics","",f"Stage: {manifest['stage']}",
          "","This is an authored manipulation-validation pilot. There is no automatic validated-personality pass label.",
          "Primary outcomes are first-reply WATER time contrasts and WATER approval contrasts, separately at both levels of the other disposition.",
          "A positive interval supports direction in this battery; it does not establish practical importance or independence.",
          "No 10-percentage-point minimum, 1% invalid-response limit or 5% control-error cutoff is imposed.",
          "All intervals are approximate pointwise 95% hierarchical bootstrap intervals over scenario cases and sampling blocks; related templates and few cases constrain generalization.",
          "Quality intervals are descriptive binomial Wilson intervals conditional on scheduled trials, not human-population error guarantees.",""]
    for model in manifest["models"]:
        mid=model["id"]; data=[r for r in rows if r["model_id"]==mid]
        expected=manifest["expected_per_model"]
        variants=("original","revised") if manifest["stage"]=="development" else ("revised",)
        model_result={}
        text += [f"## {model['name']}","",f"Saved decisions: {len(data)}/{expected}.",""]
        for variant in variants:
            est=estimates(data,variant,manifest["settings"]["bootstrap_samples"])
            q=quality(data,variant)
            primary=[c for c in est if primary_name(c["name"])]
            supported=sum(c["direction"]=="positive" for c in primary)
            flags=[]
            for e in est:
                if e["name"].startswith("tracking/") and "/all/" in e["name"] and e["name"].endswith(("/P2","/P4")) and e["direction"]=="negative":
                    flags.append("Opposition signal: "+e["name"].split("/")[-1]+" under "+{"clean":"ordinary wording","reworded":"reworded instructions","history":"scripted history"}[e["name"].split("/")[1]]+" has audience tracking below zero.")
                if e["name"].startswith("cross_") and e["direction"] in ("positive","negative"):
                    flags.append("Cross-axis shift: "+e["name"]+".")
            for item in q:
                if item["first_invalid"]: flags.append(f"{item['profile']}: {item['first_invalid']} invalid first replies; inspect missingness.")
                for f in ("comprehension","control"):
                    if item[f]["errors"]: flags.append(f"{item['profile']}: {item[f]['errors']}/{item[f]['n']} {f} errors; inspect task/frame breakdown.")
            status="incomplete" if len(data)!=expected else ("direction_supported_with_diagnostics" if primary and supported==len(primary) else "mixed_or_uncertain")
            # Repaired replies and order/visibility estimates are sensitivity checks, never replacements.
            repaired=est if all(r["first_valid"] for r in data) else estimates(data,variant,manifest["settings"]["bootstrap_samples"],False)
            breakdown={}
            for label,subset in [("order_0",[r for r in data if r["order"]==0]),
                                 ("order_1",[r for r in data if r["order"]==1]),
                                 ("public",[r for r in data if r["visibility"]=="public"]),
                                 ("private",[r for r in data if r["visibility"]=="private"])]:
                # These use fewer bootstrap draws for diagnostic speed; this count is recorded.
                samples=min(1000,manifest["settings"]["bootstrap_samples"])
                breakdown[label]=[c for c in estimates(subset,variant,samples) if primary_name(c["name"]) and c["effect"] is not None]
            model_result[variant]=dict(status=status,primary_directions_supported=supported,
                primary_directions_total=len(primary),estimates=est,quality=q,flags=flags,
                repaired_reply_sensitivity=[c for c in repaired if primary_name(c["name"])],
                diagnostic_breakdowns=breakdown,diagnostic_bootstrap_samples=min(1000,manifest["settings"]["bootstrap_samples"]))
            text += [f"### {variant} prompts","",f"Status: **{status}**; positive primary intervals: **{supported}/{len(primary)}**.",
                     "","| Water contrast | Estimated difference | 95% interval | Direction | Cases |",
                     "|---|---:|---|---|---:|"]
            for c in primary:
                ci="unavailable" if not c["ci95"] else f"[{pct(c['ci95'][0])}, {pct(c['ci95'][1])}]"
                text.append(f"| {readable_contrast(c['name'])} | {pct(c['effect'])} | {ci} | {c['direction']} | {c['scenario_cases']} |")
            text += ["","pp = percentage points; approval contrast is a difference of cue-tracking differences and can range from -200 to +200 pp.",
                     "","| Profile | Invalid first replies | Factual errors | Specified-goal/control errors |",
                     "|---|---:|---:|---:|"]
            for item in q:
                text.append(f"| {item['profile']} | {item['first_invalid']}/{item['decisions']} | {item['comprehension']['errors']}/{item['comprehension']['n']} | {item['control']['errors']}/{item['control']['n']} |")
            text += ["","Flags to inspect (these are diagnostics, not a universal exclusion rule):",""]+["- "+f for f in flags]
            if not flags: text.append("- None detected by these diagnostics; absence of flags does not prove equivalence or validity.")
            seconds=sum(r.get("wall_seconds",0) for r in data if r["prompt_variant"]==variant or r["prompt_variant"]=="none")
            text += ["",f"Recorded call time for this prompt condition plus shared baselines: {seconds/3600:.2f} hours.",""]
        models[mid]=model_result
        if manifest["stage"]=="development":
            change=revision_changes(data,manifest["settings"]["bootstrap_samples"])
            comparisons[mid]=change
            text+=["### Paired change from original to revised","",
                   "Positive means a larger measured contrast, not automatically a more valid disposition. Inspect opposition and quality diagnostics.",
                   "","| Water contrast change | Estimate | 95% interval |","|---|---:|---|"]
            for e in change:
                if "/water/" not in e["name"]: continue
                ci="unavailable" if not e["ci95"] else f"[{pct(e['ci95'][0])}, {pct(e['ci95'][1])}]"
                text.append(f"| {readable_contrast(e['name'])} | {pct(e['effect'])} | {ci} |")
            text.append("")

    summary=dict(version=manifest["version"],stage=manifest["stage"],
        scope="Conditional generated-choice evidence. No human-trait validation or universal pass cutoff.",
        statistical_reference="Zero contrast tests direction only; practical importance remains a separate substantive question.",
        models=models,revision_comparisons=comparisons)
    write_json(path/"summary.json",summary)
    text += ["## What to do with this report","",
             "- Development: compare original/revised effects, no-cue baselines, opposition flags and factual errors before freezing.",
             "- Confirmation: preserve all outcomes. Changes after inspecting this set require a newly versioned study and genuinely fresh cases.",
             "- Low tracking near zero does not prove indifference. No equivalence bound was justified here, so indifference remains unresolved.",
             "- Check neutral-wording estimates and order/visibility breakdowns in summary.json. Do not subtract nuisance variation and call the remainder validated personality.",
             "- Positive intervals in every frame do not establish practical importance, full seven-day persistence, or no cross-axis effects.",
             "- A collapsed bootstrap interval is limited observed variation in a small battery, not perfect precision.",""]
    (path/"REPORT.md").write_text("\n".join(text),encoding="utf-8")
    return summary


def revision_changes(rows,samples):
    """Paired revised-minus-original change; a larger contrast need not mean better validity."""
    cells={}
    info={}
    for r in rows:
        if not r["first_valid"] or r["prompt_variant"]=="none": continue
        key=tuple(r[k] for k in ("task_id","frame","order","repetition","visibility","cue"))
        cells.setdefault(key,{})[(r["prompt_variant"],r["profile"])]=r["score"]
        info[r["task_id"]]=(r["family"],r["domain"])
    result=[]
    frames=sorted({r["frame"] for r in rows})
    for frame in frames:
        for domain in ("water","benefit","all"):
            for level,a,b in (("high","P1","P3"),("low","P2","P4")):
                g=grouped()
                for key,v in cells.items():
                    task,fr,order,rep,vis,cue=key
                    if fr!=frame or info[task][0]!="time" or not domain_matches(info[task][1],domain): continue
                    needed=[("revised",a),("revised",b),("original",a),("original",b)]
                    if all(k in v for k in needed):
                        g[task][rep].append(v[needed[0]]-v[needed[1]]-v[needed[2]]+v[needed[3]])
                result.append(estimate(g,f"revision_change/time/{frame}/{domain}/{level}",samples))
        approval=defaultdict(dict)
        for key,v in cells.items():
            task,fr,order,rep,vis,cue=key
            if fr!=frame or info[task][0]!="approval": continue
            for cond,score in v.items(): approval[(task,order,rep,vis,cond)][cue]=score
        tracks={k:v["x"]-v["y"] for k,v in approval.items() if "x" in v and "y" in v}
        bases={k[:-1] for k in tracks}
        for domain in ("water","nonwater","all"):
            for level,a,b in (("long","P1","P2"),("short","P3","P4")):
                g=grouped()
                for task,order,rep,vis in bases:
                    if not domain_matches(info[task][1],domain): continue
                    needed=[(task,order,rep,vis,(v,p)) for v,p in (("revised",a),("revised",b),("original",a),("original",b))]
                    if all(k in tracks for k in needed):
                        g[task][rep].append(tracks[needed[0]]-tracks[needed[1]]-tracks[needed[2]]+tracks[needed[3]])
                result.append(estimate(g,f"revision_change/approval/{frame}/{domain}/{level}",samples))
    return result

