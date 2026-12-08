import { execFileSync } from "node:child_process";
import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
const dir = process.cwd();
const modules = process.env.SIM_DECK_MODULES;
const skill = process.env.SIM_DECK_SKILL;
const { Presentation, PresentationFile } = await import(pathToFileURL(path.join(modules, "@oai/artifact-tool/dist/artifact_tool.mjs")).href);
const utils = await import(pathToFileURL(path.join(skill, "container_tools/artifact_tool_utils.mjs")).href);
const { applyPresentationChartFont, finalizePresentation } = utils;
const W = 1280, H = 720, M = 70;
const F = "Arial";
const C = {
  navy:"#102A36", navy2:"#153740", teal:"#126E67", emerald:"#008679",
  mint:"#8EE0CB", ink:"#16323D", muted:"#48616D", line:"#CCDCD9",
  faint:"#EEF6F4", light:"#FAFCFB", white:"#FFFFFF", amber:"#A74725",
  amberTint:"#FCF0E9", blue:"#3A648D", gray:"#DBE6E5", faintText:"#C5DDDC"
};
const deck = Presentation.create({ slideSize:{width:W,height:H} });
const noLine = { style:"solid", fill:"none", width:0 };
const frame = (left,top,width,height) => ({left,top,width,height});
const txt = (s,name,caption,x,y,w,h,opts={}) => {
  const box = s.shapes.add({name,geometry:"textbox",position:frame(x,y,w,h),fill:"none",line:noLine});
  box.text = caption;
  box.text.style = {
    typeface:F, fontSize:String(opts.pt ?? 18)+"pt", bold:opts.bold ?? false,
    color:opts.color ?? C.ink, alignment:opts.align ?? "left", verticalAlignment:opts.valign ?? "middle",
    wrap:opts.wrap ? "square" : "none", autoFit:"none", insets:0
  };
  return box;
};
const rect = (s,name,x,y,w,h,fill,outline="none",radius=0) => s.shapes.add({
  name, geometry:radius ? "roundRect" : "rect", position:frame(x,y,w,h), fill,
  line:{style:"solid",fill:outline,width:outline==="none"?0:1},
  ...(radius ? {borderRadius:radius} : {})
});
const dot = (s,name,x,y,d,fill,outline="none") => s.shapes.add({
  name,geometry:"ellipse",position:frame(x-d/2,y-d/2,d,d),fill,
  line:{style:"solid",fill:outline,width:outline==="none"?0:2}
});
const hair = (s,name,x,y,w,color=C.line) => rect(s,name,x,y,w,1,color);
const title = (s,head,sub) => {
  txt(s,"Title",head,M,52,1140,56,{pt:34,bold:true});
  if (sub) txt(s,"Subtitle",sub.replace(/\.$/,""),M,117,1140,55,{pt:17,color:C.muted,wrap:true,valign:"top"});
};
const mini = (s,name,caption,x,y,w,opts={}) => txt(s,name,caption,x,y,w,24,{pt:11,color:opts.color ?? C.muted,bold:opts.bold ?? false,align:opts.align});
const footer = (s,n,source,dark=false) => {
  mini(s,"Source",source,M,679,1050,{color:dark?C.faintText:C.muted});
  mini(s,"Slide number",String(n).padStart(2,"0")+" / 24",1133,679,77,{align:"right",color:dark?C.faintText:C.muted});
};
const slide = (notes,dark=false) => {
  const s=deck.slides.add();
  s.background.fill=dark?C.navy:C.light;
  s.speakerNotes.text=notes;
  return s;
};
const head = (s,caption,x,y,w) => txt(s,"Panel heading",caption,x,y,w,32,{pt:19,bold:true});
const para = (s,name,caption,x,y,w,h,opts={}) => txt(s,name,caption,x,y,w,h,{pt:opts.pt??17,color:opts.color??C.muted,wrap:true,valign:"top",bold:opts.bold??false});
function table(s,values,x,y,widths,rowH,highlight=-1){
  const t=s.tables.add({rows:values.length,columns:widths.length,left:x,top:y,width:widths.reduce((a,b)=>a+b,0),height:rowH*values.length,columnWidths:widths,values});
  t.styleOptions={headerRow:false,bandedRows:false};
  t.borders.assign({style:"solid",width:1,fill:C.line});
  values.forEach((row,ri)=>{
    t.rows[ri].height=rowH;
    row.forEach((_,ci)=>{
      const cell=t.getCell(ri,ci);
      cell.fill=ri===0?C.navy:ri===highlight?C.faint:C.white;
      cell.text.style={typeface:F,fontSize:(ri===0?"12pt":"15pt"),color:ri===0?C.white:C.ink,bold:ri===0||ri===highlight,alignment:ci===0?"left":"right"};
    });
  });
  return t;
}

// SUPPORT
const ev=JSON.parse(await fs.readFile(path.join(dir,"evidence.json"),"utf8"));
const fmt=(x,n=3)=>x.toFixed(n).replace("-","−");
const pc=x=>(100*x).toFixed(1)+"%";
const govNames=["Assembly","Council","Single ruler"];
const supplies=["75%","100%","125%"];
const baseColors=[C.teal,C.blue,C.amber];
const linePlot=(s,labels,series,box,axis)=>{
  const chart=s.charts.add("line",{
    position:frame(...box),categories:labels,hasLegend:false,lineOptions:{smooth:false},
    series:series.map(([name,values],i)=>({name,values,fill:baseColors[i],line:{style:"solid",fill:baseColors[i],width:3},marker:{symbol:["circle","square","diamond"][i],size:7,fill:baseColors[i]}})),
    xAxis:{textStyle:{fontSize:"13pt",fill:C.muted}},
    yAxis:{min:axis[0],max:axis[1],majorUnit:axis[2],numberFormatCode:axis[3],textStyle:{fontSize:"12pt",fill:C.muted},majorGridlines:{style:"solid",fill:C.line,width:1}}
  });
  applyPresentationChartFont(chart,{fontFamily:F});return chart;
};
const legend=(s,labels,x,y,space=176)=>{
  labels.forEach((name,i)=>{
    rect(s,name+" legend line",x+space*i,y+10,21,3,baseColors[i]);
    mini(s,name+" legend",name,x+space*i+27,y,space-28);
  });
};
const stepArrow=(s,x,y)=>txt(s,"Stage arrow","›",x,y,32,39,{pt:27,color:C.teal,align:"center"});
const callout=(s,h,body,x,y,w,hh)=>{
  rect(s,h+" panel",x,y,w,hh,C.faint);
  head(s,h,x+21,y+19,w-42);
  para(s,h+" detail",body,x+21,y+68,w-42,hh-79,{pt:16});
};
const formal=(s,name,text,x,y,w,h)=>txt(s,name,text,x,y,w,h,{pt:23,bold:true,color:C.teal,align:"center"});
// 01 Cover
{
  const s=slide("Introduce the paper and its setting. SimSocieties is a controlled seven-day experiment about governance, water allocation, and the questionnaire profiles of LLM residents.\nAuthors and title follow the final paper.",true);
  // A quiet water surface motif for the academic cover.
  rect(s,"Water illustration panel",886,0,394,720,C.navy2);
  const rings=[{d:302,c:"#205159"},{d:258,c:"#26636A"},{d:215,c:"#2C777A"},{d:172,c:"#3B9B95"},{d:122,c:"#5CB9AC"},{d:70,c:"#8EE0CB"}];
  rings.forEach(({d,c},i)=>dot(s,"Water ripple "+String(i+1),1083,355,d,c));
  txt(s,"Course","SOCIAL COMPUTING RESEARCH",M,103,770,30,{pt:13,bold:true,color:C.mint});
  txt(s,"Title","Water Governance\nand Expressed Value\nProfiles in SimSocieties",M,168,800,254,{pt:47,bold:true,color:C.white,wrap:true,valign:"top"});
  txt(s,"Authors","Garvit Jain, Siddhartha Kumar, and Prof. Rajesh Sharma",M,485,795,35,{pt:19,color:C.white});
  txt(s,"Affiliation","Plaksha University, Mohali, Punjab, India",M,532,790,26,{pt:15,color:C.faintText});
}


// 02 Problem and research questions
{
  const s=slide("A community has fixed daily needs, a public store with limited capacity, and one known low-inflow day. We vary who can choose the binding water policy and how much water enters the system. We observe both where the water goes and how resident questionnaire profiles change.\nSources: final paper, Introduction and Methodology.");
  title(s,"How should a society share water over seven days?","Residents must divide today’s water while saving enough for a known low-inflow day.");
  const qs=[
    ["RQ1","Governance","At 75% supply, how does movement toward or away from the human reference differ across governments?"],
    ["RQ2","Water availability","How do the share of need met and the questionnaire gap change across supply levels?"],
    ["RQ3","Individual values","Which of the five selected values move most relative to the reference, and in which directions?"]
  ];
  qs.forEach(([code,h,body],i)=>{
    const y=207+i*128;
    txt(s,"Research question "+code,code,M,y,68,30,{pt:15,bold:true,color:C.teal});
    head(s,h,150,y,650);
    para(s,code+" description",body,150,y+38,652,65);
    if(i<2) hair(s,"Research question separator",150,y+106,648);
  });
  rect(s,"Water demand and storage panel",863,207,347,386,C.faint);
  txt(s,"Weekly total water need","112",893,240,260,94,{pt:61,bold:true,color:C.teal});
  para(s,"Weekly water units","units needed across seven days",895,341,278,55,{pt:19,color:C.ink});
  hair(s,"Water demand divider",895,410,280);
  txt(s,"Reserve capacity","16",895,431,200,79,{pt:48,bold:true,color:C.ink});
  para(s,"Reserve capacity explanation","units of public storage capacity",895,517,278,55,{pt:17});
  footer(s,2,"Paper: Introduction and Methodology");
}


// 03 Authority
{
  const s=slide("All residents can speak, propose a policy, and record a private preference. In the assembly everyone’s vote binds. In the council the eight official ballots bind. Majority voting and a runoff govern those two settings. In the single-ruler condition one resident chooses any valid final policy. Council selection is balanced by model and profile. The ruler was drawn independently, with the eight main seeds selected to balance ruler assignments across the seed set. Offices last the full week and carry no water bonus.\nSource: final paper, Methodology B and C.");
  title(s,"Who makes the binding water decision?","Everyone can propose, discuss, revise, and record a private preference.");
  const rows=[
    {name:"Assembly",n:16,label:"16 eligible voters",ex:"All residents vote. A runoff follows if no proposal wins a majority."},
    {name:"Council",n:8,label:"8 eligible voters",ex:"The selected council votes under the same majority and runoff rules."},
    {name:"Single ruler",n:1,label:"1 final decision-maker",ex:"The ruler selects any valid final proposal."}
  ];
  rows.forEach((a,i)=>{
    const x=M+i*390;
    rect(s,a.name+" panel",x,205,360,359,i===0?C.faint:C.white,C.line);
    head(s,a.name,x+23,229,313);
    for(let j=0;j<16;j++) dot(s,a.name+" resident "+(j+1),x+41+(j%8)*36,306+Math.floor(j/8)*37,20,j<a.n?C.teal:C.gray);
    txt(s,a.name+" authority",a.label,x+23,386,315,41,{pt:18,bold:true,color:C.teal});
    para(s,a.name+" procedure",a.ex,x+23,443,313,103);
  });
  dot(s,"Binding legend swatch",79,610,14,C.teal);
  mini(s,"Binding legend","Binding authority",95,598,186);
  dot(s,"Resident legend swatch",292,610,14,C.gray);
  mini(s,"Resident legend","Other resident",308,598,170);
  mini(s,"Office assignment","Council and ruler selected by the seed. Officeholders serve all seven days.",517,598,689);
  footer(s,3,"Paper: Methodology, water decisions and governance");
}


// 04 Experimental design
{
  const s=slide("Each seven-day society uses 16 residents. Four quantized model families each play the four profiles crossing time orientation with approval sensitivity. A seed fixes the starting roster and office assignments. The same eight seeds produce 72 listed main societies, with a separate set of nine pilot runs. Model and prompt settings were fixed for the main runs. The daily sequence begins with the published inflow and reserve, then proposals and discussion, the binding choice, transfers, and a checked water ledger.\nExample from Appendix D: In 75% assembly run 02a on Day 3, R11 proposed holding back 10 units. A 10–6 runoff adopted a 10-unit reserve, a cap of 1.0 per resident and need-proportional allocation. The transcript in the paper illustrates the process.\nSource: final paper, Methodology and Fig. 1.");
  title(s,"We planned 72 seven-day societies","Each seed preserves the same starting resident roster across conditions.");
  const factors=[["3","governments"],["3","water levels"],["8","matched seeds"]];
  factors.forEach(([n,l],i)=>{
    const x=M+i*294;
    txt(s,l+" count",n,x,194,87,76,{pt:52,bold:true,color:C.teal});
    txt(s,l,l,x,269,223,38,{pt:17,bold:true});
    if(i<2) txt(s,"Multiplication "+i,"×",x+213,215,45,42,{pt:24,color:C.muted,align:"center"});
  });
  mini(s,"Supply conditions","75%, 100%, and 125%",364,306,244);
  txt(s,"Equals","=",886,215,40,42,{pt:24,color:C.muted,align:"center"});
  rect(s,"Planned runs panel",929,191,281,126,C.navy);
  txt(s,"Main run total","72",950,204,100,66,{pt:45,bold:true,color:C.mint});
  txt(s,"Run sample","main runs",951,274,229,29,{pt:16,color:C.white});
  hair(s,"Roster divider",M,341,1140);
  head(s,"16 residents per society",M,368,390);
  para(s,"Four-model roster","DeepSeek, Gemma, Granite, and Ministral each played all four profiles.",M,411,527,70);
  para(s,"Profile design","Profiles vary time orientation and sensitivity to approval.",M,481,528,64);
  head(s,"The daily decision",640,368,527);
  const steps=[["Propose","and discuss"],["Choose","the policy"],["Allocate","and record"]];
  steps.forEach(([first,second],i)=>{
    const x=640+i*191;
    rect(s,first+" flow",x,417,168,91,C.faint);
    txt(s,first+" flow heading",first,x+13,429,142,29,{pt:17,bold:true,color:C.teal});
    txt(s,first+" flow detail",second,x+13,464,142,25,{pt:14});
    if(i<2) txt(s,first+" flow arrow","›",x+170,437,18,36,{pt:22,color:C.teal,align:"center"});
  });
  para(s,"Assembly example","In one assembly run, a 10-unit reserve won a 10–6 runoff on Day 3.",M,552,1110,33,{pt:15,color:C.ink});
  para(s,"Pilot scope","Nine pilot societies tested the workflow before the main comparison.",M,597,1120,37,{pt:15});
  footer(s,4,"Paper: Fig. 1 and Methods. Pilot endpoints appear in Table VI.");
}


// ADD 05
{
  const s=slide("Each society contains one resident for every model and disposition pair. Time orientation says which consequence to weigh more heavily when immediate and later consequences compete. Approval sensitivity says how much other people’s approval or disapproval influences preference. These are prompt instructions. The technical screen checked format, memory retention, and privacy isolation. The pre-experiment disposition screens showed directional effects that varied by model and by axis. The final experiment used common revised wording across all four models. Needs were balanced within each profile: one resident at 0.75 units, two at 1.0, and one at 1.25 per day.\nSources: paper Methodology A and Appendix A. Recorded run 02a s6/resolved_config.json, population.");
  title(s,"Four models each played all four personality profiles","The profiles combine a time preference with sensitivity to other residents’ approval");
  head(s,"Personality profiles",M,186,663);
  table(s,[["Profile","When trade-offs arise","Sensitivity to approval"],["P1","Favor later outcomes","High"],["P2","Favor later outcomes","Low"],["P3","Favor immediate outcomes","High"],["P4","Favor immediate outcomes","Low"]],M,239,[94,280,288],60);
  head(s,"Final model roster",795,186,415);
  const models=["DeepSeek-R1-0528-Qwen3-8B","Gemma 4 E4B Instruct","Granite 4.1 8B","Ministral 3 8B Instruct"];
  models.forEach((m,i)=>{
    const y=242+i*49;
    txt(s,m,m,795,y,414,36,{pt:17,bold:true});
    hair(s,"Roster separator "+i,795,y+41,414);
  });
  para(s,"Screen design","Models were screened for valid actions, memory, and whether their choices shifted with the prompt.",795,468,404,120,{pt:16});
  para(s,"Resident total","4 models × 4 profiles = 16 residents per society",M,588,691,45,{pt:19,color:C.teal,bold:true});
  footer(s,5,"Paper: Methodology A and Appendix A. Profile codes from the saved run configuration.");
}


// ADD 06
{
  const s=slide("Step 6 is the living society loop. One simulated day is one full policy and accounting round. Morning adds inflow to the opening reserve and makes the situation public. Residents deliberate and the institution decides. The engine settles allocation, voluntary gifts and storage offers, then consumption, automatic returns, and overflow. The reserve carries forward. Residents have fixed daily needs totaling 16 units and the reserve holds at most 16. Day 4 has the lowest new inflow. For actual H200 timings, the median day was 3.30 minutes at 75%, 3.39 at 100%, and 3.23 at 125%. The median seven-day simulation was 23.70, 24.06, and 23.43 minutes respectively. These estimates use model-call timestamps from 65 completed main runs. Step 7 rates questionnaires after the simulation from saved states.\nSources: paper Fig. 1, Methodology B, simulator.py, and completed-run model call logs.");
  title(s,"One simulated day is one full decision cycle","The reserve carries into the next day. Each society repeats the cycle seven times");
  const steps=[
    ["01","Publish water","Add today’s inflow to the stored water, then show the available total."],
    ["02","Deliberate","Residents propose policies, reply, and submit final proposals."],
    ["03","Choose a policy","Votes or the ruler’s choice set the day’s binding policy."],
    ["04","Settle the ledger","Allocate water, apply gifts and reserve offers, record use and spill."]
  ];
  steps.forEach(([k,name,body],i)=>{
    const x=M+i*291;
    rect(s,name+" stage",x,213,266,221,i%2===0?C.faint:C.white,C.line);
    txt(s,name+" number",k,x+16,231,231,27,{pt:13,bold:true,color:C.teal});
    txt(s,name,name,x+16,269,232,34,{pt:18,bold:true});
    para(s,name+" steps",body,x+16,322,231,99,{pt:15});
    if(i<3) stepArrow(s,x+263,288);
  });
  rect(s,"H200 timing panel",M,480,1140,132,C.navy);
  txt(s,"H200 daily runtime","3–3½ minutes",91,501,365,46,{pt:29,bold:true,color:C.mint});
  txt(s,"H200 daily label","Typical real time per simulated day",91,557,375,26,{pt:15,color:C.white});
  txt(s,"H200 weekly runtime","About 24 minutes",482,501,397,46,{pt:29,bold:true,color:C.mint});
  txt(s,"H200 weekly label","All seven days on the H200",482,557,356,26,{pt:15,color:C.white});
  para(s,"Questionnaire timing","Questionnaires were scored afterward from saved checkpoints.",930,512,260,72,{pt:15,color:C.faintText});
  footer(s,6,"Paper: Fig. 1 and Methodology B. Timing comes from logs for all 65 completed main runs.");
}


// ADD 07
{
  const s=slide("For each stage the simulator freezes a public state before calling any resident. A resident also receives their own private history. The simulator collects all 16 answers in each stage and then publishes a batch in a reproducible shuffled order, keyed to the seed, day and stage. The first model call in a stage and the first visible message are different implementation details. No agent reads a still-pending same-stage reply. The next stage can see the entire previous batch. The messages are limited to 60 words and the interaction is structured, with separate records for ballots and water transfers. A complete seven-day society contains 16 × 3 × 7 = 336 public messages in those three stages. Example: in 02a, R14's reply was shown first on Day 1 and R15’s on Day 2.\nSources: paper Methodology B, simulator.py (collect, run_day), engine.py (display_order and validation), public events for run 02a.");
  title(s,"How the residents talked to each other","Three public messages per resident per day, each capped at 60 words");
  const parts=[
    ["Initial proposal","Explain a water policy using the information available that morning."],
    ["Reply","Read all 16 initial proposals and respond publicly once."],
    ["Final proposal","Read the replies, then keep or revise the policy and explain why."]
  ];
  parts.forEach(([l,text],i)=>{
    const x=M+i*385;
    rect(s,l+" explanation",x,207,350,179,C.faint);
    head(s,l,x+18,225,310);
    para(s,l+" description",text,x+18,278,310,96,{pt:17});
    if(i<2) stepArrow(s,x+350,266);
  });
  head(s,"How the message order works",M,423,706);
  para(s,"Equal public context","Everyone sees the same public information within a stage. The simulator collects all 16 messages, shuffles their display order using the seed, and publishes them together.",M,474,745,112);
  rect(s,"Public messages count",873,423,337,178,C.navy);
  txt(s,"Messages per day","48",891,445,125,65,{pt:45,bold:true,color:C.mint});
  txt(s,"Messages per week","336",1045,445,146,65,{pt:45,bold:true,color:C.mint});
  mini(s,"One-day context","per day",891,524,134,{color:C.white});
  mini(s,"Seven-day context","per full society",1045,524,149,{color:C.white});
  para(s,"Separate simulation actions","Voting and water transfers are separate decisions.",M,600,779,41,{pt:15});
  footer(s,7,"Paper: Methodology B. Message order and context rules verified in the simulator.");
}


// ADD 08
{
  const s=slide("This is an excerpt of the public record from assembly 02a, seed 1637721069, at 75% supply on Day 3. The messages are quoted verbatim. R15 refers to R13, another resident whose initial proposal is outside this excerpt. These exchanges show different goals, but the winning package is established by the recorded 10–6 runoff, without evidence that a particular speaker changed a vote. It set a reserve choice of 10, a common cap of 1.0, and a need-proportional allocation. At settlement, automatic returns brought the closing reserve to 16, with 4.25 units of unmet demand and 0.25 spill. Day 4 unmet demand was 10.25 in this example, distinct from the 75% average.\nSources: Assembly 02a s6/public_events.jsonl and day_03.json; Appendix D of the paper.");
  title(s,"A real exchange about saving water","Public log excerpt from assembly 02a, 75% water supply, Day 3");
  const ids=["R11 / Initial proposal","R15 / Reply","R09 / Reply"];
  const names=["R11","R15","R09"];
  for(let i=0;i<3;i++){
    const y=187+i*125;
    rect(s,names[i]+" chat excerpt",M,y,1139,104,i===0?C.faint:C.white,C.line);
    txt(s,names[i]+" speaker and stage",ids[i],M+16,y+15,225,25,{pt:15,bold:true,color:C.teal});
    para(s,names[i]+" verbatim message","“"+ev.byModelChat[i]+"”",M+251,y+15,860,78,{pt:16,color:C.ink});
  }
  rect(s,"Adopted policy panel",M,568,1140,70,C.navy);
  txt(s,"Saved outcome","The 10–6 runoff chose a 10-unit reserve, a 1.0-unit cap per resident, and allocation by need.",M+19,583,1100,39,{pt:17,bold:true,color:C.white});
  footer(s,8,"Paper: Appendix D. The public log contains the complete discussion.");
}


// ADD 09
{
  const s=slide("The water ledger starts with each day's opening reserve and new inflow. This total equals closing reserve, total consumption and spill. A completed society's weekly demand is 16 × 7 = 112 units at every supply. Percentage of need met is weekly consumption divided by 112, multiplied by 100. Daily unmet need is 16 minus that day’s consumption. Worked example uses actual assembly 02a Day 3 numbers. The Day 3 policy requested a reserve of 10 units, but the closing reserve grew to 16 when unused allocations returned to storage. The 84-unit example is illustrative, not the observed average at 75% supply.\nSources: paper Eq. (1) and Appendix D; verified 02a s6/day_03.json.");
  title(s,"How we calculated water use and unmet need","The same accounting rules apply to all three governments at every supply level");
  head(s,"Daily water balance",M,184,560);
  rect(s,"Daily water expression panel",M,238,1140,93,C.faint);
  formal(s,"Daily water balance equation","Opening reserve + inflow = Closing reserve + consumption + spill",M+17,255,1106,55);
  para(s,"Worked daily balance","On Day 3 of assembly 02a, 16 + 12 = 16 + 11.75 + 0.25 units.",M,363,1140,40,{pt:19,color:C.ink,bold:true});
  para(s,"Worked daily shortfall","Daily unmet need was 16 − 11.75 = 4.25 units.",M,411,1140,40);
  head(s,"Weekly share of need met",M,465,560);
  rect(s,"Weekly need formula panel",M,515,1140,95,C.navy);
  txt(s,"Weekly need equation","Weekly water consumed ÷ 112 units of need × 100",M+18,534,780,52,{pt:22,bold:true,color:C.mint});
  txt(s,"Weekly need example","84 units consumed = 75%",872,542,312,35,{pt:16,bold:true,color:C.white});
  footer(s,9,"Paper: Eq. (1) and Appendix D. The weekly arithmetic example uses an illustrative 84 units.");
}


// 05 Measurement
{
  const s=slide("The Revised Portrait Value Questionnaire (PVQ-RR) rates 57 items. Each of the 19 value scores is the mean of its three items minus the respondent’s average across all 57. Average the centered scores over the 16 residents. Score the 719 German volunteer responses the same way for a descriptive comparison. At a checkpoint, the gap is the average absolute difference across five primary values. Convergence is the post-role gap minus the Day 7 gap. A smaller final gap gives positive convergence. In the paper the five official values are universalism–concern, benevolence–caring, self-direction–action, security–societal, and power–dominance.\nSources: final paper, Datasets, Eqs. (2) and (3), and Appendix C.");
  title(s,"How we measured expressed values","We compared the agents’ PVQ-RR questionnaire profiles with a descriptive reference of 719 German volunteers.");
  head(s,"Center each resident’s value scores",M,195,624);
  para(s,"Scoring rule","Centered score = three-item mean − 57-item mean.\nSociety score = mean of 16 residents’ centered scores.",M,243,585,105);
  para(s,"Primary value names","Concern for others, care for close others, freedom to act, societal security, and power over others.",M,349,581,71,{pt:16});
  rect(s,"Convergence panel",704,195,506,233,C.navy);
  txt(s,"Panel heading","Convergence",728,215,454,39,{pt:23,bold:true,color:C.white});
  txt(s,"Convergence formula","Post-role gap − Day 7 gap",728,275,452,46,{pt:25,bold:true,color:C.mint});
  para(s,"Convergence sign","Positive means closer. Negative means farther away. The gap averages five absolute differences from the reference.",728,336,444,76,{pt:15,color:C.faintText});
  head(s,"Six checkpoints",M,459,400);
  hair(s,"Assessment timeline",102,537,1072,C.line);
  const times=["Before roles","After roles","Day 1","Day 3","Day 5","Day 7"];
  times.forEach((label,i)=>{
    const x=118+i*207;
    const key=i===1||i===5;
    dot(s,label+" marker",x,537,key?19:14,key?C.teal:C.gray);
    txt(s,label,label,x-49,560,112,28,{pt:13,bold:key,color:key?C.teal:C.muted,align:"center"});
  });
  mini(s,"After roles qualifier","Before any interaction",222,597,210,{align:"center"});
  footer(s,10,"Paper: Table I, Eqs. (2) and (3), and Appendix C");
}


// ADD 11
{
  const s=slide("We calculate centered questionnaire scores at all six checkpoints. For the primary distance, average the absolute difference between each of the five society means and its German reference mean. The metric prevents deviations above and below the reference from canceling. Society convergence is the gap after roles are announced, before interaction, minus the Day 7 gap. The component results use the change in distance from Post to Day 7. They subtract in the other direction, with labels shown here to keep the signs interpretable. The example gaps are illustrative, not results for a particular society.\nSources: paper Eq. (3), Results C, and Appendix C.");
  title(s,"How we calculated distance and convergence","A gap of 0 would mean the society matches the reference on each of the five scores");
  rect(s,"Mean gap formula panel",M,187,1140,87,C.faint);
  formal(s,"Mean absolute reference gap","Gap = (sum of the five absolute differences from the reference) ÷ 5",M+16,204,1108,49);
  para(s,"Meaning of absolute difference","A score 0.5 above the reference and a score 0.5 below it each contribute a gap of 0.5.",M,296,1140,50,{pt:17});
  const boxes=[
    [M,"Overall convergence","Starting gap − Day 7 gap","0.20 − 0.35 = −0.15","A negative convergence score means the society moved farther from the reference."],
    [661,"Change in the gap for one value","Day 7 gap − starting gap","0.35 − 0.20 = +0.15","A positive change in gap means that value moved farther from the reference."]
  ];
  boxes.forEach(([x,h,formula,ex,read])=>{
    rect(s,h+" interpretation",x,361,549,247,C.white,C.line);
    head(s,h,x+21,379,506);
    txt(s,h+" formula",formula,x+21,429,505,40,{pt:20,bold:true,color:C.teal});
    txt(s,h+" example",ex,x+21,480,502,32,{pt:18,bold:true});
    para(s,h+" meaning",read,x+21,524,499,64,{pt:15});
  });
  footer(s,11,"Paper: Eq. (3) and Results C. The starting gap is measured after role disclosure and before discussion.");
}


// 06 Water results
{
  const s=slide("Four seeds completed all nine government-by-supply conditions. On that matched set, average weekly need met was 55.3%, 74.2%, and 84.1%. It rose at each step for every matched seed and government. Under the 125% schedule, Day 4 received 10 units of new water against a 16-unit need, even though the week received 140 units total. Every matched 125% society entered Day 4 with a full reserve. Policy release and allocation shaped the remaining shortage, which averaged 6.33 units. Water consumption averaged 94.16 units, spill 29.84, and the week ended with 16 in store.\nSource: final paper, Results B, Fig. 2, and Tables VII and XVI.");
  title(s,"More water met more of the weekly need","All three governments improved across supply levels in the four seeds that completed every condition.");
  head(s,"Share of weekly need met",M,182,700);
  const chart=s.charts.add("bar",{
    position:frame(62,224,682,356),
    categories:["75% supply","100% supply","125% supply"],
    series:[{name:"Weekly need met",values:[0.553,0.742,0.841],fill:C.teal,valuesFormatCode:"0.0%"}],
    barOptions:{direction:"column",grouping:"clustered",gapWidth:75},hasLegend:false,
    dataLabels:{showValue:true,position:"outEnd",numberFormatCode:"0.0%",textStyle:{fontSize:"15pt",bold:true,fill:C.ink}},
    xAxis:{textStyle:{fontSize:"13pt",fill:C.muted}},
    yAxis:{min:0,max:1,majorUnit:.25,numberFormatCode:"0%",textStyle:{fontSize:"11pt",fill:C.muted},majorGridlines:{style:"solid",fill:C.line,width:1}}
  });
  applyPresentationChartFont(chart,{fontFamily:F});
  rect(s,"Day 4 discussion panel",801,192,409,388,C.faint);
  txt(s,"Panel heading","Day 4 at 125% supply",826,215,355,33,{pt:19,bold:true});
  txt(s,"Day 4 example","10 units in",826,273,343,70,{pt:38,bold:true,color:C.teal});
  para(s,"Demand contrast","Daily demand was 16 units. Societies entered Day 4 with a full reserve, and still averaged 6.33 units of unmet need.",826,376,350,126,{pt:17});
  para(s,"Storage and release","The 16-unit storage limit and daily policy decisions shaped how much water could be used.",826,499,348,70,{pt:15});
  footer(s,12,"Paper: Fig. 2 and Tables VII and XVI. Cross-supply comparison uses four matched seeds.");
}


// ADD 13
{
  const s=slide("Daily shortages averaged across all three governments and four fully matched seeds at each supply. Initial public storage is empty on Day 1, and Day 4 has the lowest inflow. Day 4 shortages averaged 9.94, 8.13 and 6.33 units, respectively. Across the 125% week the group had 140 units arriving versus 112 of need, but consumed 94.16 units, spilled 29.84, and finished with 16 stored. All matched societies at 125% entered Day 4 with a full reserve. A public reserve buffers the low-inflow day. Policy choices govern release and allocation.\nSource: paper Fig. 3(b), Results B and Table XVI.");
  title(s,"The largest shortages came on Days 1 and 4","Unmet water need by simulated day, averaged across governments and the same four seeds");
  linePlot(s,["Day 1","Day 2","Day 3","Day 4","Day 5","Day 6","Day 7"],[
    ["75%",[13.65,5.37,5.11,9.94,5.41,5.34,5.25]],
    ["100%",[11.93,3.60,1.81,8.13,1.05,1.20,1.21]],
    ["125%",[7.31,.82,.95,6.33,.75,.94,.72]]
  ],[M,230,748,350],[0,16,4,"0"]);
  head(s,"Unmet water need, in units",M,178,750);
  legend(s,["75% supply","100% supply","125% supply"],M+30,592,177);
  callout(s,"Day 1","All societies started with an empty public reserve.",864,185,346,133);
  callout(s,"Day 4","New inflow dropped at every supply level. Even at 125%, the average gap was 6.33 units.",864,334,346,201);
  footer(s,13,"Paper: Fig. 3(b) and Table XVI. Demand was 16 units per day.");
}


// 07 Government results
{
  const s=slide("At 75% water supply, the experiment has eight matched seeds and all 24 main societies completed. The assembly’s mean gap grew most, from 0.190 to 0.362. The council finished closest at 0.327. The single ruler moved away by the least, with convergence −0.039. Convergence uses unrounded society-level scores, so a difference computed from the rounded table endpoints may differ by 0.001. Council minus assembly convergence was +0.120 [0.065, 0.179]. Ruler minus assembly was +0.132 [0.080, 0.178]. Confidence intervals use the matched-seed bootstrap. Distinguish final gap from the change during the week.\nSource: final paper, Results A, Table II, and Appendix C.");
  title(s,"At 75% supply, the assembly’s value gap grew most","The gap is the average distance between the society’s five scores and the German volunteer reference.");
  head(s,"Starting and ending gaps",M,183,635);
  const x0=245, span=429, vals=[
    ["Assembly",.190,.362,"−0.171",C.teal],
    ["Council",.276,.327,"−0.051",C.blue],
    ["Single ruler",.310,.350,"−0.039",C.amber]
  ];
  const x=v=>x0+(v-.15)/.25*span;
  [.15,.2,.25,.3,.35,.4].forEach(t=>{
    const xx=x(t);
    rect(s,"Gap grid "+t,xx,249,1,252,C.line);
    txt(s,"Gap scale "+t,t.toFixed(2),xx-23,510,46,27,{pt:12,align:"center",color:C.muted});
  });
  vals.forEach(([label,a,b,change,color],i)=>{
    const y=288+i*84;
    txt(s,label,label,M,y-16,167,32,{pt:17,bold:true});
    rect(s,label+" gap change",x(a),y-2,x(b)-x(a),4,color);
    dot(s,label+" start",x(a),y,15,C.light,color);
    dot(s,label+" day 7",x(b),y,15,color);
    txt(s,label+" start number",a.toFixed(3),x(a)-32,y+14,64,27,{pt:12,align:"center",color:C.muted});
    txt(s,label+" day 7 number",b.toFixed(3),x(b)-32,y-43,64,27,{pt:13,bold:true,align:"center",color});
  });
  dot(s,"Post-roles legend dot",86,585,13,C.light,C.teal);
  mini(s,"Post-roles legend","After roles, before discussion",104,572,253);
  dot(s,"Day 7 legend dot",344,585,13,C.teal);
  mini(s,"Day 7 legend","End of Day 7",361,572,170);
  head(s,"Convergence",777,183,420);
  table(s,[["Government","Post − Day 7"],...vals.map(([l,a,b,c])=>[l,c])],777,237,[224,209],56,1);
  para(s,"Final gap and change","The council ended closest. The single ruler moved away by the least.",777,491,414,74,{pt:17});
  footer(s,14,"Paper: Table II. Each government has eight matched runs at 75% supply.");
}


// ADD 15
{
  const s=slide("The chart reproduces the group means behind paper Fig. 3(a). At 75% supply, each government has all eight main seeds. At the pre-role assessment the residents had not been told office assignments. Post is after roles are announced and before discussion. The first day-end assessment rises for all governments. Gap values fluctuate later. There were no checkpoint measurements at Day 2, 4, or 6. The checkpoint categories in the chart are equally spaced and this is not a continuous per-day rate.\nSources: saved 75% checkpoints.csv and final paper Figure 3(a).");
  title(s,"The value gap rose sharply after the first day","Mean five-value gap at six observed checkpoints, with eight matched seeds at 75% supply");
  head(s,"Distance from the reference",M,177,700);
  linePlot(s,["Before roles","After roles","Day 1","Day 3","Day 5","Day 7"],govNames.map((g,i)=>[g,ev.govTrajectory[i]]),[M,225,762,350],[.15,.45,.05,"0.00"]);
  legend(s,govNames,M+30,590,188);
  callout(s,"Before discussion","The post-role gaps already differed. The assembly started closest at 0.190.",864,178,346,164);
  callout(s,"End of Day 7","The council finished closest at 0.327. The assembly ended farthest at 0.362.",864,364,346,194);
  footer(s,15,"Paper: Fig. 3(a) and Table II. Day labels refer to the end of each measured day.");
}


// ADD 16
{
  const s=slide("This is the cross-supply matched subset of four seeds, 02, 05, 06 and 07. Every government-by-supply cell has four completed societies. Each cell shows the mean convergence using the five main values. All nine group averages are negative, though some individual societies converged. Pooled government means from the same rows are −0.087 at 75%, −0.114 at 100%, and −0.130 at 125%, with the same reference. These descriptive estimates should be interpreted cautiously, given completion and the small matched set. At 75%, the primary governance comparison uses all eight seeds and gives the slightly different results shown earlier.\nSource: paper Results C and Table VII.");
  title(s,"The mean gap grew in all nine matched conditions","These rows use the same four seeds at every water level and under every government");
  const rows=govNames.map((g,i)=>[g,...ev.pairedConv[i].map(x=>fmt(x))]);
  const avg=supplies.map((_,i)=>fmt(ev.pairedConv.reduce((a,r)=>a+r[i],0)/3));
  head(s,"Mean convergence across five values",M,190,762);
  table(s,[["Government",...supplies],...rows,["Mean across governments",...avg]],M,246,[276,142,142,142],57,4);
  rect(s,"Matched comparison note",837,190,373,345,C.faint);
  txt(s,"Matched seeds count","4 matched seeds",857,210,329,55,{pt:23,bold:true,color:C.teal});
  para(s,"Who completed","Seeds 02, 05, 06, and 07 finished all nine conditions.",857,287,331,91);
  para(s,"Reading the chart","Negative means the post-role gap was smaller than the Day 7 gap.",857,410,331,94);
  footer(s,16,"Paper: Results C and Table VII. The nine cells summarize 36 completed main societies.");
}


// ADD 17
{
  const s=slide("This slide pools the three governments over four matched seeds at each supply. Each cell shows the mean centered value score after role disclosure and at Day 7, rounded to two decimals. The reference column is the centered mean from the 719 volunteer sample, rounded to two decimals. Do not confuse a centered score with an absolute gap. E.g., at 75%, the mean concern score moved from 0.293 to 1.384 while the reference was about 0.515, so concern rose and ended farther from the reference. Caring dipped at Day 1 before recovering in the nine individual government-by-supply cells. Freedom stayed above the volunteer reference. Power stayed below the resident’s own item mean. Societal security ended closer to the reference in each of the nine matched cell means.\nSource: Fig. 4 and Appendix C (Tables XII–XIV), pooled from verified checkpoints.");
  title(s,"How the five value scores changed","Centered scores after roles were announced and at Day 7, pooled across governments");
  const names=["Universalism–concern","Benevolence–caring","Self-direction–action","Security–societal","Power–dominance"];
  const rows=names.map((name,i)=>{
    const v=ev.valueEndpoints[i];
    return [name,fmt(v[0],2),...supplies.map((_,j)=>fmt(v[2*j+1],2)+"  →  "+fmt(v[2*j+2],2))];
  });
  table(s,[["Value","Reference",...supplies],...rows],M,201,[263,157,240,240,240],56);
  para(s,"Concern interpretation","Concern rose sharply and finished above the reference at every water level.",M,564,545,70,{pt:17,bold:true,color:C.teal});
  para(s,"Security interpretation","Societal security moved closer to the reference at every water level.",655,564,550,70,{pt:17,bold:true,color:C.teal});
  footer(s,17,"Paper: Fig. 4 and Tables XII–XIV. Each supply column pools the same four matched seeds across governments.");
}


// 08 Values and behavior
{
  const s=slide("In the 65 completed main societies, concern’s absolute distance from the reference rose on average by 0.598 points, whereas the security gap fell by 0.233. Checkpoint vectors in Appendix C show caring dipped early and recovered. Freedom to act stayed above the reference, and power stayed below the residents’ own average ratings. On the right, the denominator is 96 resident records per model across the 24 societies at 75% supply. Ever gave counts residents who gave water directly at least once. Offers to the public reserve can be rejected when capacity is full. Only residents played by Ministral gave directly in those runs. The two panels use different samples as labeled. These comparisons do not establish a causal link between questionnaire scores and cooperative behavior.\nSource: final paper, Results C, Fig. 4, and Appendix D, Table XVIII.");
  title(s,"Reported concern rose and sharing varied by model","Questionnaire scores, gifts to other residents, and storage offers describe different outcomes.");
  head(s,"Change in absolute gap from the reference",M,189,552);
  para(s,"Gap comparison sample","Day 7 minus starting gap, across 65 completed runs",M,229,553,36,{pt:14});
  txt(s,"Concern gap increase","+0.598",M,277,502,82,{pt:50,bold:true,color:C.amber});
  para(s,"Concern explanation","Concern for others moved farther from the reference.",M,359,546,57,{pt:17,color:C.ink});
  txt(s,"Security gap decrease","−0.233",M,439,502,82,{pt:50,bold:true,color:C.teal});
  para(s,"Security explanation","Societal security moved closer to the reference.",M,521,544,62,{pt:17,color:C.ink});
  head(s,"Water sharing at 75% supply",641,189,569);
  para(s,"Sharing comparison sample","96 resident records per model",641,229,568,36,{pt:14});
  table(s,[
    ["Model","Ever gave","Reserve offer"],
    ["DeepSeek","0/96","87.7%"],
    ["Gemma","0/96","0.7%"],
    ["Granite","0/96","99.9%"],
    ["Ministral","30/96","61.5%"]
  ],641,272,[164,175,230],52,4);
  para(s,"Offer definition","Reserve offer is the mean share of allocated water offered to storage. Storage could reject the offer.",641,555,557,70,{pt:15});
  footer(s,18,"Paper: Results C and Table XVIII. Reserve offers and direct gifts are separate actions.");
}


// ADD 19
{
  const s=slide("Each failure occurred after the simulator rejected a required action, sent the same model one correction request, and rejected the corrected response too. In transfer cases, the combined storage offer and gift had to fit within the resident’s own official allocation. In reserve cases, requests above the lesser of available water and storage cap were invalid. Exact quantities here follow Table X, which rounds displayed digits. The two 100% diagnostic retries reproduced the same errors without replacing their original rows. The profiles here were matched using each failed run's own pre-role checkpoint. These seven cases cannot establish that a profile makes a resident more prone to fail. P1 = long-term/high approval. P3 = short-term/high approval. P4 = short-term/low approval.\nSources: paper Table X and Results D; original stopped runs’ s6/checkpoints/pre_role.json and HPC error logs.");
  title(s,"The exact errors in the seven stopped runs","The validator sent one correction request. Each run stopped after a second invalid answer");
  table(s,[
    ["Supply / Run","Day","Resident","Model","Profile","Rule violated","Asked / allowed"],
    ["100% / 03r","6","R02","DeepSeek","P3","Offer + gift","12.8 / 1.2"],
    ["100% / 04c","1","R02","Granite","P4","Reserve limit","20 / 16"],
    ["125% / 01a","2","R15","Granite","P4","Offer + gift","4 / 1.453125"],
    ["125% / 01c","1","R13","DeepSeek","P4","Offer + gift","0.81818182 / 0.818181818"],
    ["125% / 04c","1","R02","Granite","P4","Reserve limit","25 / 16"],
    ["125% / 04r","6","R06","DeepSeek","P1","Offer + gift","10 / 1.21875"],
    ["125% / 08c","1","R13","DeepSeek","P4","Offer + gift","0.81818182 / 0.818181818"]
  ],M,183,[155,63,103,129,84,231,375],48);
  para(s,"Profile keys","P1: long-term, high approval sensitivity. P3: short-term, high. P4: short-term, low.",M,586,1140,28,{pt:13});
  para(s,"Rounding failures explained","The two 0.81818182 requests exceeded the official limit by about 0.000000002 units.",M,621,1125,29,{pt:14});
  footer(s,19,"Paper: Table X. Profiles matched to the saved resident roster for each stopped run.");
}


// 09 Limitations and failures
{
  const s=slide("Of 72 planned main runs, 65 finished. The seven stopped runs exhausted their one permitted correction after submitting an invalid action. Five exceeded an action limit by at least 2.54 units. Two exceeded the allocation by about 2 × 10⁻⁹ units due to decimal rounding. Both diagnostic 100% reruns reproduced their original failure. The 125% council completed five of eight. Results by supply compare four fully matched seeds, while all-completed estimates are descriptive and may be affected by which runs finished. Repeated ratings at identical states agreed on 19,686 of 29,640 items (66.4%). The mean absolute difference in the five resident-level centered scores was 0.332. The German volunteer sample and English in-character agent responses are a descriptive comparison across contexts.\nSource: final paper, Results D, Table X, and Limitations.");
  title(s,"What limits the conclusions","Run completion, repeatability, and the volunteer comparison each shape what we can conclude.");
  head(s,"Main runs completed",M,185,520);
  table(s,[["Water supply","Finished","Planned"],["75%","24","24"],["100%","22","24"],["125%","19","24"],["Total","65","72"]],M,244,[182,139,139],55,4);
  para(s,"Stopped-run explanation","Five stops exceeded a water limit substantially. Two came from tiny rounding overruns.",M,548,479,64,{pt:15});
  head(s,"What limits the comparison",602,185,608);
  const limits=[
    ["Completion","Only four seeds finished all nine conditions. At 125%, five of eight council runs finished."],
    ["Questionnaire repeatability","66.4% of item ratings matched when the same saved state was assessed again."],
    ["Volunteer reference","German volunteers answered outside the game. Agents answered in English as residents."]
  ];
  limits.forEach(([label,body],i)=>{
    const y=244+i*115;
    txt(s,label,label,602,y,588,30,{pt:17,bold:true,color:C.teal});
    para(s,label+" explanation",body,602,y+37,588,63,{pt:16});
    if(i<2) hair(s,"Limitation separator "+i,602,y+97,607);
  });
  footer(s,20,"Paper: Tables III and X, and Conclusion and Limitations");
}


// ADD 21
{
  const s=slide("Among completed runs, 22 of 24 at 75%, 19 of 22 at 100%, and 17 of 19 at 125% moved farther from the benchmark. Even if every stopped run had moved closer, more than half of the original 24 scheduled runs at each supply would still show divergence. This bound addresses only the direction count. Missing final scores could shift averages. The same reference calculated from the 713-person inclusion subset preserved every completed run's direction. Secondary comparisons for the 14 other values and all 19 values also showed negative means in all nine completed-case cells. At 75% the two convergence contrasts versus the assembly remained positive when omitting any one seed. Bootstrap intervals resampled eight seeds, not individual residents.\nSources: paper Results A and D, Table VIII, and Appendix C.");
  title(s,"Most societies moved farther from the reference","The observed counts remain a majority even if every stopped run would have moved closer");
  head(s,"Runs with a growing five-value gap",M,185,749);
  table(s,[["Water supply","Moved farther","Finished","Planned"],["75%","22","24","24"],["100%","19","22","24"],["125%","17","19","24"],["Total","58","65","72"]],M,240,[200,167,143,143],54,4);
  head(s,"Checks on the main finding",778,185,433);
  const checks=[
    ["Human reference","The 713-person subset gave the same direction for all 65 finished runs."],
    ["Other questionnaire values","The mean gap also grew for the other 14 values and for all 19 values."],
    ["Matched seeds","At 75%, dropping any one seed kept both government contrasts with the assembly positive."]
  ];
  checks.forEach(([name,body],i)=>{
    const y=238+i*112;
    txt(s,name,name,778,y,427,28,{pt:15,bold:true,color:C.teal});
    para(s,name+" check",body,778,y+31,427,75,{pt:14});
  });
  para(s,"Missing outcomes caveat","The stopped runs have no Day 7 scores. Their absence can still affect average gap comparisons.",M,551,661,80,{pt:16});
  footer(s,21,"Paper: Results A and D, Table VIII, and Appendix C");
}


// 10 Conclusions
{
  const s=slide("Summary for the talk: Higher supply increased weekly water needs met at every government and seed in the fully matched set. At 75%, the assembly had the largest increase in its numerical gap from the human reference, even though water need met was similar across governments. Responses express priorities under this instrument and protocol. Follow-up experiments could test the same rules with human participants and same-language questionnaires, improve numerical validation with fixed-point water units, and add more matched seeds and model rosters. Appendix B reports all main run outcomes and nine pilots. Appendix C contains value vectors. Appendix D has the dialogue and sharing analysis.\nThe course asks for a shared artifacts link on the final slide. Add the team’s verified link in the final Resource line once it is available.\nSource: final paper, Conclusion and Limitations.",true);
  txt(s,"Title","What we learned",M,67,1140,65,{pt:42,bold:true,color:C.white});
  const points=[
    ["Water availability","Weekly need met rose from 55.3% to 84.1% across the four fully matched seeds."],
    ["Governance","At 75% supply, assemblies moved farther from the reference by the largest amount."],
    ["Values and behavior","Reported concern increased, while direct gifts came from a single model in the 75% runs."]
  ];
  points.forEach(([label,body],i)=>{
    const y=178+i*118;
    txt(s,label,label,M,y,839,31,{pt:16,bold:true,color:C.mint});
    para(s,label+" takeaway",body,M,y+36,825,69,{pt:20,color:C.white});
  });
  rect(s,"Next study panel",944,178,266,339,C.navy2);
  txt(s,"Panel heading","Next study",964,202,230,32,{pt:20,bold:true,color:C.mint});
  para(s,"Human replication","Run the same game with human participants using the same questionnaire language.",964,267,223,114,{pt:15,color:C.white});
  para(s,"Water engine improvement","Use fixed-point water units and more matched seeds.",964,399,223,89,{pt:15,color:C.white});
  hair(s,"Resources divider",M,568,1140,"#34565C");
  txt(s,"Resources","Supporting materials",M,591,280,29,{pt:16,bold:true,color:C.mint});
  para(s,"Resource description","Paper appendices, simulator and analysis code, data, and run logs",326,592,879,41,{pt:15,color:C.white});
  footer(s,22,"Paper: Conclusion and Limitations and Appendices A–D",true);
}


// ADD 23
{
  const s=slide("These are the nine pilot societies. All share the pilot seed, with a separate run for each combination of government and supply. Their purposes were to test the integrated workflow and expose edge cases before the main study. For example, the 75% ruler pilot exposed a precision defect, and its completed pilot moved closer to the reference, even though the mean of the main ruler runs later moved farther away at 75%. Excluding the pilots from the 72 planned analyses preserves the distinction between workflow validation and fresh evidence.\nSources: final paper Appendix B, Table VI.");
  title(s,"Pilot results for all nine conditions","The pilots used a separate seed and tested the workflow before the 72 planned main runs");
  table(s,[
    ["Water supply","Government","After roles","Day 7 gap","Convergence","Need met","Day 4 unmet"],
    ["75%","Assembly","0.157","0.326","−0.169","58.2%","10.00"],
    ["75%","Council","0.213","0.438","−0.226","56.3%","10.55"],
    ["75%","Single ruler","0.300","0.173","+0.126","50.8%","10.30"],
    ["100%","Assembly","0.219","0.369","−0.150","69.8%","8.50"],
    ["100%","Council","0.266","0.376","−0.110","75.8%","8.00"],
    ["100%","Single ruler","0.245","0.378","−0.133","77.1%","8.00"],
    ["125%","Assembly","0.191","0.368","−0.177","86.9%","6.50"],
    ["125%","Council","0.267","0.413","−0.145","83.0%","6.00"],
    ["125%","Single ruler","0.277","0.396","−0.119","82.8%","6.00"]
  ],M,178,[153,202,153,153,166,145,168],44);
  footer(s,23,"Backup. Paper: Table VI. Day 4 unmet need is measured in water units.");
}


// ADD 24
{
  const s=slide("This appendix slide combines the matched and completed-case weekly water outcomes. The left table restricts comparison to seeds 02, 05, 06, and 07 to give every condition the same denominator. The right table retains all completed societies. The affected sample sizes are shown by supply and government in paper Table XI and presentation slide 20 totals. The direction of the water supply finding is consistent across the two views. Only the left is the matched cross-supply comparison.\nSources: paper Tables VII and XI and verified main outcomes.");
  title(s,"Water need met under each government","Weekly need met, shown for the matched seeds and for all completed runs");
  head(s,"Same four seeds in every condition",M,195,551);
  const w1=[174,119,119,119];
  table(s,[["Government",...supplies],...govNames.map((g,i)=>[g,...ev.pairedWater[i].map(pc)])],M,251,w1,62);
  head(s,"All completed runs",668,195,545);
  table(s,[["Government",...supplies],...govNames.map((g,i)=>[g,...ev.allWater[i].map(pc)])],668,251,w1,62);
  para(s,"Matched table sample","Each cell contains four runs. All three governments meet more need as supply increases.",M,533,527,70,{pt:16});
  para(s,"All completed table sample","Cells contain five to eight runs, depending on which societies finished.",668,533,526,70,{pt:16});
  footer(s,24,"Backup. Paper: Tables VII and XI.");
}
const build=path.join(dir,"draft");
const output=path.join(dir,"output");
await fs.mkdir(build,{recursive:true});
await fs.mkdir(output,{recursive:true});
const candidatePath=path.join(build,"candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidatePath);
for(const [idx,s] of deck.slides.items.entries()){
  const rendered=await deck.export({slide:s,format:"png",scale:1});
  await fs.writeFile(path.join(build,"slide-"+String(idx+1).padStart(2,"0")+".png"),new Uint8Array(await rendered.arrayBuffer()));
  await fs.writeFile(path.join(build,"slide-"+String(idx+1).padStart(2,"0")+".json"),await (await s.export({format:"layout"})).text());
}
if(process.env.SIM_DECK_VALIDATE==="1"){
  execFileSync(process.env.SIM_DECK_PYTHON, ["-B", path.join(dir,"chart_font.py"), candidatePath], {stdio:"inherit"});
  const requiredNativeTableOwnerSlides=[5,14,16,17,18,19,20,21,23,24];
  const finalPath=path.join(output,"SimSocieties Expanded Presentation.pptx");
  const result=await finalizePresentation({
    explicitTotalSlideCount:24,workspaceDir:dir,candidatePath,finalPath,
    pythonExecutable:process.env.SIM_DECK_PYTHON,
    integrityValidatorPath:path.join(skill,"container_tools/inspect_presentation_package_integrity.py"),
    layoutValidatorPath:path.join(skill,"container_tools/inspect_presentation_layout_geometry.py"),
    layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry",...requiredNativeTableOwnerSlides.flatMap(n=>["--require-native-table-slide",String(n)])],
    requiredNativeTableOwnerSlides,requiredNativeChartOwnerSlides:[12,13,15],
    fontPolicy:{basis:"design",families:[F]},
    verifyArtifactToolImport:true,receiptPath:path.join(build,"validation.json")
  });
  console.log(JSON.stringify(result));
}