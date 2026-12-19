"""Run with python -m genomics from the project root."""
import argparse
import csv
import json
import os
from pathlib import Path

from .carriers import compare
from .markers import audit, manifest, require

ROOT = Path(__file__).resolve().parents[1]


def private_path(path):
    resolved = Path(path).expanduser().resolve()
    require(resolved != ROOT and ROOT not in resolved.parents, "Choose a location outside the repo")
    return resolved


def read_report(path):
    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "Duplicate JSON key")
        return result
    with private_path(path).open(encoding="utf-8-sig") as stream:
        return json.load(stream, object_pairs_hook=unique)


def save(path, result):
    target = private_path(path)
    require(target.suffix.lower() == ".json" and target.parent.is_dir(), "Expected JSON output")
    data = json.dumps(result, indent=2, allow_nan=False) + "\n"
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(data)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline research and clinical report review")
    actions = parser.add_subparsers(dest="action", required=True)
    markers = actions.add_parser("audit", help="Check a forward GRCh37 MyHeritage CSV")
    markers.add_argument("--export", required=True)
    markers.add_argument("--manifest", required=True)
    markers.add_argument("--expected-time", required=True)
    carriers = actions.add_parser("compare", help="Review two clinical carrier summaries")
    carriers.add_argument("--first", required=True)
    carriers.add_argument("--second", required=True)
    for action in (markers, carriers):
        action.add_argument("--out", required=True)
        action.add_argument("--confirmed-identity", action="store_true", required=True,
                            help="I checked the source and owner of each input")
    args = parser.parse_args(argv)
    try:
        if args.action == "audit":
            with open(args.manifest, newline="", encoding="utf-8-sig") as stream:
                selected = manifest(stream)
            with private_path(args.export).open(newline="", encoding="utf-8-sig") as stream:
                result = audit(stream, selected, args.expected_time)
        else:
            result = compare(read_report(args.first), read_report(args.second))
        save(args.out, result)
    except FileExistsError:
        parser.error("Output exists. Select a new filename.")
    except (OSError, TypeError, ValueError, csv.Error):
        parser.error("Check file access, private paths and input formats against the guide. "
                     "Details withheld to keep personal records out of logs.")
    print("Saved a local review. Verify limitations and source records before interpretation.")


if __name__ == "__main__":
    main()
