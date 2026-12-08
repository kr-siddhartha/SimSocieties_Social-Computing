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
  mini(s,"Slide number",String(n).padStart(2,"0")+" / 10",1133,679,77,{align:"right",color:dark?C.faintText:C.muted});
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

// 05 Measurement
{
  const s=slide("The Revised Portrait Value Questionnaire (PVQ-RR) rates 57 items. Each of the 19 value scores is the mean of its three items minus the respondent’s average across all 57. Average the centered scores over the 16 residents. Score the 719 German volunteer responses the same way for a descriptive comparison. At a checkpoint, the gap is the average absolute difference across five primary values. Convergence is the post-role gap minus the Day 7 gap. A smaller final gap gives positive convergence. In the paper the five official values are universalism–concern, benevolence–caring, self-direction–action, security–societal, and power–dominance.\nSources: final paper, Datasets, Eqs. (2) and (3), and Appendix C.");
  title(s,"How we measured expressed values","We compared the agents’ PVQ-RR questionnaire profiles with a descriptive reference of 719 German volunteers.");
  head(s,"From 57 answers to five primary scores",M,195,624);
  para(s,"Scoring rule","For each value, average its three answers and subtract the resident’s overall questionnaire average. Then average across the 16 residents.",M,243,585,105);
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
  footer(s,5,"Paper: Table I, Eqs. (2) and (3), and Appendix C");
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
  footer(s,6,"Paper: Fig. 2 and Tables VII and XVI. Cross-supply comparison uses four matched seeds.");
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
  footer(s,7,"Paper: Table II. Each government has eight matched runs at 75% supply.");
}

// 08 Values and behavior
{
  const s=slide("In the 65 completed main societies, concern’s absolute distance from the reference rose on average by 0.598 points, whereas the security gap fell by 0.233. Checkpoint vectors in Appendix C show caring dipped early and recovered. Freedom to act stayed above the reference, and power stayed below the residents’ own average ratings. On the right, the denominator is 96 resident records per model across the 24 societies at 75% supply. Ever gave counts residents who gave water directly at least once. Offers to the public reserve can be rejected when capacity is full. Only residents played by Ministral gave directly in those runs. The two panels use different samples as labeled. These comparisons do not establish a causal link between questionnaire scores and cooperative behavior.\nSource: final paper, Results C, Fig. 4, and Appendix D, Table XVIII.");
  title(s,"Reported concern rose and sharing varied by model","Questionnaire scores, gifts to other residents, and storage offers describe different outcomes.");
  head(s,"Change in gap from the reference",M,189,552);
  para(s,"Gap comparison sample","Centered score points across 65 completed main runs",M,229,553,36,{pt:14});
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
  footer(s,8,"Paper: Results C and Table XVIII. Reserve offers and direct gifts are separate actions.");
}

// 09 Limitations and failures
{
  const s=slide("Of 72 planned main runs, 65 finished. The seven stopped runs exhausted their one permitted correction after submitting an invalid action. Five exceeded an action limit by at least 2.54 units. Two exceeded the allocation by about 2 × 10⁻⁹ units due to decimal rounding. Both diagnostic 100% reruns reproduced their original failure. The 125% council completed five of eight. Results by supply compare four fully matched seeds, while all-completed estimates are descriptive and may be affected by which runs finished. Repeated ratings at identical states agreed on 19,686 of 29,640 items (66.4%). The mean absolute difference in the five resident-level centered scores was 0.332. The German volunteer sample and English in-character agent responses are a descriptive comparison across contexts.\nSource: final paper, Results D, Table X, and Limitations.");
  title(s,"Seven runs stopped and the benchmark has limits","The failed runs are part of the experimental record.");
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
  footer(s,9,"Paper: Tables III and X, and Conclusion and Limitations");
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
  footer(s,10,"Paper: Conclusion and Limitations and Appendices A–D",true);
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
  const requiredNativeTableOwnerSlides=[7,8,9];
  const finalPath=path.join(output,"SimSocieties Final Presentation.pptx");
  const result=await finalizePresentation({
    requestedSlideCount:10,maxTotalSlideCount:10,workspaceDir:dir,candidatePath,finalPath,
    pythonExecutable:process.env.SIM_DECK_PYTHON,
    integrityValidatorPath:path.join(skill,"container_tools/inspect_presentation_package_integrity.py"),
    layoutValidatorPath:path.join(skill,"container_tools/inspect_presentation_layout_geometry.py"),
    layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry",...requiredNativeTableOwnerSlides.flatMap(n=>["--require-native-table-slide",String(n)])],
    requiredNativeTableOwnerSlides,requiredNativeChartOwnerSlides:[6],
    fontPolicy:{basis:"design",families:[F]},
    verifyArtifactToolImport:true,receiptPath:path.join(build,"validation.json")
  });
  console.log(JSON.stringify(result));
}