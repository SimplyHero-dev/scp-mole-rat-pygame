"""Start the game straight from unzipped folder.

Requirements: Python 3 + pygame (or pygame-ce) pre-installed.

Run from the folder containing this file:
    python run.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from scp.main import main

if __name__ == "__main__":
    main()
