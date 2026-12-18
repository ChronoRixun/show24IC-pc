"""Locate the sibling launcher payload for standalone maintenance scripts."""
from pathlib import Path
import sys

RUNTIME = Path(__file__).resolve().parent.parent / "edition"
if str(RUNTIME) not in sys.path:
    sys.path.insert(0, str(RUNTIME))
