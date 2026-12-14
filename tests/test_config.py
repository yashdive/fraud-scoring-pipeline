"""Tests for loading project configuration."""

from pathlib import Path

import pytest

from fraud.config import PROJECT_ROOT, load_config, resolve_path


def test_default_config_lists_competition_and_files(required_files: list[str]) -> None:
    config = load_config()

    assert config["data"]["competition"] == "ieee-fraud-detection"
    assert config["data"]["raw_dir"] == "data/raw"
    assert config["data"]["required_files"] == required_files


def test_env_var_points_to_another_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    other = tmp_path / "other.yaml"
    other.write_text("data:\n  raw_dir: somewhere/else\n")
    monkeypatch.setenv("FRAUD_CONFIG", str(other))

    assert load_config()["data"]["raw_dir"] == "somewhere/else"


def test_missing_config_file_names_the_path(tmp_path: Path) -> None:
    missing = tmp_path / "nope.yaml"

    with pytest.raises(FileNotFoundError, match="nope.yaml"):
        load_config(missing)


def test_relative_paths_resolve_from_repo_root_not_cwd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    assert resolve_path("data/raw") == PROJECT_ROOT / "data" / "raw"


def test_absolute_paths_are_kept(tmp_path: Path) -> None:
    assert resolve_path(tmp_path) == tmp_path
