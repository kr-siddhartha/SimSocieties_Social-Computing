"""Import the published English PVQ-RR without bundling its item text."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

BASE = Path(__file__).resolve().parent
SOURCE = "https://kwansei.repo.nii.ac.jp/record/27443/files/6.pdf"
REPOSITORY = "https://scholarworks.gvsu.edu/orpc/vol2/iss2/9/"
FORM = "English male, October 2013, Manabe and Hommerich Appendix 1"
DOCX_FORM = "English male, Schwartz repository PVQ-RR Eng M&F"
WORD_NAMESPACE = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
WORD = "{" + WORD_NAMESPACE["w"] + "}"
ANCHORS = ["Not like me at all", "Not like me", "A little like me",
           "Moderately like me", "Like me", "Very much like me"]
ITEM_IDS = list(range(1, 58))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract_items(text):
    # The published form numbers all portraits in sequence. The next appendix
    # lists them by construct and is excluded from the import.
    start = re.search(r"PVQ.RR\s+Male\s*\(10/2013\)", text, re.IGNORECASE)
    if start is None:
        raise ValueError("The source must be the PDF linked in START_HERE.md (Appendix 1, English male form).")
    body = re.split(r"Annotated list of 57 PVQ.RR items", text[start.end():], maxsplit=1, flags=re.I)[0]
    rows = re.findall(r"(?m)^\s*(\d{1,2})\.\s+([A-Z][^.!?]+[.!?])", body)
    if [int(number) for number, _ in rows] != ITEM_IDS:
        raise ValueError("PDF text extraction did not yield 57 sequential portraits. See the text-file fallback.")
    return {str(number): " ".join(portrait.split()) for number, portrait in rows}


def extract_word_items(source):
    """Read the numbered male portraits from the English M&F Word form."""
    try:
        with ZipFile(source) as archive:
            document = ET.fromstring(archive.read("word/document.xml"))
            numbers = ET.fromstring(archive.read("word/numbering.xml"))
    except (BadZipFile, ET.ParseError, KeyError) as exc:
        raise ValueError("Cannot read the document and numbering in the Word questionnaire.") from exc

    ns = WORD_NAMESPACE
    male_section = False
    table = None
    for element in document.findall("./w:body/*", ns):
        if element.tag == WORD + "p":
            heading = "".join(node.text or "" for node in element.findall("w:r/w:t", ns)).strip()
            if heading in ("PVQ-RR Male", "PVQ-RR Female"):
                male_section = heading == "PVQ-RR Male"
        if male_section and element.tag == WORD + "tbl":
            table = element
            break

    rows = table.findall("w:tr", ns) if table is not None else []
    if len(rows) != len(ITEM_IDS) + 1:
        raise ValueError("The male PVQ-RR table must have a response scale and 57 portraits.")
    scale = []
    for cell in rows[0].findall("w:tc", ns):
        value = " ".join("".join(node.text or "" for node in cell.findall("w:p/w:r/w:t", ns)).split())
        if value:
            scale.append(value.replace("Moder-ately", "Moderately"))
    if scale != ANCHORS:
        raise ValueError("The Word form does not have the expected six response labels in order.")

    paragraphs = []
    list_ids = set()
    for row in rows[1:]:
        paragraph = row.find("w:tc/w:p", ns)
        if paragraph is None:
            raise ValueError("A Word portrait row is missing its numbered text.")
        list_number = paragraph.find("w:pPr/w:numPr/w:numId", ns)
        level = paragraph.find("w:pPr/w:numPr/w:ilvl", ns)
        if list_number is None or level is None or level.get(WORD + "val") != "0":
            raise ValueError("A Word portrait is missing its required sequential numbering.")
        list_ids.add(list_number.get(WORD + "val"))
        # Only the portrait runs belong in the question. Item 28 contains a floating
        # repeated table heading nested deeper in the Word document.
        portrait = "".join(node.text or "" for node in paragraph.findall("w:r/w:t", ns))
        paragraphs.append(" ".join(portrait.split()))

    instance = next((node for node in numbers.findall("w:num", ns)
                     if node.get(WORD + "numId") in list_ids), None)
    abstract = instance.find("w:abstractNumId", ns) if instance is not None else None
    if (len(list_ids) != 1 or abstract is None
            or instance.find("w:lvlOverride", ns) is not None):
        raise ValueError("The Word portraits must share a single uninterrupted numbered list.")
    definition = next((node for node in numbers.findall("w:abstractNum", ns)
                       if node.get(WORD + "abstractNumId") == abstract.get(WORD + "val")), None)
    level = definition.find("w:lvl", ns) if definition is not None else None
    if level is None or any(
        level.find(tag, ns) is None or level.find(tag, ns).get(WORD + "val") != expected
        for tag, expected in (("w:start", "1"), ("w:numFmt", "decimal"), ("w:lvlText", "%1."))
    ):
        raise ValueError("The Word portraits must use standard numbering from item 1.")
    return {str(number): portrait for number, portrait in zip(ITEM_IDS, paragraphs)}


def import_source(source):
    if source.suffix.lower() == ".docx":
        return extract_word_items(source)
    if source.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError("Install pypdf with python -m pip install -r requirements.txt.") from exc
        reader = PdfReader(source)
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        try:
            return extract_items(text)
        except ValueError:
            text = "\n".join(page.extract_text(extraction_mode="layout") or "" for page in reader.pages)
            return extract_items(text)
    rows = []
    for line in source.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"\s*(\d{1,2})\.\s+(.+?[.!?])\s*", line)
        if match is None:
            raise ValueError("Text fallback requires one line per portrait, starting with its number and a period.")
        rows.append((int(match[1]), match[2]))
    if [number for number, _ in rows] != ITEM_IDS:
        raise ValueError("Text fallback must contain portrait numbers 1 through 57 in order.")
    return {str(number): portrait for number, portrait in rows}


def validate_instrument(instrument):
    items = instrument["items"]
    if set(items) != set(map(str, ITEM_IDS)):
        raise ValueError("Expected exactly the 57 numbered portraits.")
    form = instrument["form"]
    if any(
        not isinstance(value, str) or len(value) < 20
        or (not value.endswith((".", "!", "?")) and (form, number) != (DOCX_FORM, "44"))
        for number, value in items.items()
    ):
        raise ValueError("A portrait appears empty or truncated. Compare it to the source.")
    if len(set(items.values())) != 57:
        raise ValueError("Duplicate portrait text detected.")
    if instrument["anchors"] != ANCHORS or form not in (FORM, DOCX_FORM):
        raise ValueError("Questionnaire form or response coding is inconsistent with this kit.")
    return instrument


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        items = import_source(args.source)
        word_form = args.source.suffix.lower() == ".docx"
        value = {
            "form": DOCX_FORM if word_form else FORM,
            "source": REPOSITORY if word_form else SOURCE,
            "repository": REPOSITORY,
            "input_sha256": sha256(args.source),
            "items": items,
            "anchors": ANCHORS,
        }
        if word_form:
            value["input_filename"] = args.source.name
        validate_instrument(value)
        target = BASE / "instrument" / "pvq_rr.json"
        content = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
        if target.exists() and target.read_text(encoding="utf-8") != content:
            raise ValueError("A different instrument is already prepared. Keep it with its existing results and use a fresh kit folder.")
        target.write_text(content, encoding="utf-8")
        print(f"Prepared 57 portraits in {target}")
        print("Open the prepared JSON to review the numbered portraits against the selected source.")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Instrument preparation stopped: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
