import io

from yumail.web import app


def test_web_xss_kacislanir():
    evil = (b"From: \"<img src=x onerror=alert(1)>\" <a@b.com>\r\nTo: c@d.com\r\n"
            b"Subject: <script>alert(1)</script>\r\n\r\nmerhaba\r\n")
    r = app.test_client().post("/", data={"eml": (io.BytesIO(evil), "x.eml")},
                               content_type="multipart/form-data")
    body = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;" in body
    assert "<img src=x" not in body
