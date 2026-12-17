"""Komut satırı: yumail dosya.eml [--json]"""
from __future__ import annotations

import argparse
import json
import sys

from .analyzer import analyze_file

_SEV = {"high": "YUKSEK", "medium": "ORTA", "low": "DUSUK", "info": "BILGI"}


def _text(report) -> str:
    lines = [
        f"Konu     : {report.subject or '(yok)'}",
        f"Gonderen : {report.from_name} <{report.from_addr}>",
        f"Skor     : {report.score}/100  ->  {report.verdict}",
        "-" * 56,
    ]
    if not report.findings:
        lines.append("Iz bulunamadi.")
    for f in sorted(report.findings, key=lambda x: -x.points):
        lines.append(f"[{_SEV.get(f.severity, f.severity):6}] {f.title}")
        if f.detail:
            lines.append(f"         {f.detail}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="yumail", description="E-posta (.eml) kimlik avı analizi")
    ap.add_argument("eml", help=".eml dosyasının yolu")
    ap.add_argument("--json", action="store_true", help="JSON çıktı ver")
    args = ap.parse_args(argv)

    # Windows konsolu utf-8 olmayabilir; Türkçe ve okları bozulmadan yaz.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    try:
        report = analyze_file(args.eml)
    except FileNotFoundError:
        print(f"Dosya bulunamadi: {args.eml}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
