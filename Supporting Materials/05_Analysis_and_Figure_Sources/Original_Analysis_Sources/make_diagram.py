
from pathlib import Path
import xml.etree.ElementTree as E
wrap=E.Element("mxfile",{"host":"app.diagrams.net","type":"device"})
d=E.SubElement(wrap,"diagram",{"id":"flow","name":"Study design"})
m=E.SubElement(d,"mxGraphModel",{"dx":"870","dy":"238","grid":"0","guides":"1","tooltips":"1",
                                "connect":"1","arrows":"1","fold":"1","page":"0","pageScale":"1",
                                "pageWidth":"880","pageHeight":"235","math":"0","shadow":"0"})
r=E.SubElement(m,"root")
E.SubElement(r,"mxCell",{"id":"0"})
E.SubElement(r,"mxCell",{"id":"1","parent":"0"})
def box(i,value,x,y,w,h, fill, stroke, size=15, extra=""):
    style=f"rounded=1;arcSize=10;whiteSpace=wrap;html=0;fontFamily=Arial;fontSize={size};fontStyle=1;fontColor=#183044;fillColor={fill};strokeColor={stroke};strokeWidth=1.4;spacing=3;{extra}"
    a=E.SubElement(r,"mxCell",{"id":i,"value":value,"style":style,"vertex":"1","parent":"1"})
    E.SubElement(a,"mxGeometry",{"x":str(x),"y":str(y),"width":str(w),"height":str(h),"as":"geometry"})
def connect(i,a,b):
    s="endArrow=block;endFill=1;html=0;strokeColor=#537082;strokeWidth=1.5;rounded=0;"
    t=E.SubElement(r,"mxCell",{"id":i,"edge":"1","parent":"1","source":a,"target":b,"style":s})
    E.SubElement(t,"mxGeometry",{"relative":"1","as":"geometry"})
box("top","Study workflow",10,5,850,21,"none","none",16,"align=left;")
box("models","Four models\nfour profiles each",10,34,148,59,"#EDF4F8","#A6B9C7")
box("soc","Seven-day\nwater society",183,34,148,59,"#E4F1EE","#8EB8AF")
box("states","Six saved\nresident checkpoints",356,34,148,59,"#EDF4F8","#A6B9C7")
box("scores","Center and score\n57 questionnaire items",529,34,148,59,"#EDF4F8","#A6B9C7")
box("matched","Compare matched\nseeds and reference",702,34,148,59,"#E4F1EE","#8EB8AF")
for j,(a,b) in enumerate(zip(("models","soc","states","scores"),("soc","states","scores","matched"))):
    connect("topedge"+str(j),a,b)
box("lower","Daily cycle inside each society",10,113,850,22,"none","none",16,"align=left;")
box("inflow","Publish inflow\nand reserve",10,144,185,55,"#F3F6F8","#BAC7D0")
box("discuss","Propose, discuss\nand revise",228,144,185,55,"#F3F6F8","#BAC7D0")
box("vote","Select policy by vote\nor ruler's choice",446,144,185,55,"#F3F6F8","#BAC7D0")
box("ledger","Allocate, transfer\nand balance ledger",664,144,186,55,"#F3F6F8","#BAC7D0")
for j,(a,b) in enumerate(zip(("inflow","discuss","vote"),("discuss","vote","ledger"))):
    connect("lowedge"+str(j),a,b)
E.indent(wrap)
E.ElementTree(wrap).write(Path("paper/figures/workflow.drawio"),encoding="utf-8",xml_declaration=True)

