"""Tüm kontrolleri tek rapora toplar."""
from __future__ import annotations

from pathlib import Path

from .attachments import check_attachments
from .headers import check_headers
from .links import check_links
from .model import Report
from .parser import ParsedMail


def analyze(raw: bytes) -> Report:
    """Ham .eml baytlarını alır, doldurulmuş Report döndürür."""
    mail = ParsedMail.from_bytes(raw)
    report = Report(subject=mail.subject, from_addr=mail.from_addr,
                    from_name=mail.from_name)
    check_headers(mail, report)
    check_links(mail, report)
    check_attachments(mail, report)
    return report


def analyze_file(path: str | Path) -> Report:
    return analyze(Path(path).read_bytes())
