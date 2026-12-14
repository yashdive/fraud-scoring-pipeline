"""Tests for finding the raw competition files."""

from pathlib import Path

import pytest

from fraud.data import MissingRawDataError, find_raw_files


def test_finds_every_required_file(raw_dir: Path, required_files: list[str]) -> None:
    found = find_raw_files(raw_dir, required_files)

    assert found == {Path(name).stem: raw_dir / name for name in required_files}


def test_missing_file_is_named_in_the_error(raw_dir: Path, required_files: list[str]) -> None:
    (raw_dir / "train_identity.csv").unlink()

    with pytest.raises(MissingRawDataError) as excinfo:
        find_raw_files(raw_dir, required_files)

    message = str(excinfo.value)
    assert "train_identity.csv" in message
    assert "train_transaction.csv" not in message
    assert "make data" in message


def test_missing_folder_gives_a_clear_error(tmp_path: Path, required_files: list[str]) -> None:
    with pytest.raises(MissingRawDataError, match="make data"):
        find_raw_files(tmp_path / "does-not-exist", required_files)


def test_missing_raw_data_error_is_a_file_not_found_error() -> None:
    assert issubclass(MissingRawDataError, FileNotFoundError)
