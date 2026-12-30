import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from load import load_ast, load_isolates  # noqa: E402


@pytest.fixture(scope="session")
def iso():
    return load_isolates()


@pytest.fixture(scope="session")
def ast():
    return load_ast()
