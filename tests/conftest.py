"""Shared pytest fixtures."""

from pathlib import Path

import pytest

REQUIRED_FILES = [
    "train_transaction.csv",
    "train_identity.csv",
    "test_transaction.csv",
    "test_identity.csv",
    "sample_submission.csv",
]


@pytest.fixture
def required_files() -> list[str]:
    """The competition files every test expects."""
    return list(REQUIRED_FILES)


@pytest.fixture
def raw_dir(tmp_path: Path, required_files: list[str]) -> Path:
    """A raw data folder holding tiny stand-ins for every competition file."""
    folder = tmp_path / "raw"
    folder.mkdir()
    for name in required_files:
        (folder / name).write_text("TransactionID\n1\n")
    return folder
