"""Veri modelleri: tek bir bulgu ve tüm rapor."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any

# Puan eşiği -> sözlü karar. Yüksek puan = yüksek risk.
VERDICTS = [(70, "Tehlikeli"), (40, "Şüpheli"), (15, "Dikkat"), (0, "Temiz")]

SEVERITY_POINTS = {"high": 35, "medium": 15, "low": 6, "info": 0}


@dataclass
class Finding:
    """Analizde bulunan tek bir iz. Puanı önem derecesinden gelir."""

    code: str
    severity: str  # high | medium | low | info
    title: str
    detail: str = ""

    @property
    def points(self) -> int:
        return SEVERITY_POINTS.get(self.severity, 0)


@dataclass
class Report:
    subject: str = ""
    from_addr: str = ""
    from_name: str = ""
    findings: list[Finding] = field(default_factory=list)

    def add(self, code: str, severity: str, title: str, detail: str = "") -> None:
        self.findings.append(Finding(code, severity, title, detail))

    @property
    def score(self) -> int:
        return min(100, sum(f.points for f in self.findings))

    @property
    def verdict(self) -> str:
        for threshold, label in VERDICTS:
            if self.score >= threshold:
                return label
        return "Temiz"

    def to_dict(self) -> dict[str, Any]:
        return {
            "subject": self.subject,
            "from_addr": self.from_addr,
            "from_name": self.from_name,
            "score": self.score,
            "verdict": self.verdict,
            "findings": [asdict(f) | {"points": f.points} for f in self.findings],
        }
