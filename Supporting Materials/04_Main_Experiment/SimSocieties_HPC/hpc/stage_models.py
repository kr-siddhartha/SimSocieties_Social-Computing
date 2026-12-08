"""Verify the frozen model manifests and their content-addressed Ollama files."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

HERE = Path(__file__).resolve().parent
SHA256 = re.compile(r"sha256:[a-f0-9]{64}")


def models():
    return dict(line.split("\t") for line in (HERE / "models.tsv").read_text(encoding="utf-8").splitlines())


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def model_artifacts(root):
    for model, expected in models().items():
        name, tag = model.split(":")
        manifest = Path("manifests-v2/ollama.com/library") / name / tag
        source = root / manifest
        if not source.is_file() or file_hash(source) != expected:
            raise ValueError(f"Missing or different build for {model}: {source}")
        yield manifest, expected
        yield Path("blobs") / f"sha256-{expected}", expected
        data = json.loads(source.read_bytes())
        for entry in (data["config"], *data["layers"]):
            digest = entry["digest"]
            if not SHA256.fullmatch(digest):
                raise ValueError(f"Invalid blob digest for {model}: {digest}")
            yield Path("blobs") / digest.replace(":", "-", 1), digest.split(":")[1]


def verify(root):
    artifacts = dict(model_artifacts(root))
    for relative, expected in artifacts.items():
        path = root / relative
        if not path.is_file() or file_hash(path) != expected:
            raise ValueError(f"Model file missing or corrupt: {path}")
    print(f"Verified {len(models())} model manifests and {len(artifacts) - len(models())} blobs.", flush=True)


def copy_verified(source, destination):
    verify(source)
    for relative, expected in dict(model_artifacts(source)).items():
        target = destination / relative
        if target.is_file() and file_hash(target) == expected:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(target.name + ".part")
        shutil.copyfile(source / relative, partial)
        if file_hash(partial) != expected:
            raise ValueError(f"Copy checksum mismatch: {relative}")
        partial.replace(target)
    print(f"Exact pinned model cache staged at {destination}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--copy-to", type=Path)
    args = parser.parse_args()
    try:
        if args.copy_to:
            copy_verified(args.source, args.copy_to)
        else:
            verify(args.source)
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
