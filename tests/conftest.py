"""
conftest.py

Ensures the project root is on sys.path so `import runtime.x`,
`import preprocessing.x`, etc. resolve correctly no matter where
pytest (or another test runner) is invoked from.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
