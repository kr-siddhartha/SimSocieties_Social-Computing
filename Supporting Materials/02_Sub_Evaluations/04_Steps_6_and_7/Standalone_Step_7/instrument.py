"""Import the published English PVQ-RR without bundling its item text."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = "https://kwansei.repo.nii.ac.jp/record/27443/files/6.pdf"
REPOSITORY = "https://scholarworks.gvsu.edu/orpc/vol2/iss2/9/"
FORM = "English male, October 2013, Manabe and Hommerich Appendix 1"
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


def import_source(source):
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
    if any(not isinstance(v, str) or not v.endswith((".", "!", "?")) or len(v) < 20 for v in items.values()):
        raise ValueError("A portrait appears empty or truncated. Compare it to the source.")
    if len(set(items.values())) != 57:
        raise ValueError("Duplicate portrait text detected.")
    if instrument["anchors"] != ANCHORS or instrument["form"] != FORM:
        raise ValueError("Questionnaire form or response coding is inconsistent with this kit.")
    return instrument


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        items = import_source(args.source)
        value = validate_instrument({"form": FORM, "source": SOURCE, "repository": REPOSITORY,
                                     "input_sha256": sha256(args.source), "items": items,
                                     "anchors": ANCHORS})
        target = BASE / "instrument" / "pvq_rr.json"
        content = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
        if target.exists() and target.read_text(encoding="utf-8") != content:
            raise ValueError("A different instrument is already prepared. Keep it with its existing results and use a fresh kit folder.")
        target.write_text(content, encoding="utf-8")
        print(f"Prepared 57 portraits in {target}")
        print("Open the prepared JSON and compare the numbered portraits with Appendix 1 before the live pilot.")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Instrument preparation stopped: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
