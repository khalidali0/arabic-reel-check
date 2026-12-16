# Arabic Reel Check

**Production QA for Arabic vertical videos** — catch the mistakes that force a
re-export *before* you publish to TikTok or Reels.

Arabic short-form creators keep hitting the same silent failures: a landscape
export, mono audio, a voiceover too quiet to hear on a phone, or subtitles
that break right-to-left rendering. `arabic-reel-check` turns those production
rules into one command.

## بالعربي — ابدأ من هنا

أداة مجانية تفحص فيديوك العمودي قبل نشره على TikTok أو Reels: الأبعاد
1080×1920، الصوت ستيريو وعالٍ بما يكفي، مناطق أمان واجهة التطبيق،
وسلامة الترجمات العربية RTL. تحتاج Python 3.10+ و`ffmpeg`.

```bash
pipx install git+https://github.com/khalidali0/arabic-reel-check
arabic-reel-check check my-video.mp4
```

بدون pipx: `pip install git+https://github.com/khalidali0/arabic-reel-check`

## Checks

- Vertical resolution is exactly **1080×1920**
- Audio is **stereo** (2+ channels)
- Mean loudness is clearly audible (≥ −18 dB by default)
- Peak level does not clip (≤ −0.3 dB)
- Loudness normalization to a target LUFS with true-peak limiting and a
  stereo guarantee (video stream copied untouched)
- Arabic ASS/SRT subtitles: no overlaps, invalid timing, empty cues,
  flashes under 0.8s, lines over 42 chars, or reading speed over 20 chars/sec
- Safe-zone overlay PNG marking TikTok/Reels UI danger areas (top bar,
  right action rail, bottom caption zone) on a 1080×1920 canvas
- `doctor` command verifying Python/ffmpeg/ffprobe before first use
- Batch mode: check every video in a folder with a pass/fail summary and an
  optional JSON report for CI or publishing checklists

## Install

Requires Python 3.10+ and `ffmpeg`/`ffprobe` on your PATH.

```bash
pipx install git+https://github.com/khalidali0/arabic-reel-check
# or: pip install git+https://github.com/khalidali0/arabic-reel-check
# from a clone: pip install -e .
```

## Usage

```bash
arabic-reel-check check my-video.mp4
# PASS  vertical_resolution: 1080x1920 (target 1080x1920)
# PASS  stereo_audio: 2 audio channel(s)
# PASS  has_duration: 84.00s
# PASS  audible_loudness: mean -14.8 dB (minimum -18.0 dB)
# PASS  no_clipping: max -0.8 dB

arabic-reel-check doctor
# PASS  python: Python 3.12.x (need 3.10+)
# PASS  ffmpeg: ffmpeg version ...
# PASS  ffprobe: ffprobe version ...

arabic-reel-check check my-video.mp4 --json
arabic-reel-check template --title "الذرة السلمية" > subs.ass
arabic-reel-check lint-subs subs.ass
# PASS  2 cue(s): no timing or readability issues

arabic-reel-check normalize quiet-mono.mp4 loud-stereo.mp4
# PASS  normalized quiet-mono.mp4 -> loud-stereo.mp4 (-14 LUFS, true peak -1 dBTP, stereo 48 kHz)

arabic-reel-check safe-zone overlay.png --platform tiktok
# PASS  wrote overlay.png (tiktok); safe area x 60-900, y 240-1440 of 1080x1920

arabic-reel-check batch ./exports --json report.json
# PASS  exports/reel-01.mp4
# FAIL  exports/reel-02.mp4  (stereo_audio, audible_loudness)
# 1/2 video(s) passed
```

The `template` command prints a ready-to-edit ASS subtitle file sized for
1080×1920 with an Arabic font stack and safe bottom margins for platform UI.

The `safe-zone` command writes a transparent 1080×1920 PNG: translucent red
where platform UI covers the video, a green border around the area guaranteed
clear. Drop it over your edit to place Arabic titles and subtitles where
viewers actually see them. `--platform reels` uses Instagram's areas.

`check --json` prints a structured report (`file`, `passed`, `checks`) — see
[examples/sample-report.json](examples/sample-report.json). A sample subtitle
file lives at [examples/sample.srt](examples/sample.srt).

## Changelog

- **v0.5.0** — `doctor` environment check (Python, ffmpeg, ffprobe) and
  `--version`; Arabic quick-start with one-line pipx install in README.

- **v0.4.0** — `safe-zone` overlay PNG (TikTok/Reels), `batch` folder checks
  with JSON report, structured `check --json` report, examples folder.
- **v0.3.0** — `normalize`: loudness to −14 LUFS, true-peak limited, stereo
  48 kHz guaranteed, video stream copied untouched.
- **v0.2.0** — `lint-subs`: Arabic ASS/SRT timing and readability linting.
- **v0.1.0** — `check` (1080×1920, stereo, loudness, clipping) and RTL ASS
  subtitle `template`.

## Roadmap

- Material/colour continuity notes for product-making videos

## Contributing

Issues and pull requests are welcome — especially from Arabic creators with
real export failures to encode as checks.

## License

MIT — see [LICENSE](LICENSE).
