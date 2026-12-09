#!/usr/bin/env python3
"""Download and verify the Moore et al. cfRNA analysis repository."""

from __future__ import annotations

import argparse
import csv
import gzip
import os
from pathlib import Path
import subprocess
import sys
import tempfile


SOURCE_URL = "https://github.com/ohsu-cedar-comp-hub/2024_ngolab_cfRNA.git"
SOURCE_REMOTES = {
    SOURCE_URL,
    "https://github.com/ohsu-cedar-comp-hub/2024_ngolab_cfRNA",
    "git@github.com:ohsu-cedar-comp-hub/2024_ngolab_cfRNA.git",
}
REQUIRED_FILES = (
    Path("Analysis_Scripts/pdac_genecount.csv.gz"),
    Path("Analysis_Scripts/pdac_meta.csv"),
)


def verify_dataset(directory: Path) -> None:
    missing = [str(path) for path in REQUIRED_FILES if not (directory / path).is_file()]
    if missing:
        raise ValueError(f"Dataset is missing required files: {', '.join(missing)}")

    counts_path, metadata_path = (directory / path for path in REQUIRED_FILES)
    with gzip.open(counts_path, "rt", encoding="utf-8", newline="") as counts:
        if not next(csv.reader(counts), None):
            raise ValueError(f"Counts file is empty or invalid: {counts_path}")

    with metadata_path.open("rt", encoding="utf-8", newline="") as metadata:
        if not next(csv.reader(metadata), None):
            raise ValueError(f"Metadata file is empty or invalid: {metadata_path}")


def git_output(*args: str, cwd: Path | None = None) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def validate_existing_clone(directory: Path) -> str:
    remote = git_output("-C", str(directory), "remote", "get-url", "origin")
    if remote not in SOURCE_REMOTES:
        raise ValueError(
            f"{directory} is a Git repository, but its origin is not the Moore data source."
        )
    verify_dataset(directory)
    return git_output("-C", str(directory), "rev-parse", "HEAD")


def download(directory: Path) -> str:
    directory = directory.expanduser().resolve()
    repository_root = Path(__file__).resolve().parents[1]
    if directory == repository_root or repository_root in directory.parents:
        raise ValueError("Choose a destination outside the repository so downloaded data is not committed.")

    if directory.exists():
        if not directory.is_dir():
            raise ValueError(f"Destination already exists and is not a directory: {directory}")
        return validate_existing_clone(directory)

    directory.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix=f".{directory.name}-download-",
        dir=directory.parent,
    ) as temporary_directory:
        staging_path = Path(temporary_directory) / "repository"
        subprocess.run(
            ["git", "clone", "--depth", "1", SOURCE_URL, str(staging_path)],
            check=True,
        )
        verify_dataset(staging_path)
        commit = git_output("-C", str(staging_path), "rev-parse", "HEAD")
        os.replace(staging_path, directory)

    return commit


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Clone the Moore cfRNA analysis repository outside this Git repository."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(tempfile.gettempdir())
        / "bme6120-data"
        / "moore2025"
        / "2024_ngolab_cfRNA",
        help="destination directory (default: a bme6120-data folder under the system temp directory)",
    )
    args = parser.parse_args()

    try:
        commit = download(args.output_dir)
    except subprocess.CalledProcessError as error:
        print(f"Download failed while running git (exit code {error.returncode}).", file=sys.stderr)
        return error.returncode or 1
    except (OSError, ValueError) as error:
        print(f"Download failed: {error}", file=sys.stderr)
        return 1

    print(f"Moore dataset is ready at {args.output_dir.expanduser().resolve()}")
    print(f"Source commit: {commit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
