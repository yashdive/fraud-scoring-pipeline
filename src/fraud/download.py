"""Download the competition files with the Kaggle CLI.

Run with ``python -m fraud.download`` (or ``make data``). Pass ``--force`` to
download again even when every file is already present.
"""

import argparse
import subprocess
import zipfile
from collections.abc import Iterable
from pathlib import Path

from fraud.config import load_config, resolve_path
from fraud.data import MissingRawDataError, find_raw_files


def download_competition(
    competition: str,
    raw_dir: Path,
    required: Iterable[str],
    force: bool = False,
) -> dict[str, Path]:
    """Download and unzip ``competition`` into ``raw_dir``, then check every file is there.

    Skips the download when all ``required`` files are already present, unless
    ``force`` is set.

    Raises:
        RuntimeError: if the Kaggle CLI is missing or the download fails.
        MissingRawDataError: if the archive lacks a required file.
    """
    required = list(required)
    if not force:
        try:
            return find_raw_files(raw_dir, required)
        except MissingRawDataError:
            pass

    raw_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["kaggle", "competitions", "download", "-c", competition, "-p", str(raw_dir)]
    try:
        subprocess.run(cmd, check=True)
    except FileNotFoundError as err:
        raise RuntimeError("Kaggle CLI not found. Run `make setup` first.") from err
    except subprocess.CalledProcessError as err:
        raise RuntimeError(
            f"Kaggle download of '{competition}' failed. Check that you accepted the "
            f"competition rules at https://www.kaggle.com/competitions/{competition}/rules "
            "and that your API token is in ~/.kaggle/."
        ) from err

    archive = raw_dir / f"{competition}.zip"
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(raw_dir)
    archive.unlink()

    return find_raw_files(raw_dir, required)


def main() -> None:
    """Download the files named in the project config."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="download even if files exist")
    args = parser.parse_args()

    data = load_config()["data"]
    raw_dir = resolve_path(data["raw_dir"])
    found = download_competition(data["competition"], raw_dir, data["required_files"], args.force)
    print(f"{len(found)} raw files ready in {raw_dir}:")
    for path in found.values():
        print(f"  {path.name}")


if __name__ == "__main__":
    main()
