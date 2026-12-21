#!/usr/bin/env python3
"""Deliver the snowman-in-the-coffee-queue picture to the output folder.

The artwork ships beside this file as entry.png (1024x1024, palette PNG).
This entrypoint only copies it into place and sanity-checks the bytes, so
it runs on the bare standard library inside the grader sandbox.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_EDGE = 1024
MAX_BYTES = 1024 * 1024


def pick_output_dir(argv):
    """argv wins, then the harness env var, then the grader default."""
    if len(argv) > 1 and argv[1]:
        return argv[1]
    from_env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if from_env:
        return from_env
    return "/output"


def read_png_edge(blob):
    """Return (width, height) from the IHDR chunk of a PNG byte string."""
    if len(blob) < 24:
        raise ValueError("entry.png is too short to hold a PNG header")
    if blob[:8] != PNG_MAGIC:
        raise ValueError("entry.png does not start with the PNG signature")
    if blob[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", blob[16:24])
    return width, height


def main(argv):
    with open(SOURCE, "rb") as handle:
        blob = handle.read()

    width, height = read_png_edge(blob)
    if (width, height) != (EXPECTED_EDGE, EXPECTED_EDGE):
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    if len(blob) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(blob)} bytes, over the 1 MiB gate")

    out_dir = pick_output_dir(argv)
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)

    with open(target, "rb") as handle:
        landed = handle.read()
    if landed != blob:
        raise ValueError("the copied entry.png does not match the shipped one")

    digest = hashlib.sha256(blob).hexdigest()
    print(f"wrote {target} ({len(blob)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
