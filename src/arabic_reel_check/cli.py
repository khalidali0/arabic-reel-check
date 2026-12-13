from __future__ import annotations
import argparse, json, sys
from .core import ass_template, evaluate
from .probe import probe_video

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="arabic-reel-check",
        description="Check Arabic vertical videos before publishing.")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check resolution, stereo audio and loudness")
    c.add_argument("video"); c.add_argument("--json", action="store_true")
    t = sub.add_parser("template", help="print an RTL ASS subtitle template")
    t.add_argument("--title", default="عنوان الفيديو")
    args = p.parse_args(argv)
    if args.cmd == "template":
        print(ass_template(args.title)); return 0
    checks = evaluate(probe_video(args.video))
    if args.json:
        print(json.dumps([c.__dict__ for c in checks], ensure_ascii=False, indent=2))
    else:
        for c in checks:
            print(f"{'PASS' if c.passed else 'FAIL'}  {c.name}: {c.detail}")
    return 0 if all(c.passed for c in checks) else 1

if __name__ == "__main__":
    sys.exit(main())
