"""Docker / repo-root entry for the MAFIL spoken menu."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

try:
    from mafil_voice import main
except ImportError:
    sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
    from mafil_voice import main


if __name__ == "__main__":
    raise SystemExit(main())
