from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile
from xml.etree import ElementTree as ET

pptx = Path(sys.argv[1])
temp = pptx.with_suffix(".fontfix")
with ZipFile(pptx) as original, ZipFile(temp, "w") as result:
    for item in original.infolist():
        bytes_ = original.read(item)
        if item.filename.endswith(".xlsx"):
            buf = BytesIO()
            with ZipFile(BytesIO(bytes_)) as sheet, ZipFile(buf, "w") as new_sheet:
                for part in sheet.infolist():
                    data = sheet.read(part)
                    if part.filename == "xl/styles.xml":
                        assert data.count(b"<x:font />") == 1
                        data = data.replace(b"<x:font />", b'<x:font><x:sz val="11"/><x:name val="Arial"/></x:font>')
                        ET.fromstring(data)
                    new_sheet.writestr(part, data)
            bytes_ = buf.getvalue()
        result.writestr(item, bytes_)
temp.replace(pptx)