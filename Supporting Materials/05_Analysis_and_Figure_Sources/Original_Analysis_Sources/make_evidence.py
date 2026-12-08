
import json, math
from pathlib import Path
from statistics import mean
from zipfile import ZipFile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

root=Path("paper")
fig=root/"figures"
tab=root/"tables"
for folder in (fig,tab): folder.mkdir(parents=True,exist_ok=True)
project=Path(r"C:/Siddhartha_Garvit_Social Computing")
hpc=project/"SimSocieties_HPC"
water=hpc/"HPC_Water_Results_20261204_140428/water_extension"
def read(p): return json.loads(p.read_text(encoding="utf-8"))
d=read(Path(r"C:/Users/Anvay 4/.codex/visualizations/2026/11/13/01a1d3a2-6f00-72c3-9c98-40f063ce940f/.final-main-analysis/main_verified.json"))
h=read(Path(r"C:/Users/Anvay 4/iCloudDrive/Desktop/Social Computing/SimSocieties_New_Version/Human_Reference/results/human_reference.json"))
p75=read(hpc/"HPC_Results/Step_8_Experiment/reports/main/summary.json")
pilot={75:read(hpc/"Step_8_Experiment/reports/pilot/summary.json")}
for l in (100,125): pilot[l]=read(water/"reports"/str(l)/"pilot/summary.json")
with ZipFile(project/"Social_Computing___Garvit___Siddharth.zip") as z:
    (root/"IEEEtran.cls").write_bytes(z.read("IEEEtran.cls"))
s=d["societies"]
cp=d["checkpoints"]
daily=d["daily_water"]
failed={(l,n): r for l,n,r in d["failures"]}
blocks=set(d["matched"])
L=(75,100,125)
G=("assembly","council","single_ruler")
name=dict(zip(G,("Assembly","Council","Single ruler")))
K=("universalism_concern","benevolence_caring","self_direction_action","security_societal","power_dominance")
V=("Universalism--concern","Benevolence--caring","Self-direction--action","Security--societal","Power--dominance")
P=("pre_role","post_role_pre_interaction","day_1_end","day_3_end","day_5_end","day_7_end")
PL=("Pre","Post","D1","D3","D5","D7")
assert len(s)==65 and len(cp)==390 and len(daily)==455 and len(failed)==7 and len(blocks)==4
assert all(r["n"]==16 for r in cp)
def key(r): return round(r["supply"]*100)
def cell(l,g=None,match=False):
    return [r for r in s if key(r)==l and g in (None,r["government"]) and (not match or r["block"] in blocks)]
def points(l,g,p,match=True):
    return [r for r in cp if key(r)==l and r["checkpoint"]==p and g in (None,r["government"]) and (not match or r["block"] in blocks)]
def m(r,k): return mean(x[k] for x in r)
def n(x): return f"{x:.3f}"
def d2(x): return f"{x:.2f}"
def q(x): return f"{100*x:.1f}"
def delta(x): return "$"+(f"{x:+.3f}" if abs(x)>=0.0005 else "0.000")+"$"
def lev(l): return str(l)+r"\%"
def save(k, rows):
    (tab/(k+".tex")).write_text("\n".join(" & ".join(map(str,row)) + r" \\" for row in rows)+"\n",encoding="utf-8")
save("primary", ([name[g],len(c),n(m(c,"distance_5_before")),n(m(c,"distance_5_day7")),delta(m(c,"convergence_5")),q(m(c,"need_fraction"))]
                 for g in G for c in (cell(75,g),)))
for match,target in ((True,"matched"),(False,"complete")):
    save(target,([lev(l),name[g],len(c),n(m(c,"distance_5_day7")),delta(m(c,"convergence_5")),q(m(c,"need_fraction")),d2(m(c,"shortfall_day4"))]
                 for l in L for g in G for c in (cell(l,g,match),)))
save("secondary",([lev(l),name[g],delta(m(c,"convergence_14")),delta(m(c,"convergence_19")),d2(m(c,"shortfall")),d2(m(c,"spill")),d2(m(c,"gift_water"))]
                 for l in L for g in G for c in (cell(l,g),)))
save("human",([v,delta(row["centered_mean"]),f'[{row["ci95_low"]:+.3f}, {row["ci95_high"]:+.3f}]',d2(row["cronbach_alpha_uncentered_items"])]
             for v,k in zip(V,K) for row in h["all_respondents"] if row["value_id"]==k))
idx={(key(r),r["id"]):r for r in s}
ids=[f"{n:02d}{g}" for n in range(1,9) for g in "acr"]
assert idx.keys()|failed.keys()=={(l,i) for l in L for i in ids}
save("runs",([i,*[f'{delta(idx[l,i]["convergence_5"])} / {q(idx[l,i]["need_fraction"])}' if (l,i) in idx else r"\textit{Stopped}" for l in L]] for i in ids))
save("pilots",([lev(l),name[g],n(r["distance_5_before"]),n(r["distance_5_day7"]),delta(r["convergence_5"]),q(r["need_fraction"]),d2(r["shortfall_day4"])]
               for l in L for g in G for r in pilot[l]["societies"] if r["government"]==g))
for l in L:
    rows=[]
    for g in G:
        for p,label in zip(P,PL):
            c=points(l,g,p)
            assert len(c)==4
            rows.append([name[g] if p==P[0] else "",label,*(delta(m(c,k)) for k in K)])
        rows.append(["","Change",*(delta(m(points(l,g,P[-1]),k)-m(points(l,g,P[1]),k)) for k in K)])
    save(f"vectors_{l}",rows)
save("primary_values",([name[g],*(delta(m(cell(75,g),"change_"+k)) for k in K)] for g in G))
def last(path):
    with path.open(encoding="utf-8") as f:
        for line in f: trailing=line
    return json.loads(trailing)
failrows=[]
for l,i in failed:
    attempt,=list((water/"results"/str(l)/"main"/i).glob("full_*"))
    action=last(attempt/"s6/actions_ANALYST.jsonl")
    call=last(attempt/"s6/model_calls_ANALYST.jsonl")
    assert (action["day"],action["stage"],action["agent_id"])==(call["day"],call["stage"],call["resident"])
    assert action["attempt"]==1 and not action["accepted"]
    ctx=next(x["public_view"] for line in (attempt/"s6/request_contexts_ANALYST.jsonl").read_text(encoding="utf-8").splitlines()
             if (x:=json.loads(line))["context_id"]==action["public_context_id"])
    r=action["raw_response"]
    if action["stage"]=="voluntary_action":
        category="Offer + gift"
        claim=r["reserve_offer"]+r["gift_amount"]
        limit=ctx["allocations"][action["agent_id"]]
    else:
        assert action["stage"]=="initial_proposal"
        category="Policy reserve"
        claim=r["policy"]["reserve_amount"]
        limit=min(ctx["available_water"],ctx["storage_capacity"])
    assert claim>limit+1e-12
    model=call["model_id"]
    short="DeepSeek" if model=="deepseek8" else "Granite" if model=="granite41_8b" else model
    failrows.append([lev(l),i,action["day"],action["agent_id"],short,category,f"{claim:.9g} / {limit:.9g}"])
save("failures",failrows)
print("Failures:",failrows,flush=True)

reference=d["reference"]
assert reference=={x["value_id"]:x["centered_mean"] for x in h["all_respondents"]}
ref713={x["value_id"]:x["centered_mean"] for x in h["paper_subset"]}
cp_idx={(key(r),r["id"],r["checkpoint"]):r for r in cp}
def distance(row,reference):
    return mean(abs(row[k]-reference[k]) for k in K)
observed=[]
drivers={k:[] for k in K}
for r in s:
    a=cp_idx[key(r),r["id"],P[1]]
    b=cp_idx[key(r),r["id"],P[-1]]
    old=distance(a,reference)-distance(b,reference)
    assert math.isclose(old,r["convergence_5"],abs_tol=1e-12)
    new=distance(a,ref713)-distance(b,ref713)
    observed.append((key(r),old,new))
    for k in K: drivers[k].append(abs(b[k]-reference[k])-abs(a[k]-reference[k]))
print("713 sensitivity",max(abs(reference[k]-ref713[k]) for k in K),max(abs(n-o) for _,o,n in observed),
      sum(o*n<0 for _,o,n in observed),{l:sum(n>0 for v,o,n in observed if v==l) for l in L})
print("Mean change in absolute gaps", {k:mean(v) for k,v in drivers.items()})
print("Same-state exact item agreement",sum(r["repeat_exact"] for r in s),sum(r["repeat_items"] for r in s),
      "mean absolute change in the five scores",m(s,"repeat_mean_gap"))
for x in p75["government_comparisons"]:
    if x["outcome"] in ("convergence_5","need_fraction"): print(x["comparison"],x["outcome"],[x[k] for k in ("mean","ci95_low","ci95_high")])
print("Matched",[(l, q(m(cell(l,match=True),"need_fraction")), delta(m(cell(l,match=True),"convergence_5"))) for l in L])

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"axes.titlesize":8.3,"axes.labelsize":8,
    "xtick.labelsize":7.4,"ytick.labelsize":7.4,"pdf.fonttype":42,"axes.spines.top":False,
    "axes.spines.right":False,"axes.edgecolor":"#72818d","axes.titleweight":"bold","grid.color":"#dbe3e6"})
C=("#006C68","#A63E2A","#3D56A0")
M=("o","s","D")
S=("-","--","-.")
def line(ax,j,x,y,label):
    return ax.plot(x,y,color=C[j],ls=S[j],lw=1.4,marker=M[j],ms=4,label=label)[0]
def format_axis(ax,**cfg):
    ax.set(**cfg)
    ax.set_axisbelow(True)
    ax.grid(axis="y",lw=.6)
def savefig(f,filename):
    f.savefig(fig/(filename+".pdf"),bbox_inches="tight",pad_inches=.045)
    plt.close(f)
f,ax=plt.subplots(figsize=(3.35,1.72))
for j,g in enumerate(G): line(ax,j,L,[100*m(cell(l,g,True),"need_fraction") for l in L],name[g])
format_axis(ax,xticks=L,xticklabels=("75%","100%","125%"),ylim=(48,90),ylabel="Weekly need met (%)",xlabel="Water supply")
ax.legend(loc="upper center",bbox_to_anchor=(.49,1.25),ncol=3,fontsize=7.2,handlelength=2.1,
          columnspacing=.8,handletextpad=.45,frameon=False)
savefig(f,"weekly-water")

f,axes=plt.subplots(1,2,figsize=(6.65,2.12),gridspec_kw={"wspace":.28})
for j,g in enumerate(G):
    line(axes[0],j,range(6),[m(points(75,g,p,False),"distance_5") for p in P],name[g])
    l=L[j]
    line(axes[1],j,range(1,8),[m([r for r in daily if key(r)==l and r["block"] in blocks and r["day"]==day],"shortfall") for day in range(1,8)],f"{l}% water")
format_axis(axes[0],title="(a) Five-value gap at 75% supply",xticks=range(6),xticklabels=PL,ylabel="Gap from reference",ylim=(.15,.45))
format_axis(axes[1],title="(b) Daily unmet water need",xticks=range(1,8),ylabel="Water units",xlabel="Simulated day",ylim=(0,15))
for ax,off in zip(axes,(.12,.23)):
    ax.legend(loc="upper center",bbox_to_anchor=(.54,-off),ncol=3,fontsize=7.1,
              handlelength=2.1,columnspacing=.8,handletextpad=.4,frameon=False)
savefig(f,"trajectories")



from matplotlib.lines import Line2D
f, axes = plt.subplots(1,3,figsize=(6.8,1.83),sharex=True,sharey=True,gridspec_kw={"wspace":.22})
for ax,l in zip(axes,L):
    a=points(l,None,P[1],True)
    z=points(l,None,P[-1],True)
    assert len(a)==len(z)==12
    start=[m(a,k)-reference[k] for k in K]
    end=[m(z,k)-reference[k] for k in K]
    for j in range(5):
        ax.plot([start[j],end[j]],[j,j],lw=1.35,color="#9aa9b2",zorder=1)
    ax.scatter(start,range(5),marker="o",s=20,color="#36579b",zorder=3)
    ax.scatter(end,range(5),marker="D",s=18,color="#9e3d2b",zorder=3)
    ax.axvline(0,color="#65727b",lw=.8,ls="--")
    ax.set(title=f"{l}% supply",xlim=(-.55,1.02),xticks=[-.5,0,.5,1],yticks=range(5))
    ax.grid(axis="x",lw=.5)
    ax.set_axisbelow(True)
axes[0].set_yticklabels(["Concern","Caring","Freedom","Security","Power"])
axes[0].invert_yaxis()
f.supxlabel("Mean centered score minus German reference",fontsize=8.5,x=.53,y=-.085)
f.legend(handles=[Line2D([0],[0],lw=0,marker="o",color="#36579b",label="After role disclosure"),
                  Line2D([0],[0],lw=0,marker="D",color="#9e3d2b",label="Day 7")],
         ncol=2,frameon=False,fontsize=8,loc="lower center",bbox_to_anchor=(.54,-.235),
         handletextpad=.3,columnspacing=1.6)
savefig(f,"value-profiles")

