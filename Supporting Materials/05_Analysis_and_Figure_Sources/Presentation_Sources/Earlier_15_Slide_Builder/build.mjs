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
  mini(s,"Slide number",String(n).padStart(2,"0")+" / 15",1133,679,77,{align:"right",color:dark?C.faintText:C.muted});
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
  head(s,"What stayed fixed across a seed",640,368,540);
  para(s,"Matched comparisons","A seed assigns residents, needs, and offices. We reuse the same starting roster across governments and water levels.",640,416,560,87);
  para(s,"Fresh comparison","The main study used eight fresh seeds after the pilot checks.",640,519,550,65);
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



// 06 The daily decision and discussion
{
  const s=slide("One simulated day is a single water-policy and accounting cycle. Each society goes through that cycle seven times. The simulator freezes the public context before calling any resident in a stage. Each resident has access to their own private state and the same public history. All 16 residents submit initial proposals, one public reply, and a final proposal. Each public message can have up to 60 words. The simulator shuffles display order using the seed, day and stage and releases the batch together. The next stage sees the complete previous stage. There are 48 messages per day, 336 over seven complete days. Voting and voluntary transfers are separate decisions. Logs from the 65 completed H200 runs show a typical simulated day of 3–3½ wall-clock minutes, or about 24 minutes for seven days. Questionnaires were scored afterward from saved checkpoints.\nSources: paper Fig. 1 and Methods B, simulator.py and archived model-call logs.");
  title(s,"A simulated day is one decision cycle","The public reserve carries forward. Each society repeats the cycle seven times");
  const steps=[
    ["Water arrives","Show the day’s inflow and the opening reserve."],
    ["Public discussion","Collect three messages from each resident."],
    ["Choose a policy","Apply the vote, runoff, or ruler’s choice."],
    ["Allocate and settle","Allocate water, apply transfers, and update reserves."]
  ];
  steps.forEach(([label,detail],i)=>{
    const x=M+i*291;
    rect(s,label+" stage",x,183,266,117,i%2===0?C.faint:C.white,C.line);
    txt(s,label,label,x+14,199,238,32,{pt:17,bold:true,color:C.teal});
    para(s,label+" detail",detail,x+14,246,239,49,{pt:13});
    if(i<3) stepArrow(s,x+265,223);
  });
  head(s,"Three discussion stages",M,324,688);
  [
    ["Initial proposal","Suggest a policy and explain why."],
    ["Reply","Read all 16 initial proposals and respond once."],
    ["Final proposal","Read the replies, then keep or revise the policy."]
  ].forEach(([label,detail],i)=>{
    const y=375+i*47;
    txt(s,label,label,M,y,195,29,{pt:15,bold:true,color:C.teal});
    txt(s,label+" detail",detail,272,y,522,29,{pt:15});
    hair(s,label+" divider",M,y+36,704);
  });
  para(s,"Shared context and display order","Messages are capped at 60 words. Everyone gets the same public context within each stage. The simulator shuffles the 16 messages and publishes them together.",M,528,705,90,{pt:15});
  rect(s,"H200 timing panel",827,324,383,284,C.navy);
  txt(s,"H200 daily runtime","3–3½ minutes",850,344,338,55,{pt:29,bold:true,color:C.mint});
  mini(s,"Daily runtime label","Typical time per simulated day",851,409,326,{color:C.white});
  txt(s,"H200 weekly runtime","About 24 minutes",850,449,338,49,{pt:26,bold:true,color:C.mint});
  mini(s,"Weekly runtime label","All seven days on the H200",851,506,326,{color:C.white});
  para(s,"Questionnaire timing","Questionnaires were scored afterward.",851,555,331,41,{pt:13,color:C.faintText});
  footer(s,6,"Paper: Fig. 1 and Methods B. Timings are from the 65 completed main runs.");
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
  footer(s,7,"Paper: Appendix D. The public log contains the complete discussion.");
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
  footer(s,8,"Paper: Eq. (1) and Appendix D. The weekly arithmetic example uses an illustrative 84 units.");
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
  para(s,"Convergence sign","Average the five absolute differences to get the gap. A rise from 0.20 to 0.35 gives −0.15 convergence.",728,336,444,76,{pt:15,color:C.faintText});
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
  footer(s,9,"Paper: Table I, Eqs. (2) and (3), and Appendix C");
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
  footer(s,10,"Paper: Fig. 2 and Tables VII and XVI. Cross-supply comparison uses four matched seeds.");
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
  footer(s,11,"Paper: Table II. Each government has eight matched runs at 75% supply.");
}



// ADD 17
{
  const s=slide("This slide pools the three governments over four matched seeds at each supply. Each cell shows the mean centered value score after role disclosure and at Day 7, rounded to two decimals. The reference column is the centered mean from the 719 volunteer sample, rounded to two decimals. Do not confuse a centered score with an absolute gap. E.g., at 75%, the mean concern score moved from 0.293 to 1.384 while the reference was about 0.515, so concern rose and ended farther from the reference. Caring dipped at Day 1 before recovering in the nine individual government-by-supply cells. Freedom stayed above the volunteer reference. Power stayed below the resident’s own item mean. Societal security ended closer to the reference in each of the nine matched cell means. In the separate 75% sharing check, only Ministral residents made direct gifts (30 of 96), even though all four model groups reported more concern. See Appendix D for details.\nSource: Fig. 4 and Appendix C (Tables XII–XIV), pooled from verified checkpoints.");
  title(s,"How the five value scores changed","Centered scores after roles were announced and at Day 7, pooled across governments");
  const names=["Universalism–concern","Benevolence–caring","Self-direction–action","Security–societal","Power–dominance"];
  const rows=names.map((name,i)=>{
    const v=ev.valueEndpoints[i];
    return [name,fmt(v[0],2),...supplies.map((_,j)=>fmt(v[2*j+1],2)+"  →  "+fmt(v[2*j+2],2))];
  });
  table(s,[["Value","Reference",...supplies],...rows],M,201,[263,157,240,240,240],56);
  para(s,"Concern interpretation","Concern rose sharply and finished above the reference at every water level.",M,564,545,70,{pt:17,bold:true,color:C.teal});
  para(s,"Security interpretation","Societal security moved closer to the reference at every water level.",655,564,550,70,{pt:17,bold:true,color:C.teal});
  footer(s,12,"Paper: Fig. 4 and Tables XII–XIV. Each supply column pools the same four matched seeds across governments.");
}



// The stopped runs
{
  const s=slide("All seven main stops were invalid required actions that remained invalid after the single permitted correction. There were two stops at 100% and five at 125%. In 100% run 03r, DeepSeek resident R02 (P3) on Day 6 offered and gifted a combined 12.8 with 1.2 allowed. In 100% run 04c, Granite R02 (P4) on Day 1 requested a policy reserve of 20 with 16 allowed. Both errors reproduced on diagnostic reruns. The five 125% stops were 01a on Day 2 (Granite R15 P4, 4 vs 1.453125 for offer + gift); 01c on Day 1 (DeepSeek R13 P4, rounded 0.81818182 vs 0.818181818 for offer + gift); 04c on Day 1 (Granite R02 P4, reserve 25 vs 16); 04r on Day 6 (DeepSeek R06 P1, offer + gift 10 vs 1.21875); and 08c on Day 1 (DeepSeek R13 P4, same rounding failure as 01c). P1 is long-term with high approval sensitivity, P3 is short-term with high sensitivity, P4 is short-term with low sensitivity. These are recorded cases, not evidence of a profile-level error tendency.\nSources: paper Table X, saved errors and resident rosters.");
  title(s,"Why seven main runs stopped","Each invalid action still broke a water rule after one correction request");
  table(s,[
    ["What went wrong","Runs","Example requested / allowed"],
    ["Offer and gift exceeded allocation","3","DeepSeek P3: 12.8 / 1.2 units"],
    ["Proposed reserve exceeded the limit","2","Granite P4: 25 / 16 units"],
    ["Rounding put a transfer above its limit","2","DeepSeek P4: 0.81818182 / 0.818181818"]
  ],M,207,[502,114,524],69);
  rect(s,"Failure counts callout",M,531,1140,76,C.faint);
  txt(s,"Supply levels and retries","Two stopped at 100% supply and five at 125%. Both 100% diagnostic retries reproduced the errors.",M+13,544,1102,49,{pt:17,bold:true,color:C.teal});
  footer(s,13,"Paper: Table X lists each failure. Speaker notes include all seven cases and their resident profiles.");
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
  footer(s,14,"Paper: Tables III and X, and Conclusion and Limitations");
}



// 10 Conclusions
{
  const s=slide("Summary for the talk: Higher supply increased weekly water needs met at every government and seed in the fully matched set. At 75%, the assembly had the largest increase in its numerical gap from the human reference, even though water need met was similar across governments. Responses express priorities under this instrument and protocol. Follow-up experiments could test the same rules with human participants and same-language questionnaires, improve numerical validation with fixed-point water units, and add more matched seeds and model rosters. Appendix B reports all main run outcomes and nine pilots. Appendix C contains value vectors. Appendix D has the dialogue and sharing analysis.\nSource: final paper, Conclusion and Limitations.",true);
  txt(s,"Title","What we learned",M,67,1140,65,{pt:42,bold:true,color:C.white});
  const points=[
    ["Water availability","Weekly need met rose from 55.3% to 84.1% across the four fully matched seeds."],
    ["Governance","At 75% supply, assemblies moved farther from the reference by the largest amount."],
    ["Expressed values","Concern for others moved farther from the reference. Societal security moved closer."]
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
  footer(s,15,"Paper: Conclusion and Limitations and Appendices A–D",true);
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
  const requiredNativeTableOwnerSlides=[5,11,12,13,14];
  const finalPath=path.join(output,"SimSocieties Presentation - 15 Slides.pptx");
  const result=await finalizePresentation({
    explicitTotalSlideCount:15,workspaceDir:dir,candidatePath,finalPath,
    pythonExecutable:process.env.SIM_DECK_PYTHON,
    integrityValidatorPath:path.join(skill,"container_tools/inspect_presentation_package_integrity.py"),
    layoutValidatorPath:path.join(skill,"container_tools/inspect_presentation_layout_geometry.py"),
    layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry",...requiredNativeTableOwnerSlides.flatMap(n=>["--require-native-table-slide",String(n)])],
    requiredNativeTableOwnerSlides,requiredNativeChartOwnerSlides:[10],
    fontPolicy:{basis:"design",families:[F]},
    verifyArtifactToolImport:true,receiptPath:path.join(build,"validation.json")
  });
  console.log(JSON.stringify(result));
}