from pathlib import Path

from yumail import analyze_file

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def _codes(path):
    return {f.code for f in analyze_file(path).findings}


def test_temiz_dusuk_skor():
    report = analyze_file(SAMPLES / "temiz.eml")
    assert report.score < 15
    assert report.verdict == "Temiz"


def test_kimlik_avi_yuksek_skor():
    report = analyze_file(SAMPLES / "kimlik-avi.eml")
    assert report.score >= 70
    assert report.verdict == "Tehlikeli"


def test_kimlik_avi_izleri():
    codes = _codes(SAMPLES / "kimlik-avi.eml")
    assert "dmarc_fail" in codes
    assert "ip_url" in codes
    assert "anchor_mismatch" in codes
    assert "double_ext" in codes
    assert "replyto_mismatch" in codes


def test_lookalike_marka():
    assert "lookalike" in _codes(SAMPLES / "kimlik-avi.eml")
