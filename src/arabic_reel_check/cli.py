from __future__ import annotations
import argparse, json, sys
from .core import ass_template, evaluate
from .probe import probe_video
from .normalize import DEFAULT_TARGET_LUFS, DEFAULT_TRUE_PEAK, normalize
from .subtitles import lint_cues, parse_subtitles
from .batch import batch_check, check_one
from .safezone import ZONES, safe_rect, write_overlay
from .doctor import doctor
from . import __version__

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="arabic-reel-check",
        description="Check Arabic vertical videos before publishing.")
    p.add_argument("--version", action="version", version=f"arabic-reel-check {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor", help="check Python, ffmpeg and ffprobe are ready")
    c = sub.add_parser("check", help="check resolution, stereo audio and loudness")
    c.add_argument("video"); c.add_argument("--json", action="store_true")
    t = sub.add_parser("template", help="print an RTL ASS subtitle template")
    t.add_argument("--title", default="عنوان الفيديو")
    l = sub.add_parser("lint-subs", help="lint ASS/SRT subtitle timing and readability")
    l.add_argument("subtitles"); l.add_argument("--json", action="store_true")
    n = sub.add_parser("normalize", help="normalize loudness to a target LUFS, always stereo")
    n.add_argument("video"); n.add_argument("output")
    n.add_argument("--target", type=float, default=DEFAULT_TARGET_LUFS,
                   help="integrated loudness target in LUFS (default -14)")
    n.add_argument("--true-peak", type=float, default=DEFAULT_TRUE_PEAK,
                   help="true-peak ceiling in dBTP (default -1)")
    z = sub.add_parser("safe-zone", help="write a TikTok/Reels safe-zone overlay PNG (1080x1920)")
    z.add_argument("output", nargs="?", default="safe-zone.png")
    z.add_argument("--platform", choices=sorted(ZONES), default="tiktok")
    b = sub.add_parser("batch", help="check every video in a folder")
    b.add_argument("folder"); b.add_argument("--recursive", action="store_true")
    b.add_argument("--json", metavar="REPORT", help="also write a JSON report to this path")
    args = p.parse_args(argv)
    if args.cmd == "doctor":
        rows = doctor()
        for r in rows:
            print(f"{'PASS' if r.found else 'FAIL'}  {r.name}: {r.detail}")
        return 0 if all(r.found for r in rows) else 1
    if args.cmd == "safe-zone":
        write_overlay(args.output, args.platform)
        r = safe_rect(args.platform)
        print(f"PASS  wrote {args.output} ({args.platform}); safe area "
              f"x {r.x0}-{r.x1}, y {r.y0}-{r.y1} of 1080x1920")
        return 0
    if args.cmd == "batch":
        try:
            report = batch_check(args.folder, args.recursive)
        except ValueError as exc:
            print(f"FAIL  batch: {exc}"); return 1
        for v in report["videos"]:
            if "error" in v:
                print(f"FAIL  {v['file']}: {v['error']}")
            else:
                failed = [c["name"] for c in v["checks"] if not c["passed"]]
                print(f"{'PASS' if v['passed'] else 'FAIL'}  {v['file']}"
                      + (f"  ({', '.join(failed)})" if failed else ""))
        print(f"{report['passed']}/{report['total']} video(s) passed")
        if args.json:
            from pathlib import Path
            Path(args.json).write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"report written to {args.json}")
        return 0 if report["failed"] == 0 and report["total"] > 0 else 1
    if args.cmd == "normalize":
        try:
            normalize(args.video, args.output, args.target, args.true_peak)
        except ValueError as exc:
            print(f"FAIL  normalize: {exc}"); return 1
        print(f"PASS  normalized {args.video} -> {args.output} "
              f"({args.target:g} LUFS, true peak {args.true_peak:g} dBTP, stereo 48 kHz)")
        return 0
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
    if args.json:
        report = check_one(args.video)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["passed"] else 1
    checks = evaluate(probe_video(args.video))
    for c in checks:
        print(f"{'PASS' if c.passed else 'FAIL'}  {c.name}: {c.detail}")
    return 0 if all(c.passed for c in checks) else 1

if __name__ == "__main__":
    sys.exit(main())
