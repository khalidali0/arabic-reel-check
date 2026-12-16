from arabic_reel_check.doctor import doctor

def test_doctor_reports_python_and_ffmpeg_tools():
    rows = {r.name: r for r in doctor()}
    assert rows["python"].found
    assert set(rows) == {"python", "ffmpeg", "ffprobe"}
    assert all(r.detail for r in rows.values())
