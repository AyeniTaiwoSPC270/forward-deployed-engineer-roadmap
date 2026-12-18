"""logreport — parse and summarise structured log files."""

from .parser import Entry, LogError, load, parse_line
from .report import Report

__all__ = ["Entry", "LogError", "Report", "load", "parse_line"]
__version__ = "0.1.0"
