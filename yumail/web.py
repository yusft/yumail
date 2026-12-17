"""Yerel tarayıcı arayüzü. Yüklenen .eml bellekte analiz edilir, diske yazılmaz."""
from __future__ import annotations

from html import escape

from flask import Flask, request

from .analyzer import analyze

app = Flask(__name__)

_PAGE = """<!doctype html><html lang=tr><meta charset=utf-8>
<title>yumail</title><style>
body{{font:16px system-ui;max-width:760px;margin:40px auto;padding:0 16px;color:#1b1b1b}}
h1{{font-size:22px}} .box{{border:2px dashed #bbb;padding:24px;border-radius:10px}}
.score{{font-size:40px;font-weight:700}} .b{{padding:4px 10px;border-radius:6px;color:#fff}}
.high{{background:#c0392b}} .medium{{background:#e67e22}} .low{{background:#f1c40f;color:#000}}
.f{{border-left:4px solid #ccc;padding:8px 12px;margin:8px 0;background:#f7f7f7}}
small{{color:#666}}</style>
<h1>yumail — e-posta kimlik avı analizi</h1>
<form class=box method=post enctype=multipart/form-data>
<p>Bir <b>.eml</b> dosyası seç (içeriği sunucuya kaydedilmez):</p>
<input type=file name=eml accept=.eml required> <button>Analiz et</button></form>
{result}</html>"""


def _render(report) -> str:
    # Konu, gönderen ve bulgu detayları saldırganın yazdığı metindir: hepsi kaçışlanır.
    color = {"Tehlikeli": "high", "Şüpheli": "medium", "Dikkat": "low"}.get(report.verdict, "low")
    rows = "".join(
        f"<div class=f><b>{escape(f.title)}</b> <span class='b {f.severity}'>{f.severity}</span>"
        f"<br><small>{escape(f.detail or '')}</small></div>"
        for f in sorted(report.findings, key=lambda x: -x.points)
    ) or "<p>Iz bulunamadi.</p>"
    return (f"<hr><p><b>Konu:</b> {escape(report.subject or '(yok)')}<br>"
            f"<b>Gonderen:</b> {escape(report.from_name or '')} &lt;{escape(report.from_addr or '')}&gt;</p>"
            f"<p class=score>{report.score}/100 "
            f"<span class='b {color}'>{report.verdict}</span></p>{rows}")


@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    if request.method == "POST" and (f := request.files.get("eml")):
        result = _render(analyze(f.read()))
    return _PAGE.format(result=result)


def main() -> None:
    app.run(host="127.0.0.1", port=7000, debug=False)


if __name__ == "__main__":
    main()
