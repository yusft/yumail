"""Gövdedeki bağlantıları çıkarır ve kimlik avı işaretlerini arar."""
from __future__ import annotations

import re
from html.parser import HTMLParser
from urllib.parse import urlparse

from .model import Report
from .parser import ParsedMail

_URL = re.compile(r"https?://[^\s\"'<>)\]]+", re.I)
_SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "cutt.ly"}
# Sık taklit edilen markalar; yakın yazımlar lookalike sayılır.
_BRANDS = {"paypal", "microsoft", "apple", "google", "amazon", "netflix",
           "instagram", "facebook", "garanti", "akbank", "ziraat", "turkiye"}
_URGENCY = re.compile(
    r"\b(acil|hemen|derhal|hesab[ıi]n[ıi]z|askıya|doğrula|şifren|parolan|"
    r"urgent|verify|suspend|password|confirm your)\b", re.I)


class _Anchors(HTMLParser):
    """<a href=...>metin</a> çiftlerini toplar."""

    def __init__(self) -> None:
        super().__init__()
        self.pairs: list[tuple[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href = dict(attrs).get("href")
            self._text = []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href:
            self.pairs.append((self._href, "".join(self._text).strip()))
            self._href = None


def _host(url: str) -> str:
    return (urlparse(url).hostname or "").lower()


def _looks_like_brand(host: str) -> str | None:
    """Marka adı bir etiketin İÇİNE gömülmüşse (garantii, paypal-guvenlik) döndürür.
    Markanın kendi etiketi olduğu meşru alan adları (garanti.com.tr) işaretlenmez."""
    for label in host.split("."):
        for brand in _BRANDS:
            if brand in label and label != brand:
                return brand
    return None


def check_links(mail: ParsedMail, report: Report) -> None:
    urls = set(_URL.findall(mail.text_body)) | set(_URL.findall(mail.html_body))

    anchors = _Anchors()
    if mail.html_body:
        anchors.feed(mail.html_body)
        urls.update(h for h, _ in anchors.pairs if h.lower().startswith("http"))

    for url in urls:
        host = _host(url)
        if not host:
            continue
        if re.fullmatch(r"[\d.]+", host):
            report.add("ip_url", "high", "Bağlantı IP adresine gidiyor", url)
        if "xn--" in host:
            report.add("punycode", "high", "Punycode (sahte harf) alan adı", url)
        if "@" in urlparse(url).netloc:
            report.add("userinfo_url", "high", "URL içinde @ ile gizlenmiş hedef", url)
        if host in _SHORTENERS:
            report.add("shortener", "low", "Kısaltılmış bağlantı (hedef gizli)", url)
        brand = _looks_like_brand(host)
        if brand:
            report.add("lookalike", "high", f"'{brand}' markasını taklit eden alan adı", url)

    # Görünen metin ile gerçek hedef farklı alan adı ise klasik tuzaktır.
    for href, text in anchors.pairs:
        shown = _URL.search(text)
        if shown and _host(href) and _host(shown.group()) and _host(href) != _host(shown.group()):
            report.add("anchor_mismatch", "high", "Bağlantı metni gerçek hedefi gizliyor",
                       f"Görünen {_host(shown.group())} → gerçek {_host(href)}")

    body = f"{mail.subject}\n{mail.text_body}"
    if _URGENCY.search(body) and urls:
        report.add("urgency", "low", "Aciliyet/kimlik bilgisi dili + bağlantı",
                   "Panik yaratıp tıklatma kalıbı.")
