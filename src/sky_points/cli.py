from __future__ import annotations
import argparse, json
from pathlib import Path
from .csv_normalizer import normalize_csv
from .hd_parser import parse_hd_lines
from .json_redemptions import flatten_redemptions

def main():
    parser = argparse.ArgumentParser(description="SkyPoints local source validation utilities")
    sub = parser.add_subparsers(dest="command", required=True)

    csv_cmd = sub.add_parser("normalize-csv")
    csv_cmd.add_argument("--file", required=True)
    csv_cmd.add_argument("--country", required=True, choices=["IND", "USA", "AUS"])

    hd_cmd = sub.add_parser("parse-hd")
    hd_cmd.add_argument("--file", required=True)

    hd_jsonl_cmd = sub.add_parser("hd-to-jsonl")
    hd_jsonl_cmd.add_argument("--file", required=True)
    hd_jsonl_cmd.add_argument("--output", required=True)

    json_cmd = sub.add_parser("flatten-json")
    json_cmd.add_argument("--file", required=True)

    args = parser.parse_args()
    if args.command == "normalize-csv":
        rows = normalize_csv(args.file, args.country)
        print(json.dumps(rows, default=str, indent=2))
        print(f"\nrecords={len(rows)}")
    elif args.command in ("parse-hd", "hd-to-jsonl"):
        rows = parse_hd_lines(Path(args.file).read_text(encoding="utf-8").splitlines())
        if args.command == "hd-to-jsonl":
            out = Path(args.output)
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open("w", encoding="utf-8") as handle:
                for row in rows:
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"Wrote {len(rows)} parsed H/D records to {out}")
        else:
            print(json.dumps(rows, indent=2))
            print(f"\nrecords={len(rows)}")
    else:
        rows = flatten_redemptions(json.loads(Path(args.file).read_text(encoding="utf-8")))
        print(json.dumps(rows, indent=2))
        print(f"\nrecords={len(rows)}")

if __name__ == "__main__":
    main()
