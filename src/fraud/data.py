"""Locate the raw competition files."""

from collections.abc import Iterable
from pathlib import Path


class MissingRawDataError(FileNotFoundError):
    """Raised when raw competition files are missing."""


def find_raw_files(raw_dir: Path, required: Iterable[str]) -> dict[str, Path]:
    """Return the path of every required file in ``raw_dir``, keyed by file stem.

    Raises:
        MissingRawDataError: if the folder or any file is missing. The message
            names every missing file and says how to download them.
    """
    required = list(required)
    if not raw_dir.is_dir():
        raise MissingRawDataError(
            f"Raw data folder not found: {raw_dir}. Run `make data` to download it."
        )
    missing = [name for name in required if not (raw_dir / name).is_file()]
    if missing:
        raise MissingRawDataError(
            f"Missing raw data files in {raw_dir}: {', '.join(missing)}. "
            "Run `make data` to download them."
        )
    return {Path(name).stem: raw_dir / name for name in required}
