import os
import re
import subprocess  # ruff: ignore[suspicious-subprocess-import]
import zlib
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

BZFS = "/usr/local/bin/bzfs"
PORT = str(10000 + os.getpid() % 50000)
CACHE_HEADER_SIZE = 14

METADATA_WORDS = "metadata|title|version|author|created|sourceurl|license|description|endmetadata"
EXPECTED_LINES = [
    rf'.*: warning \(line \d+\): invalid object type "({METADATA_WORDS})" - skipping',
    r"",
    r"LIBCURL version: .*",
    r"Plugin: .* loaded from .*",
    r".*: \(line \d+\): including .*",
    r"Map size: uncompressed = \d+, compressed = \d+",
    r"Running a (private|public) server with the following settings:",
    r"There is a voting arbiter with the following settings:",
    r"Shutting down server: uptime.*",
    r"type: \d",
    r"options: [0-9A-F]+",
    r"set variable: .*",
    r"queued variable( set)?: .*",
    r"using (spam|team flag|speed|time) .*",
    r"Warning: disabling (speed|height) checking due to physics drivers",
    r"WARNING: enabling flag and tank spawns on buildings due to waterLevel",
    r"[ \t]+.*",
    r"WARNING: Publicly listed bzfs servers must register .*",
    r"File transfer terminated with error from libcurl 6 : Could not resolve host: my\.bzflag\.org",
]
EXPECTED = re.compile("|".join(EXPECTED_LINES))


@dataclass(frozen=True)
class Report:
    complaints: list[str]
    database: bytes


def load(content: str) -> Report:
    with TemporaryDirectory() as directory:
        world, cache = Path(directory, "test.bzw"), Path(directory, "test.bin")
        world.write_text(content, encoding="utf-8")
        process = subprocess.run(  # ruff: ignore[subprocess-without-shell-equals-true]
            [BZFS, "-d", "-a", "0", "0", "-p", PORT, "-noMasterBanlist", "-world", str(world), "-cacheout", str(cache)],
            cwd=directory,
            capture_output=True,
            encoding="utf-8",
            timeout=60,
            check=False,
        )
        complaints = [line for line in (process.stdout + process.stderr).splitlines() if not EXPECTED.fullmatch(line)]
        if process.returncode or not cache.exists():
            return Report([*complaints, f"bzfs exited with {process.returncode}"], b"")
        return Report(complaints, zlib.decompress(cache.read_bytes()[CACHE_HEADER_SIZE:-4]))
