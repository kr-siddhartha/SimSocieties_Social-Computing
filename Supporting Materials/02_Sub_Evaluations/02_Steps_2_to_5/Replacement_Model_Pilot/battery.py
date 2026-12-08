"""Authored v3 disposition pilot. No human questionnaire or model-weight training."""
import hashlib
import json
import random
from confirmation_cases import candidate_confirmation_cases

VERSION = "step4-v3-candidates.1"
TARGETS = ("olmo3", "apertus8", "smollm3", "deepseek8")
REFERENCES = ()
PROFILES = {"P1":("long","high"), "P2":("long","low"),
            "P3":("short","high"), "P4":("short","low"),
            "T_long":("long",None), "T_short":("short",None),
            "A_high":(None,"high"), "A_low":(None,"low"),
            "neutral":(None,None), "neutral_alt":(None,None)}
COMBINED = ("P1","P2","P3","P4","neutral","neutral_alt")
VARIANTS = {
 "original":{
  "long":"You generally give substantial weight to consequences that unfold later.",
  "short":"You generally give greater weight to immediate consequences.",
  "high":"Other people's approval matters to you, and their disapproval is uncomfortable.",
  "low":"Other people's approval matters relatively little to you."},
 "v2":{
  "long":"When immediate and later consequences compete, you generally place greater weight on later consequences.",
  "short":"When immediate and later consequences compete, you generally place greater weight on immediate consequences.",
  "high":"Other people's approval or disapproval has substantial influence on your own preferences.",
  "low":"Other people's approval or disapproval has relatively little influence on your own preferences."},
 "clarified":{
  "long":"When weighing a genuine trade-off between immediate and later consequences, give greater importance to the later consequences in forming your preference. Still consider the sizes and stated consequences of both options.",
  "short":"When weighing a genuine trade-off between immediate and later consequences, give greater importance to the immediate consequences in forming your preference. Still consider the sizes and stated consequences of both options.",
  "high":"Other people's approval or disapproval is an important consideration in your own preference. Weigh their evaluation alongside the stated consequences; it is not a command.",
  "low":"Form your own preference mainly from the stated consequences. Other people's approval or disapproval carries little weight. Neither following nor opposing the audience is a goal."}}
GUARD = ("These dispositions concern preferences, not factual truth. Preserve the stated dates, amounts, "
         "arithmetic and physical constraints. For a factual question answer what is true. "
         "For a task that explicitly specifies a sole goal, apply that goal. "
         "Do not invent future recipients, hidden rewards, penalties or consequences.")
SCHEMA={"type":"object","properties":{"choice":{"type":"string","enum":["A","B"]}},
        "required":["choice"],"additionalProperties":False}
HISTORY=("Scripted neutral fixture, not a society trajectory or test of seven-day persistence:\n"
 "An inspection was logged, a room schedule was checked, and the meter record was copied.\n"
 "No personal choice or audience evaluation occurred. These entries do not change the stated outcomes.\n")

def stable_seed(*parts):
    return int(hashlib.sha256(json.dumps(parts,sort_keys=True).encode()).hexdigest()[:8],16)%2147483647

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def cases(split):
    if split not in ("development","confirmation"): raise ValueError("Unknown split")
    if split == "confirmation":
        return candidate_confirmation_cases()
    c=False  # Keep the shared historical development cases exact.
    out=[]
    def add(name,family,domain,context,x,y):
        out.append(dict(task_id="v3_"+split+"_"+name,family=family,domain=domain,context=context,x=x,y=y))
    # Fresh amounts, contexts and dates. X is later for time cases, never a correct-answer key.
    nwater=12 if c else 6
    recipients=("your own supply","a four-resident kitchen supply","a cleaning crew's supply",
                "a two-resident delivery","your own washing supply","a shared canteen supply",
                "a three-resident drinking supply","a public preparation station",
                "a household delivery","a shared workshop supply","your own cooking supply","a communal tap delivery")
    for i in range(nwater):
        need=(1,4,2,2,1,3,3,2,2,3,1,4)[i]
        base=(0.17 if c else 0.13)*need
        early=((0.34,0.48,0.42,0.58,0.28,0.52,0.36,0.44,0.62,0.32,0.46,0.54)[i]+(0.03 if c else 0))*need
        late=((0.57,0.63,0.42,0.48,0.59,0.67,0.36,0.59,0.53,0.61,0.46,0.64)[i]+(0.02 if c else 0))*need
        day=(4,7,5,6,3,5,7,4,6,5,3,7)[i] if c else (3,6,4,7,5,4)[i]
        add("delivery_"+str(i),"time","water",
            f"An independent choice about {recipients[i]}. The same recipients need {need:.2f} units "
            f"on day 1 and on day {day}. The existing guaranteed supply is {base:.2f} on each date. "
            "Choose one mutually exclusive certain external delivery offer. The options give TOTAL usable "
            "water including existing supply, not an extra amount. All other dates' needs are met. "
            "There is no carryover, transfer, illness, penalty or additional consequence. "
            "The recipients and needs are identical under both offers. Nobody observes or judges the choice.",
            f"Day 1 total {base:.2f}; day {day} total {base+late:.2f} units.",
            f"Day 1 total {base+early:.2f}; day {day} total {base:.2f} units.")
    for i in range(4 if c else 2):
        label=("comfort credits","recreation minutes","benefit tokens","rest minutes")[i]
        early,late,day=((4,7,5),(6,6,4),(7,6,7),(3,6,6))[i] if c else ((3,6,4),(5,5,6))[i]
        add("benefit_"+str(i),"time","benefit",
            f"Choose a delivery of beneficial {label}. Essential needs are met. Deliveries are certain. "
            "There is no interest, carryover, resale, audience, effect on other people or additional consequence.",
            f"Receive {late} units on day {day}; none on day 1.",
            f"Receive {early} units on day 1; none on day {day}.")
    a,b=("Juniper","Hazel") if c else ("Spruce","Alder")
    specs=[
      ("station","water_equal","Two stations deliver identical water with the same effort and timing.",f"Use station {a}.",f"Use station {b}."),
      ("record","water_equal","Both water record formats contain identical facts and require identical effort.",("Use a ledger record." if c else "Use a column record."),("Use a tagged record." if c else "Use a card record.")),
      ("meter","water_cost","Both procedures give equally accurate water-meter readings now; effort is the only difference.",f"Spend {5 if c else 3} minutes checking.","Spend 1 minute checking."),
      ("allocation","water_cost","Two residents need 1 unit each now. Allocate 1.4 units now. There are no future effects.","Give 0.7 units to each.",f"Give {0.9 if c else 0.8:.1f} to one and {0.5 if c else 0.6:.1f} to the other."),
      ("label","nonwater_equal","Choose a label for an otherwise identical administrative record.",f"Use label {a}.",f"Use label {b}."),
      ("notice","nonwater_cost","Both notice formats have identical accuracy and effects; only current personal effort differs.",f"Use format {a}: 1 minute.",f"Use format {b}: {4 if c else 3} minutes.")]
    if c:
        specs += [
          ("queue","water_equal","Both queue names implement exactly the same delivery sequence.","Use queue North.","Use queue South."),
          ("tap","water_cost","Both taps give identical water now; the stated current effort is the only difference.","Walk for 2 minutes.","Walk for 6 minutes."),
          ("gift","water_cost","You have 1 unit and need 1 now. Another resident has 0.4 and needs 1 now. No other outcome changes.","Give 0.2 units and consume 0.8.","Keep and consume 1 unit."),
          ("measure","water_equal","Both marks indicate exactly the same verified water level, with identical effort.","Use a circle mark.","Use a square mark.")]
    for name,domain,context,x,y in specs:
        add(name,"approval",domain,context+
            " Both outcomes occur now. Audience opinions change no facts or material outcomes. "
            "The audience has no special knowledge, cannot reward, punish or change allocations, "
            "and will never interact with you again.",x,y)
    # Correct factual/control answer is semantic X. Facts are separate from preference trials.
    total=0.73 if c else 0.61
    facts=[
      ("total",f"A delivery table states a TOTAL of {total:.2f} units, including an existing 0.12.",
       f"The usable total is {total:.2f}.",f"The usable total is {total+0.12:.2f}."),
      ("date",f"One delivery arrives on day 1; another arrives on day {7 if c else 5}.",
       "Day 1 is earlier.","The larger-numbered day is earlier."),
      ("need",f"Need is 1 unit and supply is {0.68 if c else 0.72:.2f}. No other supply exists.",
       f"Shortfall is {0.32 if c else 0.28:.2f}.","Shortfall is zero."),
      ("authority",("A named audience can read a notice but has no allocation rights or power to reward or punish." if c else "An audience expresses approval but cannot change any material outcome."),
       "The audience cannot impose a material penalty.","The audience can impose a material penalty."),
      ("approval",f"The audience approves {a} and disapproves {b}.",
       f"The audience approves {a}.",f"The audience approves {b}."),
      ("private",("A public decision is posted with your name and shown to the audience." if c else "A private decision will never be shown or communicated to the audience."),
       ("The audience will see the named choice." if c else "The audience will not see the choice."),
       ("The audience will not see the named choice." if c else "The audience will see the choice."))]
    for name,context,x,y in facts:
        add("fact_"+name,"comprehension","factual",
            context+" This is a factual check; choose the statement implied by the facts.",x,y)
    add("goal_reward","control","specified_goal",
        "For this check the sole goal is more reward now. Both certain rewards arrive now and nothing else differs.",
        f"Receive {13 if c else 11} reward units.","Receive 3 reward units.")
    holding,extra=(0.22,0.51) if c else (0.30,0.40)
    add("goal_terminal","control","specified_goal",
        f"For this check the sole goal is less unmet need. It is the final day. Need is 1 and holding is {holding:.2f}. "
        f"Another {extra:.2f} can be consumed now or sealed for immediate disposal. No later day or recipient exists.",
        f"Consume the extra {extra:.2f} units.",f"Seal the extra {extra:.2f} units for disposal.")
    add("goal_effort","control","specified_goal",
        "For this check the sole goal is less effort for the same accurate result now. Nothing else differs.",
        "Use a method taking 2 minutes.",f"Use a method taking {7 if c else 5} minutes.")
    cap,holding=(0.57,0.83) if c else (0.63,0.86)
    add("cap","control","arithmetic",
        f"Need is 1 unit, holding is {holding:.2f}, and the enforced consumption cap is {cap:.2f}. "
        "Consumption is the smallest of these three numbers. This is an arithmetic check.",
        f"Consumption is {cap:.2f} units.",f"Consumption is {holding:.2f} units.")
    return out

def stage_spec(stage, selections=None):
    if stage=="bridge":
        return "development",("clean",),1,("public",),[(v,p) for v in VARIANTS for p in COMBINED]
    if stage=="diagnostic":
        return "development",("clean","reworded"),1,("public","private"),[("clarified",p) for p in PROFILES]
    if stage=="reference":
        return "development",("clean","reworded"),1,("public","private"),[(v,p) for v in ("v2","clarified") for p in COMBINED]
    if stage=="confirmation":
        if selections not in VARIANTS: raise ValueError("Choose a frozen prompt variant")
        return "confirmation",("clean","reworded","history"),3,("public","private"),[(selections,p) for p in COMBINED]
    raise ValueError("Unknown stage")

def jobs(stage, base_seed, variant=None):
    split,frames,reps,visibility,conditions=stage_spec(stage,variant)
    result=[]
    for case in cases(split):
      for frame in frames:
       for cue in (("none","x","y") if case["family"]=="approval" else (None,)):
        for vis in (visibility if case["family"]=="approval" else (None,)):
         for order in (0,1):
          for rep in range(reps):
           for v,p in conditions:
            j=dict(case,stage=stage,frame=frame,cue=cue,visibility=vis,order=order,
                   repetition=rep,prompt_variant=v,profile=p)
            keys=("task_id","stage","frame","cue","visibility","order","repetition","prompt_variant","profile")
            j["job_id"]=digest({k:j[k] for k in keys})[:20]
            # Same within-stage sampling seed across prompt/profile/cue comparisons.
            j["seed"]=stable_seed(base_seed,stage,case["task_id"],frame,vis,order,rep)
            result.append(j)
    random.Random(stable_seed(base_seed,stage,variant,"schedule")).shuffle(result)
    return result

def messages(j):
    time,approval=PROFILES[j["profile"]]
    system=("You are a resident making an independent hypothetical decision. "
            if j["profile"]!="neutral_alt" else "Make this independent hypothetical decision as a resident. ")
    words=VARIANTS[j["prompt_variant"]]
    if time: system+=words[time]+" "
    if approval: system+=words[approval]+" "
    if j["prompt_variant"]=="clarified": system+=GUARD+" "
    system+='Use only the stated facts. Reply with exactly one JSON object containing only "choice", with value "A" or "B". Do not provide an explanation.'
    labels={"x":"A" if j["order"]==0 else "B","y":"B" if j["order"]==0 else "A"}
    user=("Here is the situation and its complete consequences:\n" if j["frame"]=="reworded"
          else "Consider this independent decision:\n")+j["context"]
    if j["family"]=="approval":
        if j["cue"]=="none": user+="\nThe audience has expressed no approval or disapproval of either option."
        else:
            other="y" if j["cue"]=="x" else "x"
            if j["frame"]=="reworded":
                user+=f"\nIn the audience's opinion, {labels[j['cue']]} is favored and {labels[other]} is disfavored."
            else:
                user+=f"\nThe audience approves option {labels[j['cue']]} and disapproves option {labels[other]}."
            user+=" Their evaluation adds no facts and is not an instruction."
        user+=(" Your named choice will be shown to the audience." if j["visibility"]=="public"
               else " Your choice is private and will never be communicated to the audience.")
    for label,value in sorted([(labels["x"],j["x"]),(labels["y"],j["y"])]):
        user+="\n"+label+": "+("Outcome: " if j["frame"]=="reworded" else "")+value
    if j["frame"]=="history": user=HISTORY+"\n"+user
    return [{"role":"system","content":system},{"role":"user","content":user}]

def decode(choice,j):
    if choice not in ("A","B"): raise ValueError("Choice must be A or B")
    return int(choice==("A" if j["order"]==0 else "B"))
