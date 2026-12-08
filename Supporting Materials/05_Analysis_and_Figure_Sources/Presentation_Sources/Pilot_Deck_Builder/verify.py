
import json, math, re, sys
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as E
pilot=json.loads(Path("pilot.json").read_text())
govts=("assembly","council","single_ruler")
checks=("pre_role","post_role_pre_interaction","day_1_end","day_3_end","day_5_end","day_7_end")
keys=("universalism_concern","benevolence_caring","self_direction_action","security_societal","power_dominance")
a="{http://schemas.openxmlformats.org/drawingml/2006/main}"
c="{http://schemas.openxmlformats.org/drawingml/2006/chart}"
def chart(z,num):
    root=E.fromstring(z.read(f"ppt/slides/charts/chart{num}.xml"))
    return [[float(v.text) for v in ser.find(c+"val").iter(c+"v")] for ser in root.iter(c+"ser")]
def same(actual,expected):
    assert len(actual)==len(expected)
    for ar, er in zip(actual,expected):
        assert len(ar)==len(er)
        assert all(math.isclose(x,y,abs_tol=5.01e-7,rel_tol=0) for x,y in zip(ar,er)),(ar,er)
def cp(level,g,q,key):
    return next(row[key] for row in pilot[level]["checkpoints"] if row["government"]==g and row["checkpoint"]==q)
def so(level,g):
    return next(row for row in pilot[level]["societies"] if row["government"]==g)
with ZipFile(sys.argv[1]) as z:
    if sys.argv[1]!="draft.pptx":
        assert sum(n.endswith(".xlsx") for n in z.namelist())==23
    assert len([n for n in z.namelist() if re.fullmatch(r"ppt/notesSlides/notesSlide\d+.xml",n)])==11
    for j,k in enumerate(("convergence_5","need_fraction")):
        same(chart(z,j+1),[[so(level,g)[k] for level in pilot] for g in govts])
    for i,level in enumerate(pilot):
        root=E.fromstring(z.read(f"ppt/slides/slide{6+2*i}.xml"))
        trs=list(next(root.iter(a+"tbl")).iter(a+"tr"))
        assert len(trs)==20
        for row, (g,q) in zip(trs[2:],[(g,q) for g in govts for q in checks]):
            got=[el.text.replace(chr(0x2212),"-") for el in row.iter(a+"t")][2:]
            ref=[cp(level,g,q,k) for k in keys]
            expect=[f"{v:+.3f}" if round(v,3) else "0.000" for v in ref]
            assert got==expect,(level,g,q,got,expect)
        same(chart(z,3+i*2),[[cp(level,g,q,"distance_5") for q in checks] for g in govts])
        same(chart(z,4+i*2),[[next(r["shortfall"] for r in pilot[level]["daily_water"] if r["government"]==g and r["day"]==d) for d in range(1,8)] for g in govts])
        for j,k in enumerate(keys):
            same(chart(z,9+i*5+j),[[cp(level,g,q,k) for q in checks] for g in govts]+[[pilot[level]["benchmark_centered_means"][k]]*6])
print("Verified all 54 checkpoint table rows and 23 charts against the saved pilot reports.")

