"""Build and validate the Windows release ZIP from a committed Git tree."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from uuid import UUID
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
VERSION = re.compile(r"[0-9]+(?:\.[0-9]+){1,3}")
PAYLOAD = ("SquareHole.manifest", "SquareHole.py", "config.py", "SquareHole", "lib")
REQUIRED_FILES = {
    "SquareHole/SquareHole.manifest",
    "SquareHole/SquareHole.py",
    "SquareHole/SquareHole/__init__.py",
    "SquareHole/SquareHole/SquareHole/__init__.py",
    "SquareHole/SquareHole/SquareHole/entry.py",
    "SquareHole/config.py",
    "SquareHole/lib/fusionAddInUtils/__init__.py",
}


def build_package(tag):
    if tag and not VERSION.fullmatch(tag.removeprefix("v")):
        raise ValueError(f"Expected a numeric release tag, got {tag!r}.")

    ref = f"refs/tags/{tag}" if tag else "HEAD"
    data = subprocess.check_output(
        [
            "git", "archive", "--format=zip", "--prefix=SquareHole/", ref, "--",
            *PAYLOAD, ":(exclude,glob)**/__pycache__/**", ":(exclude,glob)**/*.pyc",
        ],
        cwd=ROOT,
    )

    with ZipFile(BytesIO(data)) as archive:
        missing = REQUIRED_FILES.difference(archive.namelist())
        if missing:
            raise ValueError(f"Missing files in the release ZIP: {', '.join(sorted(missing))}")
        if corrupt := archive.testzip():
            raise ValueError(f"Corrupt file in the release ZIP: {corrupt}")

        manifest = json.loads(archive.read("SquareHole/SquareHole.manifest"))
        version = manifest["version"]
        if not VERSION.fullmatch(version):
            raise ValueError("SquareHole.manifest needs a numeric version.")
        if tag and tag.removeprefix("v") != version:
            raise ValueError(f"Tag {tag!r} does not match manifest version {version!r}.")
        UUID(manifest["id"])
        if manifest["supportedOS"] != "windows":
            raise ValueError("The Windows ZIP requires supportedOS to be windows.")

        for name in archive.namelist():
            if name.endswith(".py"):
                compile(archive.read(name), name, "exec")

    output = Path("dist") / f"SquareHole-{version}-windows.zip"
    (ROOT / output).parent.mkdir(exist_ok=True)
    (ROOT / output).write_bytes(data)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="Package this release tag instead of HEAD.")
    args = parser.parse_args()
    print(build_package(args.tag).as_posix())
