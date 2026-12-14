from arabic_reel_check.normalize import build_command, loudnorm_filter


def _raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def test_default_filter_targets_reels_level():
    assert loudnorm_filter() == "loudnorm=I=-14:TP=-1:LRA=11"


def test_command_guarantees_stereo_and_copies_video():
    cmd = build_command("in.mp4", "out.mp4")
    assert cmd[cmd.index("-ac") + 1] == "2"
    assert cmd[cmd.index("-ar") + 1] == "48000"
    assert cmd[cmd.index("-c:v") + 1] == "copy"
    assert cmd[-1] == "out.mp4"


def test_refuses_to_overwrite_source():
    assert _raises(lambda: build_command("same.mp4", "same.mp4"))


def test_rejects_out_of_range_targets():
    assert _raises(lambda: loudnorm_filter(target_lufs=-30))
    assert _raises(lambda: loudnorm_filter(true_peak=1))
