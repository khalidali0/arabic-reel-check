from arabic_reel_check.core import Probe, ass_template, evaluate

def test_good_reel_passes():
    checks = evaluate(Probe(1080, 1920, 84.0, 2, -14.8, -0.8))
    assert all(c.passed for c in checks)

def test_mono_quiet_landscape_fails():
    checks = {c.name: c.passed for c in evaluate(Probe(1920, 1080, 30.0, 1, -30.0, -12.0))}
    assert checks["vertical_resolution"] is False
    assert checks["stereo_audio"] is False
    assert checks["audible_loudness"] is False

def test_template_is_vertical_rtl_ready():
    text = ass_template("الذرة السلمية")
    assert "PlayResX: 1080" in text and "PlayResY: 1920" in text
    assert "Noto Sans Arabic" in text and "الذرة السلمية" in text
