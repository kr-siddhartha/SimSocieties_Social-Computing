
import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-1169-0_26.1130.1169.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";
import { makeSpeakerNotesParagraphs, applyPresentationChartFont } from "file:///C:/Users/Anvay 4/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.11929/skills/presentations/container_tools/artifact_tool_utils.mjs";

const P = JSON.parse(await fs.readFile("pilot.json", "utf8"));
const deck = Presentation.create({slideSize: {width:1280,height:720}});
const font = "Arial";
const ink="#173041", mid="#4B6070", navy="#102B3B", paper="#F8FAFB", white="#FFFFFF";
const grid="#DCE6EA", pale="#EDF4F6", teal="#16796E";
const govt = [
  {key:"assembly", name:"Assembly", color:"#007C76"},
  {key:"council", name:"Council", color:"#A23E24"},
  {key:"single_ruler", name:"Single ruler", color:"#365EAF"},
];
const levels = ["75","100","125"];
const checks=["pre_role","post_role_pre_interaction","day_1_end","day_3_end","day_5_end","day_7_end"];
const fullChecks=["Before roles","After roles","Day 1","Day 3","Day 5","Day 7"];
const shortChecks=["Pre","Post","D1","D3","D5","D7"];
const keys=["universalism_concern","benevolence_caring","self_direction_action","security_societal","power_dominance"];
const names=["Concern for others","Caring for close others","Freedom to act","Societal security","Power over others"];
const headings=["Concern for\nothers","Caring for\nclose others","Freedom\nto act","Societal\nsecurity","Power over\nothers"];
const reference=P["75"].benchmark_centered_means;
const chartSources=[];
const sourceName="SimSocieties pilot reports, shared seed 20261113";
const noLine = {style:"solid", fill:"none", width:0};
const line=(fill,width=1,style="solid")=>({fill,width,style});
function tx(s,name,value,x,y,w,h,opt={}){
  const box=s.shapes.add({name,geometry:"textbox",position:{left:x,top:y,width:w,height:h},line:noLine,fill:"none"});
  box.text=value;
  box.text.style={typeface:font,fontSize:(opt.size||17)+"pt",color:opt.color||ink,bold:opt.bold||false,italic:opt.italic||false,alignment:opt.align||"left",verticalAlignment:opt.vertical||"top",insets:0,wrap:opt.wrap||"none"};
  return box;
}
function rect(s,name,x,y,w,h,fill){
  return s.shapes.add({name,geometry:"rect",position:{left:x,top:y,width:w,height:h},fill,line:noLine});
}
function notes(s,cues,measure,level){
  const loc=level ? level+"% supply pilot summary" : "75%, 100% and 125% supply pilot summaries";
  s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources:[loc+" (summary.json), "+measure+"."]});
}
function page(title,sub,foot=sourceName){
  const s=deck.slides.add();
  s.background.fill=paper;
  tx(s,"Title",title,58,38,1164,55,{size:32,bold:true});
  if(sub) tx(s,"Subtitle",sub,59,101,1162,32,{size:16,color:mid});
  tx(s,"Source note",foot,59,682,1162,20,{size:10.5,color:mid,italic:true});
  return s;
}
function section(s,title,x,y,w){
  tx(s,"Panel heading",title,x,y,w,30,{size:17,bold:true});
}
function legend(s,entries,x,y){
  for(const e of entries){
    if(e.dashed){
      for(let k=0;k<3;k++)rect(s,e.name+" legend",x+k*8,y+10,5,3,e.color);
    } else rect(s,e.name+" legend",x,y+10,22,4,e.color);
    tx(s,e.name+" legend label",e.name,x+30,y,e.space-26,23,{size:12,color:mid});
    x+=e.space;
  }
}
function govLegend(s,y,benchmark){
  const entries=govt.map((g,i)=>({...g,space:[116,110,139][i]}));
  if(benchmark)entries.push({name:"German reference",color:"#64747B",space:170,dashed:true});
  legend(s,entries,61,y);
}
function table(s,values,widths,y,headerH,rowH,opt={}){
  const width=widths.reduce((x,n)=>x+n,0);
  const t=s.tables.add({rows:values.length,columns:widths.length,left:59,top:y,width,height:headerH+rowH*(values.length-1),columnWidths:widths,values});
  t.styleOptions={headerRow:false,totalRow:false,firstColumn:false,lastColumn:false,bandedRows:false,bandedColumns:false};
  t.borders.assign({style:"solid",fill:grid,width:0.55});
  t.cells.block({row:0,column:0,rowCount:values.length,columnCount:widths.length}).assign({
    margins:{left:10,right:12,top:1,bottom:1},anchor:"middle",
  });
  for(let i=0;i<values.length;i++){
    t.rows[i].height=i===0?headerH:rowH;
    const highlight=opt.highlight?.(i);
    const alt=i>0 && (opt.band?.(i) ?? (i%2===0));
    for(let j=0;j<widths.length;j++){
      const cell=t.getCell(i,j);
      cell.fill=i===0?navy:highlight?pale:alt?"#F2F6F8":white;
      let color=i===0?white:ink;
      if(i>0 && opt.color?.(i,j,values[i][j]))color=opt.color(i,j,values[i][j]);
      cell.text.style={
        typeface:font,fontSize:(i===0?opt.headerFont||12:opt.size||13)+"pt",
        bold:i===0||Boolean(highlight)||Boolean(opt.bold?.(i,j)),color,
        alignment:j<(opt.leftCols??2)?"left":"right",verticalAlignment:"middle",wrap:"none",
      };
    }
  }
  return t;
}
const chartNumber={value:0};
function plot(s,type,x,y,w,h,categories,series,axis,citation){
  const baseAxis={textStyle:{typeface:font,fontSize:12,color:mid}};
  const config={
    position:{left:x,top:y,width:w,height:h},categories,series:series.map(s=>({...s,values:s.values.map(v=>Number(v.toFixed(6)))})),hasLegend:false,
    xAxis:{...baseAxis, position:"bottom",tickLabelPosition:"low",line:line("#B9C8CE",1)},
    yAxis:{...baseAxis,...axis,position:"left",majorGridlines:line(grid,1)},
    chartFill:white,plotAreaFill:white,
  };
  if(type==="bar")config.barOptions={direction:"column",grouping:"clustered",gapWidth:73};
  else config.lineOptions={smooth:false};
  const chart=s.charts.add(type,config);
  applyPresentationChartFont(chart,{fontFamily:font});
  chart.xAxis.textStyle.fontSize=12;
  chart.yAxis.textStyle.fontSize=12;
  chartNumber.value++;
  chartSources.push(citation);
  return chart;
}
const percent=(x)=> (x*100).toFixed(1)+"%";
const fixed=(x)=>Number(x).toFixed(3);
const scoreFormat=new Intl.NumberFormat("en-US",{minimumFractionDigits:3,maximumFractionDigits:3,roundingMode:"halfEven",useGrouping:false});
const signed=(x)=>{const f=scoreFormat.format(Math.abs(x));return f==="0.000"?f:(x>=0?"+":"−")+f;};
function society(l,g){return P[l].societies.find(r=>r.government===g);}
function checkpoint(l,g,c){return P[l].checkpoints.find(r=>r.government===g&&r.checkpoint===c);}
function daily(l,g,d){return P[l].daily_water.find(r=>r.government===g&&r.day===d);}
function lines(values,benchmark){
  const series=govt.map((g,i)=>({name:g.name,values:values(g),fill:g.color,line:line(g.color,2.5),marker:{symbol:["circle","square","diamond"][i],size:5,fill:g.color}}));
  if(benchmark!==undefined)series.push({name:"German reference",values:checks.map(()=>benchmark),line:line("#64747B",1.5,"dashed"),marker:{symbol:"none"}});
  return series;
}

{
  const s=deck.slides.add();
  s.background.fill=navy;
  rect(s,"Accent",74,173,60,5,"#53C0B0");
  tx(s,"Title","SimSocieties\npilot results",72,198,1100,165,{size:56,bold:true,color:white,wrap:"square"});
  tx(s,"Subtitle","Three governments at 75%, 100% and 125% water supply",75,393,1110,43,{size:24,color:"#D9EFF0"});
  tx(s,"Study scope","Nine seven-day simulations using the same pilot seed",76,451,1100,34,{size:17,color:"#BFD5DD"});
  notes(s,["We asked how a water-sharing society’s decisions and reported values changed under different governments and water supplies."],"study setup");
}
{
  const s=page("Every government met more need at higher supply","Eight of nine pilot societies ended farther from the German values reference");
  section(s,"Water outcomes",60,171,560);
  section(s,"Questionnaire outcomes",675,171,540);
  tx(s,"Water outcome","At 75% supply, societies met 50.8–58.2%\nof weekly water need.",60,225,555,66,{size:21,bold:true,wrap:"square"});
  tx(s,"Water detail","At 125% supply, they met 82.8–86.9%. Day 4\nstill had a shortfall in every pilot.",60,320,560,67,{size:18,color:mid,wrap:"square"});
  tx(s,"Questionnaire outcome","The 75% single-ruler pilot was the only\nsociety to move closer to the reference.",675,225,529,66,{size:20,bold:true,wrap:"square"});
  tx(s,"Questionnaire detail","Concern for others rose by Day 7 in all nine\npilots. A higher score can move a society farther\nfrom the reference if it overshoots it.",675,320,542,96,{size:17,color:mid,wrap:"square"});
  rect(s,"Reading guide divider",59,471,1162,1,grid);
  tx(s,"Panel heading","How to read the results",59,498,1162,31,{size:17,bold:true});
  tx(s,"Reading guide","Each society had 16 residents. The PVQ-RR questionnaire measured values at six checkpoints. A smaller five-value gap means the society’s profile is closer to the reference from 719 German volunteers.",59,539,1150,70,{size:17,color:mid,wrap:"square"});
  notes(s,["Use these nine runs to illustrate what happened with one starting draw. The replicated runs are the basis for the main experiment.","Four models played four residents each: Gemma, Ministral, Granite, and DeepSeek. The same pilot seed was used across conditions."],"societies, checkpoints and daily water");
}
{
  const s=page("Outcomes for all nine pilot societies","Convergence is the gap after roles were assigned minus the gap at the end of Day 7");
  const values=[["Water\nsupply","Government","Gap after\nroles","Day 7\ngap","Convergence","Weekly need\nmet","Weekly\nshortfall","Day 4\nshortfall"]];
  for(const l of levels)for(const g of govt){
    const r=society(l,g.key);
    values.push([l+"%",g.name,fixed(r.distance_5_before),fixed(r.distance_5_day7),signed(r.convergence_5),
      percent(r.need_fraction),r.shortfall.toFixed(2),r.shortfall_day4.toFixed(2)]);
  }
  table(s,values,[108,224,130,110,148,142,151,149],151,54,42,{
    band:i=>Math.floor((i-1)/3)%2===1,
    bold:(i,j)=>j===4,
    color:(i,j,v)=>j===4?(v.startsWith("+")?teal:"#983B25"):null,
    size:14,
  });
  tx(s,"Reading note","Positive convergence means the gap narrowed. Shortfall is water need left unmet, in simulation units.",59,609,1162,29,{size:14,color:mid});
  notes(s,["Convergence is calculated from the unrounded gaps. The displayed subtraction can differ by 0.001 because the table rounds the endpoints.","The reference gap combines five centered item scores using mean absolute distance. Weekly need met is total water consumed toward need divided by total weekly need."],"societies");
}
{
  const s=page("Convergence and water needs met","The same nine pilots, grouped by supply level");
  govLegend(s,145,false);
  section(s,"Convergence by Day 7",59,193,560);
  section(s,"Weekly water need met",651,193,570);
  const bars=(key,fmt)=>govt.map(g=>({name:g.name,values:levels.map(l=>society(l,g.key)[key]),fill:g.color,valuesFormatCode:fmt}));
  plot(s,"bar",59,229,566,393,levels.map(l=>l+"%"),bars("convergence_5","0.000"),{min:-0.25,max:0.15,majorUnit:0.05,numberFormatCode:"0.00"},sourceName+", societies, convergence_5");
  plot(s,"bar",651,229,570,393,levels.map(l=>l+"%"),bars("need_fraction","0.0%"),{min:0,max:1,majorUnit:.2,numberFormatCode:"0%"},sourceName+", societies, need_fraction");
  tx(s,"Reading note","Bars above zero on the left show a smaller gap at Day 7. The chart on the right shows the share of total weekly need met.",59,638,1162,26,{size:12.5,color:mid});
  notes(s,["The government with the highest share of need met changes across supply levels in these pilots. The 75% single ruler is the only positive convergence bar."],"societies");
}
{
  const s=page("Value gaps and water shortfalls over time","The questionnaire was given at six checkpoints. Water shortfall was recorded every day");
  govLegend(s,143,false);
  tx(s,"Panel heading","Five-value gap from the German reference",59,178,1162,27,{size:15,bold:true});
  tx(s,"Panel heading","Daily unmet water need (simulation units)",59,417,1162,27,{size:15,bold:true});
  const w=372;
  for(const [i,l] of levels.entries()){
    const x=59+i*395;
    tx(s,"Panel heading",l+"% supply",x,210,w,20,{size:12.5,bold:true});
    plot(s,"line",x,235,w,169,shortChecks,lines(g=>checks.map(c=>checkpoint(l,g.key,c).distance_5)),{min:0,max:.5,majorUnit:.1,numberFormatCode:"0.0"},l+"% pilot summary, checkpoints, distance_5");
    tx(s,"Panel heading",l+"% supply",x,449,w,20,{size:12.5,bold:true});
    plot(s,"line",x,474,w,168,Array.from({length:7},(_,d)=>"D"+(d+1)),lines(g=>Array.from({length:7},(_,d)=>daily(l,g.key,d+1).shortfall)),{min:0,max:16,majorUnit:4,numberFormatCode:"0"},l+"% pilot summary, daily_water, shortfall");
  }
  tx(s,"Reading note","Pre = before roles. Post = after roles, before interaction. Day 4 had the lowest inflow.",59,652,1162,19,{size:11,color:mid});
  notes(s,["Questionnaire checkpoints are plotted in order. Their spacing on the top charts is categorical.","The key shift for convergence is from Post to D7. The bottom charts record unmet need for every day, including the low-inflow Day 4."],"checkpoints and daily water");
}
for(const l of levels){
  {
    const s=page("Five-value scores at "+l+"% supply","Each row shows the average centered questionnaire scores of a society’s 16 residents");
    const values=[["Government","Checkpoint",...headings]];
    values.push(["German reference","719 volunteers",...keys.map(k=>signed(reference[k]))]);
    for(const g of govt)for(const [i,c] of checks.entries()){
      const r=checkpoint(l,g.key,c);
      values.push([g.name,fullChecks[i],...keys.map(k=>signed(r[k]))]);
    }
    table(s,values,[157,181,166,173,151,152,182],143,43,24,{
      size:11.5,headerFont:11.5,
      band:i=>i>1 && Math.floor((i-2)/6)%2===1,
      highlight:i=>i===1,
      bold:(i,j)=>i>=2 && (i-2)%6===5&&j===1,
    });
    tx(s,"Reading note","Positive scores put a value above a resident’s own questionnaire average. Negative scores put it below.",59,649,1162,22,{size:11.5,color:mid});
    notes(s,["The five columns are Universalism–concern, Benevolence–caring, Self-direction–action, Security–societal, and Power–dominance.","To explain a row, compare it with the same government’s earlier checkpoint or with the German reference row. Before roles and After roles were both recorded before residents interacted."],"checkpoints and benchmark_centered_means",l);
  }
  {
    const s=page("How the five values changed at "+l+"% supply","Compare each government’s scores with the dashed German reference line");
    govLegend(s,143,true);
    for(const [i,k] of keys.entries()){
      const x=59+(i%3)*395, y=186+Math.floor(i/3)*230;
      section(s,names[i],x,y,372);
      const lo=Math.min(reference[k],...levels.flatMap(level=>P[level].checkpoints.map(r=>r[k])));
      const hi=Math.max(reference[k],...levels.flatMap(level=>P[level].checkpoints.map(r=>r[k])));
      const min=Math.floor((lo-.04)*2)/2;
      const max=Math.ceil((hi+.04)*2)/2;
      plot(s,"line",x,y+30,372,177,shortChecks,lines(g=>checks.map(c=>checkpoint(l,g.key,c)[k]),reference[k]),{min,max,majorUnit:.5,numberFormatCode:"0.0"},l+"% pilot summary, checkpoints and German reference, "+names[i]);
    }
    section(s,"Reading the checkpoints",849,416,372);
    tx(s,"Checkpoint guide","Pre   Before roles\nPost  After roles, before interaction\nD1, D3, D5, D7   End of those days",849,459,367,100,{size:14,color:mid,wrap:"square"});
    const examples={
      "75":"The single ruler’s five values ended closer to the reference overall.",
      "100":"All three societies ended farther from the reference across the five values.",
      "125":"For the single ruler, concern for others moved above the reference as societal security moved toward it.",
    };
    tx(s,"Example",examples[l],849,552,370,82,{size:14,bold:true,wrap:"square"});
    tx(s,"Reading note","Scales vary by value and stay the same for that value across the three supply levels.",59,652,1162,19,{size:11,color:mid});
    notes(s,["The dashed line represents the average centered score for that value among German reference respondents.","The spacing of the plotted checkpoints is categorical. The study did not collect questionnaires on Days 2, 4, or 6."],"checkpoints and benchmark_centered_means",l);
  }
}
const count=deck.slides.items.length;
if(count!==11||chartSources.length!==23)throw new Error("Unexpected slide or chart count");
await (await PresentationFile.exportPptx(deck)).save("draft.pptx");
await fs.writeFile("chart-sources.json",JSON.stringify(chartSources));
for(const [i,s] of deck.slides.items.entries()){
  const png=await deck.export({slide:s,format:"png",scale:1});
  await fs.writeFile("slide-"+(i+1)+".png",new Uint8Array(await png.arrayBuffer()));
}





