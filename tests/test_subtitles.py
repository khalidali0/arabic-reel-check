from arabic_reel_check.core import ass_template
from arabic_reel_check.subtitles import lint_cues, parse_ass, parse_srt


def test_template_cues_lint_clean():
    cues = parse_ass(ass_template("الذرة السلمية"))
    assert len(cues) == 2
    assert lint_cues(cues) == []


def test_ass_overlap_and_fast_cue_are_flagged():
    text = ass_template("عنوان").replace(
        "Dialogue: 0,0:00:03.00,0:00:06.00,Default,,0,0,0,,اكتب الترجمة هنا",
        "Dialogue: 0,0:00:02.50,0:00:03.00,Default,,0,0,0,,هذه ترجمة طويلة جداً تظهر بسرعة كبيرة على الشاشة",
    )
    kinds = {issue.kind for issue in lint_cues(parse_ass(text))}
    assert "overlap" in kinds
    assert "too_short" in kinds
    assert "line_too_long" in kinds


def test_srt_parsing_and_invalid_timing():
    text = """1
00:00:01,000 --> 00:00:03,000
مرحباً بالعالم

2
00:00:04,000 --> 00:00:04,000
"""
    cues = parse_srt(text)
    assert cues[0].text == "مرحباً بالعالم"
    kinds = {issue.kind for issue in lint_cues(cues)}
    assert "invalid_timing" in kinds
    assert "empty_text" in kinds
