"""Ham .eml baytlarını analizin kullandığı alanlara ayırır."""
from __future__ import annotations

from dataclasses import dataclass, field
from email import message_from_bytes
from email.message import EmailMessage
from email.policy import default
from email.utils import getaddresses, parseaddr


def _domain(addr: str) -> str:
    """E-posta adresinden alan adını küçük harfle döndürür."""
    _, email = parseaddr(addr or "")
    return email.rsplit("@", 1)[-1].lower() if "@" in email else ""


@dataclass
class Attachment:
    filename: str
    content_type: str
    size: int


@dataclass
class ParsedMail:
    subject: str = ""
    from_name: str = ""
    from_addr: str = ""
    from_domain: str = ""
    return_path_domain: str = ""
    reply_to_domain: str = ""
    auth_results: str = ""
    received: list[str] = field(default_factory=list)
    text_body: str = ""
    html_body: str = ""
    attachments: list[Attachment] = field(default_factory=list)

    @classmethod
    def from_bytes(cls, raw: bytes) -> "ParsedMail":
        msg: EmailMessage = message_from_bytes(raw, policy=default)
        name, addr = parseaddr(msg.get("From", ""))
        pm = cls(
            subject=str(msg.get("Subject", "")),
            from_name=name,
            from_addr=addr,
            from_domain=_domain(addr),
            return_path_domain=_domain(msg.get("Return-Path", "")),
            reply_to_domain=_domain(
                (getaddresses(msg.get_all("Reply-To", [])) or [("", "")])[0][1]
            ),
            auth_results=" ".join(msg.get_all("Authentication-Results", [])).lower(),
            received=[str(h) for h in msg.get_all("Received", [])],
        )
        pm._read_body(msg)
        return pm

    def _read_body(self, msg: EmailMessage) -> None:
        for part in msg.walk():
            if part.is_multipart():
                continue
            disp = (part.get_content_disposition() or "")
            ctype = part.get_content_type()
            if disp == "attachment" or part.get_filename():
                payload = part.get_payload(decode=True) or b""
                self.attachments.append(
                    Attachment(part.get_filename() or "(isimsiz)", ctype, len(payload))
                )
            elif ctype == "text/plain" and not self.text_body:
                self.text_body = part.get_content()
            elif ctype == "text/html" and not self.html_body:
                self.html_body = part.get_content()
