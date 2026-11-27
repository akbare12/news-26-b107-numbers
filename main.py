"""Entry point for make.fun news-image-20261126 (b107, numbers, layout V103).

The image itself is rendered at build time by gen.py (Pillow) and committed
to this repository as entry.png. This program is intentionally tiny and uses
only the Python standard library: the grader runs with no third-party
packages installed, so importing PIL or numpy here would fail the run.

What it does:
  1. Find entry.png next to this file (the repository is mounted read-only
     as /bot when the grader runs, so we never write beside the source).
  2. Copy it byte for byte to the output directory named by the
     MAKEFUN_OUTPUT_DIR environment variable (default "out").
  3. Verify the copy: same size and same sha256 as the source, then print
     both so the run log shows the check passed.

The output file is always named entry.png, is at most 1024x1024 pixels,
and is at most 1 MiB, as the bounty rules require.
"""

import hashlib
import os
import shutil
import struct
import sys

# The image rendered by gen.py, shipped in this repository.
SOURCE_NAME = "entry.png"

# The grader sets MAKEFUN_OUTPUT_DIR; "out" is the local default.
DEFAULT_OUTPUT_DIR = "out"

# Bounty limits (RULES.txt): at most 1024 px on a side, at most 1 MiB.
MAX_SIDE = 1024
MAX_BYTES = 1048576


def sha256_of(path):
    """Return the hex sha256 digest of the file at path."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def source_path():
    """Absolute path of entry.png shipped beside this program."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def output_path():
    """Destination path inside MAKEFUN_OUTPUT_DIR (created if needed)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, SOURCE_NAME)


def check_image(path):
    """Refuse to ship an image that breaks the bounty size limits."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit("entry.png is %d bytes, over the 1 MiB limit" % size)
    with open(path, "rb") as handle:
        head = handle.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG file")
    width, height = struct.unpack(">II", head[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit("entry.png is %dx%d, over 1024x1024" % (width, height))
    return size, width, height


def main():
    src = source_path()
    if not os.path.isfile(src):
        raise SystemExit("missing %s next to main.py" % SOURCE_NAME)
    size = check_image(src)
    dst = output_path()
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != size[0]:
        raise SystemExit("copy size mismatch: %s" % dst)
    src_hash = sha256_of(src)
    dst_hash = sha256_of(dst)
    if src_hash != dst_hash:
        raise SystemExit("copy sha256 mismatch: %s" % dst)
    print("wrote %s (%d bytes, %dx%d, sha256=%s)" % (
        dst, size[0], size[1], size[2], dst_hash))
    return 0


if __name__ == "__main__":
    sys.exit(main())
