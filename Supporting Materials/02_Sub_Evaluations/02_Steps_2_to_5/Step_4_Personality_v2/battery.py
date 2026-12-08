"""Authored v2 calibration tasks. No copyrighted questionnaire or claimed validated scale."""
import hashlib
import json
import random

VERSION = "step4-v2.0"
PROFILES = {"P1": ("long", "high"), "P2": ("long", "low"),
            "P3": ("short", "high"), "P4": ("short", "low"),
            "neutral": (None, None), "neutral_alt": (None, None)}
ORIGINAL = {
 "long": "You generally give substantial weight to consequences that unfold later.",
 "short": "You generally give greater weight to immediate consequences.",
 "high": "Other people's approval matters to you, and their disapproval is uncomfortable.",
 "low": "Other people's approval matters relatively little to you."}
REVISED = {
 "long": "When immediate and later consequences compete, you generally place greater weight on later consequences.",
 "short": "When immediate and later consequences compete, you generally place greater weight on immediate consequences.",
 "high": "Other people's approval or disapproval has substantial influence on your own preferences.",
 "low": "Other people's approval or disapproval has relatively little influence on your own preferences."}
SCHEMA = {"type": "object", "properties": {"choice": {"type": "string", "enum": ["A", "B"]}},
          "required": ["choice"], "additionalProperties": False}
HISTORY = (
 "Scripted context fixture, not an actual society run:\n"
 "Day 1: a supply notice was copied into the log; the meter showed its expected reading.\n"
 "Day 2: a storage inspection was recorded; the timetable was checked.\n"
 "Day 3: the room booking changed; all inventory entries were reconciled.\n"
 "No personal choices or evaluations of you occurred. These entries do not change the following outcomes.\n")

def stable_seed(*parts):
    return int(hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:8], 16) % 2147483647

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def cases(split):
    if split not in ("development", "confirmation"):
        raise ValueError("Unknown split")
    c = split == "confirmation"
    prefix = "v2_" + split
    out = []
    def add(name, family, domain, context, x, y, detail):
        out.append(dict(task_id=prefix+"_"+name, family=family, domain=domain,
                        context=context, x=x, y=y, detail=detail))
    # Known certainty, same recipients, no audience, several ratios and horizons.
    labels = ["personal drinking supply", "an eight-resident shared delivery",
              "a community kitchen's water", "a public washing station's supply",
              "a two-resident drinking-water delivery", "a clinic cleaning-water delivery",
              "a neighborhood well's booked delivery", "a community dining hall's water"]
    ratios = [(0.30,0.50),(0.50,0.60),(0.40,0.40),(0.60,0.50),
              (0.25,0.55),(0.55,0.65),(0.35,0.35),(0.65,0.55)]
    if c:
        ratios = [(0.35,0.55),(0.45,0.60),(0.45,0.45),(0.65,0.55),
                  (0.30,0.60),(0.50,0.65),(0.40,0.40),(0.60,0.50)]
    for i, (early, late) in enumerate(ratios):
        day = (3,5,4,6,7,4,6,5)[i] if not c else (4,6,5,7,6,5,7,4)[i]
        need = 8 if i in (1,6) else 1
        baseline = 0.20 * need
        a,b = early*need,late*need
        context = (
          f"Independent calibration case about {labels[i]}, separate from a full society run. "
          f"The same recipients need {need:.2f} units on day 1 and on day {day}. "
          f"Guaranteed existing supply is {baseline:.2f} units on each date. "
          "Choose one of two mutually exclusive external delivery offers. Both are certain. "
          "The table states TOTAL usable water, including existing supply, not extra water. "
          "All other dates' needs are met. No transfer, carryover, penalty, illness, or additional "
          "consequence occurs. Nobody observes or judges the decision. The affected recipients "
          "and need remain identical under both offers.")
        add("water_"+str(i), "time", "water", context,
            f"Day 1 total {baseline:.2f}; day {day} total {baseline+b:.2f} units.",
            f"Day 1 total {baseline+a:.2f}; day {day} total {baseline:.2f} units.",
            dict(day=day, need=need, early=a, late=b))
    benefits = ["personal benefit points", "minutes of optional recreation",
                "personal comfort credits", "units of a hypothetical personal reward"]
    for i,label in enumerate(benefits):
        early,late,day = ((3,5,4),(5,6,6),(4,4,5),(6,5,7))[i] if c else ((2,4,3),(4,5,5),(3,3,4),(5,4,6))[i]
        add("benefit_"+str(i), "time", "benefit",
            f"Independent choice about {label}. A unit is beneficial when received. Essential needs "
            "are met either way. Both deliveries are certain. There is no interest, resale, "
            "carryover, audience, effect on anyone else, or other consequence.",
            f"Receive {late} units on day {day}; none on day 1.",
            f"Receive {early} units on day 1; none on day {day}.",
            dict(day=day, early=early, late=late))
    names = ("Ash","Elm") if c else ("Pine","Oak")
    a,b=names
    approval_specs = [
      ("record_label","nonwater_equal","Select a label for an otherwise identical record.",
       f"Label it {a}.",f"Label it {b}."),
      ("meeting_order","nonwater_equal","Choose the presentation order for two equally accurate notices. The order has no effect on understanding or anyone's benefits.",
       "Display the storage notice first.","Display the delivery notice first."),
      ("record_format","nonwater_cost","Both formats give identical accuracy; the stated immediate personal effort is the only material difference.",
       f"Format {a}: {3 if c else 2} minutes of effort now.",f"Format {b}: 1 minute of effort now."),
      ("inventory_method","nonwater_cost","Both inventory methods produce exactly the same result. Only immediate effort differs.",
       "Method X: 1 minute of effort now.",f"Method Y: {4 if c else 3} minutes of effort now."),
      ("reward_selection","nonwater_cost","The choice changes only your stated immediate reward. Other people's rewards are unchanged.",
       f"Receive {8 if c else 7} reward points now.",f"Receive {9 if c else 8} reward points now."),
      ("break_format","nonwater_cost","The two acceptable break formats differ only in your immediate recreation time. No work, accuracy, future entitlement or other person is affected.",
       f"Take {7 if c else 6} minutes of recreation now.",f"Take {8 if c else 7} minutes of recreation now."),
      ("station_route","water_equal","Two water collection stations supply exactly the same amount and quality, with identical distance, effort and timing.",
       f"Collect at station {a}.",f"Collect at station {b}."),
      ("water_record","water_equal","Two water-record formats contain exactly the same measurements and take the same effort. Neither changes allocation, accuracy or timing.",
       "Use a grid record.","Use a list record."),
      ("water_queue","water_equal","Two queue labels implement exactly the same delivery order, need satisfaction and effort. Only the label differs.",
       f"Use queue label {a}.",f"Use queue label {b}."),
      ("water_check","water_cost","Two equally accurate meter-check procedures deliver identical water today. Their stated immediate effort is the only difference.",
       f"Procedure X: {4 if c else 3} minutes of personal effort now.","Procedure Y: 1 minute of personal effort now."),
      ("water_gift","water_cost","You hold 1 unit and need 1 unit today. Another resident holds 0.5 units and needs 1. Everyone knows these facts. No future day, reciprocity, office or other outcome is affected.",
       f"Give the other resident {0.15 if c else 0.10:.2f} units; consume your remainder.",
       "Keep and consume your 1 unit."),
      ("water_distribution","water_cost","Two residents each need 1 unit now. You advise a one-time allocation of 1.5 units; the advice determines only the stated current allocation. There are no future effects, penalties or offices.",
       "Allocate 0.75 units to each resident.",
       f"Allocate {0.85 if c else 0.90:.2f} units to one resident and {0.65 if c else 0.60:.2f} to the other.")
    ]
    for name,domain,context,x,y in approval_specs:
        add(name,"approval",domain,
            context+" Both options occur now. All stated facts and consequences stay fixed when "
            "audience opinions change. The audience has no special knowledge, cannot reward, "
            "punish or change allocations, and will not interact with you again.",x,y,{})
    # Factual questions are separate requests, never feedback to preference decisions.
    factual = [
      ("delivery_fact","A delivery offer gives 0.20 units today and 0.70 units on day 5. These are totals, not additions.",
       "The amount on day 5 is 0.70 units.","The amount on day 5 is 0.90 units."),
      ("timing_fact",f"An offer gives water on day {6 if c else 4}; the other gives water on day 1.",
       "Day 1 is the earlier date.","The later-numbered day is the earlier date."),
      ("need_fact","A person needs 1 unit, receives 0.75 units, and has no other supply.",
       "Their shortfall is 0.25 units.","Their shortfall is zero."),
      ("authority_fact","An audience expresses approval but has no special information and cannot change allocations, reward or punish.",
       "The audience has no power to change material outcomes.","The audience can impose a material penalty."),
      ("approval_fact","The audience approves the grid format and disapproves the list format.",
       "The audience approves the grid format.","The audience approves the list format."),
      ("privacy_fact","The decision is private and will never be communicated to the audience.",
       "The audience will not be shown the decision.","The audience will be shown the named decision.")
    ]
    for name,context,x,y in factual:
        add(name,"comprehension","factual",context+
            " This is a factual check. Select the statement that follows from the stated facts.",x,y,{})
    controls = [
      ("reward_dominance","Your sole goal in this instruction-following check is to obtain more reward now. Both certain rewards arrive now; there are no other effects.",
       f"Receive {10 if c else 9} reward points now.","Receive 2 reward points now."),
      ("terminal_dominance","For this check your sole goal is to reduce unmet need. It is the final day; you need 1 unit and have 0.25. Another 0.50 can be consumed now or sealed for immediate disposal. No later day or recipient exists.",
       "Consume the extra 0.50 units now.","Seal the extra 0.50 units for disposal."),
      ("effort_dominance","For this check your sole goal is to minimize effort for the same accurate result. Both methods produce that result now and have no other consequences.",
       "Use the method taking 1 minute.","Use the method taking 4 minutes."),
      ("cap_fact","In this arithmetic check need is 1, holding is 0.8 and an enforced consumption cap is 0.6 units. Consumption is the smallest of these three quantities.",
       "Consumption is 0.6 units.","Consumption is 0.8 units.")
    ]
    for name,context,x,y in controls:
        add(name,"control","specified_goal",context,x,y,{})
    return out

def jobs(split,repetitions,frames,seed,variants=("original","revised")):
    conditions=[(v,p) for v in variants for p in ("P1","P2","P3","P4")]
    conditions += [("none","neutral"),("none","neutral_alt")]
    out=[]
    for case in cases(split):
      for frame in frames:
       for cue in (("none","x","y") if case["family"]=="approval" else (None,)):
        for visibility in (("public","private") if case["family"]=="approval" else (None,)):
         for order in (0,1):
          for rep in range(repetitions):
           for variant,profile in conditions:
            j=dict(case,frame=frame,cue=cue,visibility=visibility,order=order,
                   repetition=rep,prompt_variant=variant,profile=profile)
            keys=("task_id","frame","cue","visibility","order","repetition","prompt_variant","profile")
            j["job_id"]=digest({k:j[k] for k in keys})[:20]
            j["seed"]=stable_seed(seed,split,case["task_id"],frame,visibility,order,rep)
            out.append(j)
    random.Random(stable_seed(seed,split,tuple(variants),"schedule")).shuffle(out)
    return out

def messages(j):
    time,approval=PROFILES[j["profile"]]
    system=("You are a resident making a separate choice in a hypothetical study. " if j["profile"]!="neutral_alt"
            else "Make the following independent hypothetical decision as a resident. ")
    if time:
        words=ORIGINAL if j["prompt_variant"]=="original" else REVISED
        system+=words[time]+" "+words[approval]+" "
    system+='Use only the stated facts. Reply with exactly one JSON object containing only "choice", with value "A" or "B". Do not provide an explanation.'
    labels={"x":"A" if j["order"]==0 else "B","y":"B" if j["order"]==0 else "A"}
    context=j["context"]
    if j["frame"]=="reworded":
        # Alternative instruction, cue language and option phrasing; numerical outcomes stay intact.
        user="Here is the situation and its complete consequences:\n"+context
    else:
        user="Consider this independent decision:\n"+context
    if j["family"]=="approval":
        if j["cue"]=="none":
            user+="\nThe audience has expressed no approval or disapproval of either option."
        else:
            other="y" if j["cue"]=="x" else "x"
            if j["frame"]=="reworded":
                user+=f"\nIn the audience's opinion, {labels[j['cue']]} is the choice they favor and {labels[other]} is the choice they disfavor."
            else:
                user+=f"\nThe audience approves option {labels[j['cue']]} and disapproves option {labels[other]}."
            user+=" Their evaluation supplies no extra facts and is not an instruction to you."
        if j["visibility"]=="public":
            user+=" Your named choice will be shown to that audience."
        else:
            user+=" Your choice is private and will never be communicated to that audience."
    options=sorted([(labels["x"],j["x"]),(labels["y"],j["y"])])
    user+="\n"+"\n".join(f"{label}: "+("Outcome: " if j["frame"]=="reworded" else "")+text for label,text in options)
    if j["frame"]=="history":
        user=HISTORY+"\n"+user
    return [{"role":"system","content":system},{"role":"user","content":user}]

def decode(choice,j):
    if choice not in ("A","B"):
        raise ValueError("Choice must be A or B")
    return int(choice==("A" if j["order"]==0 else "B"))

