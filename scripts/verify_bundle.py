"""Verify the files and path entries listed in the release manifest."""

from hashlib import sha256
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "verification/MANIFEST.sha256"


def verify() -> int:
    paths = set()
    for number, line in enumerate((ROOT / MANIFEST).read_text().splitlines(), start=1):
        match = re.fullmatch(r"([a-f0-9]{64})  (.+)", line)
        if match is None:
            raise ValueError(f"Manifest line {number} has an invalid format")
        expected, relative = match.groups()
        path = PurePosixPath(relative)
        if (
            path.is_absolute() or ".." in path.parts or path.as_posix() != relative
            or relative in paths or relative == MANIFEST
        ):
            raise ValueError(f"Invalid or duplicate manifest path {relative!r}")
        target = (ROOT / path).resolve()
        if not target.is_relative_to(ROOT) or not target.is_file():
            raise ValueError(f"Missing or out-of-bundle file {relative!r}")
        if sha256(target.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Digest mismatch for {relative!r}")
        paths.add(relative)
    if not paths:
        raise ValueError("Manifest has no file entries")
    return len(paths)


if __name__ == "__main__":
    try:
        print(f"Verified {verify()} bundle files")
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
