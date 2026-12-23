"""
Defensive sys.path shim: this project has no src-layout and installs
nothing, so `import app...` only works when `backend/` is on sys.path.
Running `pytest` from `backend/` already arranges this on its own (pytest
walks up from this file through tests/__init__.py to the first directory
without an __init__.py — backend/ — and prepends that to sys.path), but
this shim makes the test suite collectible from any working directory.
"""

from __future__ import annotations

import os
import sys

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)
