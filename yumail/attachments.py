"""Ek dosyalarda tehlikeli tür ve gizlenmiş uzantı arar."""
from __future__ import annotations

from .model import Report
from .parser import ParsedMail

# Çalıştırılabilir veya betik içeren uzantılar.
_DANGER = {".exe", ".scr", ".com", ".pif", ".bat", ".cmd", ".ps1", ".vbs",
           ".js", ".jse", ".wsf", ".hta", ".jar", ".msi", ".lnk", ".iso",
           ".img", ".reg", ".cpl"}
# Makro taşıyabilen Office türleri.
_MACRO = {".docm", ".xlsm", ".pptm", ".dotm", ".xlam"}
# Gerçek uzantıyı gizlemek için kullanılan sahte ilk uzantı.
_DECOY = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".jpg", ".png", ".txt"}


def _ext(name: str) -> str:
    return ("." + name.rsplit(".", 1)[-1].lower()) if "." in name else ""


def check_attachments(mail: ParsedMail, report: Report) -> None:
    for att in mail.attachments:
        name = att.filename.lower()
        ext = _ext(name)
        parts = name.split(".")

        if len(parts) >= 3 and ("." + parts[-2]) in _DECOY and ext in _DANGER:
            report.add("double_ext", "high", "Çift uzantılı ek (gerçek türü gizli)",
                       att.filename)
        elif ext in _DANGER:
            report.add("danger_ext", "high", "Çalıştırılabilir ek dosya", att.filename)
        elif ext in _MACRO:
            report.add("macro_office", "medium", "Makrolu Office belgesi", att.filename)
        elif ext in {".zip", ".rar", ".7z", ".gz"}:
            report.add("archive", "low", "Sıkıştırılmış ek (içeriği görünmüyor)",
                       att.filename)
        elif ext in {".html", ".htm"}:
            report.add("html_attach", "medium", "HTML eki (sahte giriş sayfası olabilir)",
                       att.filename)
