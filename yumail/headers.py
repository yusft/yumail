"""Kimlik doğrulama (SPF/DKIM/DMARC) ve gönderen tutarlılığı kontrolleri."""
from __future__ import annotations

import re

from .model import Report
from .parser import ParsedMail

# "spf=pass", "dkim=fail" gibi sonuçları yakalar.
_RESULT = r"{}=(\w+)"
# Görünen adın içine gizlenmiş bir alan adı (ör. "destek@banka.com <x@kotu.ru>").
_DOMAIN_IN_NAME = re.compile(r"[\w.-]+\.(?:com|net|org|gov|tr|io|co)", re.I)


def _result(auth: str, mech: str) -> str | None:
    m = re.search(_RESULT.format(mech), auth)
    return m.group(1) if m else None


def check_headers(mail: ParsedMail, report: Report) -> None:
    auth = mail.auth_results

    for mech in ("spf", "dkim", "dmarc"):
        res = _result(auth, mech)
        if res is None:
            report.add(f"{mech}_missing", "low", f"{mech.upper()} sonucu yok",
                       "Sunucu bu kontrolü yapmamış veya başlık silinmiş.")
        elif res in ("fail", "softfail", "none", "permerror", "temperror"):
            sev = "high" if mech == "dmarc" else "medium"
            report.add(f"{mech}_{res}", sev, f"{mech.upper()} = {res}",
                       "Gönderen alan adı doğrulanamadı; kimlik sahte olabilir.")

    fd = mail.from_domain
    if fd and mail.return_path_domain and mail.return_path_domain != fd:
        report.add("envelope_mismatch", "medium", "Zarf gönderen uyuşmuyor",
                   f"From: {fd} ≠ Return-Path: {mail.return_path_domain}")
    if fd and mail.reply_to_domain and mail.reply_to_domain != fd:
        report.add("replyto_mismatch", "medium", "Reply-To farklı alan adı",
                   f"Yanıtlar {mail.reply_to_domain} adresine gider, {fd} değil.")

    for hit in _DOMAIN_IN_NAME.findall(mail.from_name or ""):
        if fd and hit.lower() != fd and not fd.endswith("." + hit.lower()):
            report.add("display_name_spoof", "medium", "Görünen adda sahte alan adı",
                       f"Ad '{hit}' diyor ama adres {fd}.")
            break
