from __future__ import annotations
import argparse, json, sys
from .core import ass_template, evaluate
from .probe import probe_video
from .subtitles import lint_cues, parse_subtitles

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="arabic-reel-check",
        description="Check Arabic vertical videos before publishing.")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check resolution, stereo audio and loudness")
    c.add_argument("video"); c.add_argument("--json", action="store_true")
    t = sub.add_parser("template", help="print an RTL ASS subtitle template")
    t.add_argument("--title", default="عنوان الفيديو")
    l = sub.add_parser("lint-subs", help="lint ASS/SRT subtitle timing and readability")
    l.add_argument("subtitles"); l.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    if args.cmd == "template":
        print(ass_template(args.title)); return 0
    if args.cmd == "lint-subs":
        from pathlib import Path
        path = Path(args.subtitles)
        cues = parse_subtitles(path.read_text(encoding="utf-8-sig"), path.name)
        issues = lint_cues(cues)
        if args.json:
            print(json.dumps([i.__dict__ for i in issues], ensure_ascii=False, indent=2))
        elif issues:
            for i in issues:
                print(f"FAIL  cue {i.cue} {i.kind}: {i.detail}")
        else:
            print(f"PASS  {len(cues)} cue(s): no timing or readability issues")
        return 0 if not issues else 1
    checks = evaluate(probe_video(args.video))
    if args.json:
        print(json.dumps([c.__dict__ for c in checks], ensure_ascii=False, indent=2))
    else:
        for c in checks:
            print(f"{'PASS' if c.passed else 'FAIL'}  {c.name}: {c.detail}")
    return 0 if all(c.passed for c in checks) else 1

if __name__ == "__main__":
    sys.exit(main())
