"""yumail - .eml phishing analizcisi."""
from .model import Finding, Report
from .analyzer import analyze, analyze_file

__all__ = ["Finding", "Report", "analyze", "analyze_file"]
