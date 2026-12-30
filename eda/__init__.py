"""eda-autoreport: turn a CSV file into a single-file HTML report."""

from .profile import insights, load_csv, profile
from .report import build_report

__all__ = ["build_report", "insights", "load_csv", "profile"]
__version__ = "1.0.0"
