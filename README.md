# Arabic Reel Check

**Production QA for Arabic vertical videos** — catch the mistakes that force a
re-export *before* you publish to TikTok or Reels.

Arabic short-form creators keep hitting the same silent failures: a landscape
export, mono audio, a voiceover too quiet to hear on a phone, or subtitles
that break right-to-left rendering. `arabic-reel-check` turns those production
rules into one command.

## Checks

- Vertical resolution is exactly **1080×1920**
- Audio is **stereo** (2+ channels)
- Mean loudness is clearly audible (≥ −18 dB by default)
- Peak level does not clip (≤ −0.3 dB)
- Loudness normalization to a target LUFS with true-peak limiting and a
  stereo guarantee (video stream copied untouched)
- Arabic ASS/SRT subtitles: no overlaps, invalid timing, empty cues,
  flashes under 0.8s, lines over 42 chars, or reading speed over 20 chars/sec

## Install

Requires Python 3.10+ and `ffmpeg`/`ffprobe` on your PATH.

```bash
pip install -e .
```

## Usage

```bash
arabic-reel-check check my-video.mp4
# PASS  vertical_resolution: 1080x1920 (target 1080x1920)
# PASS  stereo_audio: 2 audio channel(s)
# PASS  has_duration: 84.00s
# PASS  audible_loudness: mean -14.8 dB (minimum -18.0 dB)
# PASS  no_clipping: max -0.8 dB

arabic-reel-check check my-video.mp4 --json
arabic-reel-check template --title "الذرة السلمية" > subs.ass
arabic-reel-check lint-subs subs.ass
# PASS  2 cue(s): no timing or readability issues

arabic-reel-check normalize quiet-mono.mp4 loud-stereo.mp4
# PASS  normalized quiet-mono.mp4 -> loud-stereo.mp4 (-14 LUFS, true peak -1 dBTP, stereo 48 kHz)
```

The `template` command prints a ready-to-edit ASS subtitle file sized for
1080×1920 with an Arabic font stack and safe bottom margins for platform UI.

## Roadmap

- Safe-zone overlay preview (TikTok/Reels UI areas)
- Material/colour continuity notes for product-making videos

## Contributing

Issues and pull requests are welcome — especially from Arabic creators with
real export failures to encode as checks.

## License

MIT — see [LICENSE](LICENSE).
