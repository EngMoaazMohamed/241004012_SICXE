"""CLI: python src/main.py <input.asm> [-o output.obj]"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sic_assembler import assemble


def main():
    ap = argparse.ArgumentParser(description="Two-pass SIC assembler")
    ap.add_argument("source", help="assembly source file")
    ap.add_argument("-o", "--output", help="object file (default: source name with .obj)")
    args = ap.parse_args()
    out = args.output or os.path.splitext(args.source)[0] + ".obj"
    try:
        with open(args.source, encoding="utf-8") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: cannot read {args.source}: {e}", file=sys.stderr)
        return 2

    records, diags, warnings = assemble(text)
    for no, msg in warnings:
        print(f"{args.source}:{no}: warning: {msg}")
    if records is None:
        for no, msg in diags:
            print(f"{args.source}:{no}: error: {msg}")
        print(f"Assembly FAILED: {len(diags)} error(s). No object file written.")
        return 1
    with open(out, "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(records) + "\n")
    print("\n".join(records))
    print(f"Assembly OK -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
