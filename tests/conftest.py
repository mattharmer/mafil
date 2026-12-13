"""Force mock/sim mode so importing hardware modules never touches GPIO."""

import os
import sys

import pytest

os.environ.setdefault("MAFIL_MOCK", "1")
os.environ.pop("MAFIL_ALLOW_SHUTDOWN", None)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


@pytest.fixture(autouse=True)
def _mock_env(monkeypatch):
    monkeypatch.setenv("MAFIL_MOCK", "1")
    monkeypatch.delenv("MAFIL_ALLOW_SHUTDOWN", raising=False)
