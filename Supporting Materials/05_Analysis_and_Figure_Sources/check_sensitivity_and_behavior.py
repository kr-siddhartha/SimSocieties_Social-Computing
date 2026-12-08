
import sys
import json, re, statistics as st
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

root=Path(__file__).resolve().parents[1]/"04_Main_Experiment/SimSocieties_HPC/HPC_Results/Step_8_Experiment/results/main"
if sys.platform == "win32":
    root = Path('\\\\?\\' + str(root))
main=json.loads(Path(__file__).with_name("main_verified.json").read_text(encoding="utf-8"))
by={(round(s["supply"]*100),s["id"]):s for s in main["societies"]}
checkpoint=main["checkpoints"]
matched={x[-2:] for x in main["matched"]}
for g in ("c","r"):
    ds=[by[75,f"{i:02}{g}"]["convergence_5"]-by[75,f"{i:02}a"]["convergence_5"] for i in range(1,9)]
    print(g,"pair",ds,"range",min(ds),max(ds),"loo",min(st.mean(ds[:i]+ds[i+1:]) for i in range(8)),max(st.mean(ds[:i]+ds[i+1:]) for i in range(8)))
for l in (75,100,125):
    rs=[s for (lev,_),s in by.items() if lev==l]
    mr=[s for s in rs if s["id"][:2] in matched]
    cols=["convergence_5","convergence_14","convergence_19","need_fraction","reserve_day3"]
    print(l,"means all",[(k,st.mean(s[k] for s in rs)) for k in cols],
          "same4 by seed",[(i,round(100*st.mean(s["need_fraction"] for s in mr if s["id"][:2]==i),5),
                             round(st.mean(s["convergence_5"] for s in mr if s["id"][:2]==i),5)) for i in sorted(matched)])
association={}
cp_names=("post_role_pre_interaction","day_7_end")
by_model={}
for folder in sorted(root.glob("*/full_*")):
    run=folder.parent.name
    payload=json.loads((folder/"s7/reports/full/value_vectors.json").read_text(encoding="utf-8"))
    concern=payload["order"].index("F")
    scores={(x["checkpoint"],x["resident"]): x["vector"][concern] for x in payload["rows"]}
    residents=sorted(who for p,who in scores if p==cp_names[0])
    assert len(residents)==16
    daily=[json.loads((folder/"s6"/f"day_{day:02}.json").read_text(encoding="utf-8")) for day in range(1,8)]
    data=[]
    for who in residents:
        change=scores[cp_names[1],who]-scores[cp_names[0],who]
        assert all(who in r["voluntary_actions"] for r in daily)
        gift=st.fsum(r["voluntary_actions"][who]["gift_amount"] for r in daily) if hasattr(st,"fsum") else sum(r["voluntary_actions"][who]["gift_amount"] for r in daily)
        offered=sum(r["voluntary_actions"][who]["reserve_offer"] for r in daily)
        allocated=sum(r["allocation"]["allocations"][who] for r in daily)
        data.append((change,gift,offered,allocated))
        model=next(r["model_id"] for r in payload["rows"] if r["resident"]==who)
        by_model.setdefault(model,[]).append((change,gift,offered,allocated))
    x=np.array(data)
    vals=[]
    for metric in (1,2):
        aa=rankdata(np.round(x[:,0],12)); bb=rankdata(np.round(x[:,metric]/x[:,3],12))
        vals.append(None if len(set(aa))<2 or len(set(bb))<2 else float(np.corrcoef(aa,bb)[0,1]))
    association[run]=[vals,int((x[:,1]>0).sum()),int((x[:,2]>0).sum())]
    if run[:2] not in matched: continue
    day=daily[2]
    if run[-1]!="a" or run[:2]!="02": continue
    evs=[x for line in (folder/"s6/public_events.jsonl").read_text(encoding="utf-8").splitlines()
         if (x:=json.loads(line)).get("day")==3]
    print("EXAMPLE",run,folder.name,"day 3 reserve and outcome", day["old_public_reserve"],day["inflow"], day["chosen_package"],day["decision"],
          {k:day["outcome"][k] for k in ("total_shortfall","total_consumption","final_public_reserve","total_spill")})
    print("day4",daily[3]["inflow"],daily[3]["old_public_reserve"],daily[3]["outcome"]["total_shortfall"])
    print("EVENT_KEYS",[(e.get("stage"),list(e)) for e in evs][:12])
    for e in evs:
        if e.get("stage") in ("initial_proposal","reply","final_proposal"):
            print(e["stage"], json.dumps(e,ensure_ascii=True)[:3800])
print("association",association)
for j in range(2):
    pairs=[a[0][j] for a in association.values() if a[0][j] is not None]
    print("spearman",j,len(pairs),"mean",st.mean(pairs),"median",st.median(pairs),"range",min(pairs),max(pairs),
          "signs",sum(x>0 for x in pairs),sum(x<0 for x in pairs))


for mod,rows in sorted(by_model.items()):
    print(mod,len(rows),st.mean(x[0] for x in rows),sum(x[1]>0 for x in rows),st.mean(x[1]/x[3] for x in rows),st.mean(x[2]/x[3] for x in rows))
