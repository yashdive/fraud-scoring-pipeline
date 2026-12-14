"""Tests for downloading the competition files. The Kaggle CLI is always mocked."""

import subprocess
import zipfile
from pathlib import Path
from typing import Any

import pytest

from fraud import download
from fraud.download import download_competition

COMPETITION = "ieee-fraud-detection"


def fake_kaggle(files: list[str]) -> Any:
    """Return a stand-in for subprocess.run that writes the zip Kaggle would download."""
    calls: list[list[str]] = []

    def run(cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append(cmd)
        target = Path(cmd[cmd.index("-p") + 1])
        target.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(target / f"{COMPETITION}.zip", "w") as archive:
            for name in files:
                archive.writestr(name, "TransactionID\n1\n")
        return subprocess.CompletedProcess(cmd, 0)

    run.calls = calls  # type: ignore[attr-defined]
    return run


def test_downloads_unzips_and_checks(
    tmp_path: Path, required_files: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    run = fake_kaggle(required_files)
    monkeypatch.setattr(download.subprocess, "run", run)
    raw_dir = tmp_path / "raw"

    found = download_competition(COMPETITION, raw_dir, required_files)

    assert run.calls == [
        ["kaggle", "competitions", "download", "-c", COMPETITION, "-p", str(raw_dir)]
    ]
    assert set(found) == {Path(name).stem for name in required_files}
    assert all(path.is_file() for path in found.values())
    assert not (raw_dir / f"{COMPETITION}.zip").exists()


def test_skips_download_when_files_already_present(
    raw_dir: Path, required_files: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    run = fake_kaggle(required_files)
    monkeypatch.setattr(download.subprocess, "run", run)

    download_competition(COMPETITION, raw_dir, required_files)

    assert run.calls == []


def test_force_downloads_even_when_present(
    raw_dir: Path, required_files: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    run = fake_kaggle(required_files)
    monkeypatch.setattr(download.subprocess, "run", run)

    download_competition(COMPETITION, raw_dir, required_files, force=True)

    assert len(run.calls) == 1


def test_archive_missing_a_file_fails_check(
    tmp_path: Path, required_files: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(download.subprocess, "run", fake_kaggle(required_files[:-1]))

    with pytest.raises(FileNotFoundError, match="sample_submission.csv"):
        download_competition(COMPETITION, tmp_path / "raw", required_files)


def test_kaggle_cli_not_installed(
    tmp_path: Path, required_files: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def missing_cli(cmd: list[str], **kwargs: Any) -> None:
        raise FileNotFoundError(cmd[0])

    monkeypatch.setattr(download.subprocess, "run", missing_cli)

    with pytest.raises(RuntimeError, match="make setup"):
        download_competition(COMPETITION, tmp_path / "raw", required_files)


def test_kaggle_failure_mentions_rules_and_token(
    tmp_path: Path, required_files: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def failing(cmd: list[str], **kwargs: Any) -> None:
        raise subprocess.CalledProcessError(1, cmd)

    monkeypatch.setattr(download.subprocess, "run", failing)

    with pytest.raises(RuntimeError) as excinfo:
        download_competition(COMPETITION, tmp_path / "raw", required_files)

    message = str(excinfo.value)
    assert "rules" in message
    assert "~/.kaggle" in message
