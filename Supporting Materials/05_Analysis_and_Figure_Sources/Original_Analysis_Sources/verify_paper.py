
import re, unicodedata
from pypdf import PdfReader
from PIL import Image

p=PdfReader("paper/conference_101719.pdf")
texts=[unicodedata.normalize("NFKC",x.extract_text()) for x in p.pages]
for i,text in enumerate(texts,1):
    print(i,len(text),text.splitlines()[0], "||",re.sub(r"\s+"," ",text[-75:]))
body=" ".join(texts[:6])
appendices=" ".join(texts[6:])
for marker in ("INTRODUCTION","RELATED WORK","DATASETS","METHODOLOGY","RESULTS","CONCLUSION AND LIMITATIONS","REFERENCES","Garvit Jain and Siddhartha Kumar"):
    assert marker in body,marker
assert "APPENDIX A" not in body and "APPENDIX A" in texts[6]
assert "APPENDIX C" in appendices
assert all("TABLE "+n in appendices for n in ("III","IV","V","VI","VII","VIII","IX","X","XI","XII","XIII","XIV"))
assert len(p.pages)>=9
assert all(float(x.mediabox.width)==612 and float(x.mediabox.height)==792 for x in p.pages)
assert "[?]" not in body and "??" not in (body+appendices)
from pathlib import Path
tiles=sorted(Path("preview").glob("final-page-*.png"))
assert len(tiles)==len(p.pages)
for b in range(0,len(tiles),3):
    image=Image.new("RGB",(1536,675),"#d7e0e7")
    for j,fp in enumerate(tiles[b:b+3]):
        with Image.open(fp) as im:
            im.thumbnail((506,666))
            image.paste(im,(3+512*j,3))
    image.save(f"preview/final-contact-{b//3}.png")

