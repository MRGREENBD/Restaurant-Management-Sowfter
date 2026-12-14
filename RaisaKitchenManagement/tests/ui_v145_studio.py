"""Compatibility entry point: v1.4.6 intentionally replaces the old Skip button."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('ui_v146.py')),run_name='__main__')
