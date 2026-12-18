#!/usr/bin/env python3
"""Sleepy owl barista entry: copy the bundled PNG to /output/entry.png.

Standard library only (the grader has no Pillow): the image ships as
assets/entry.png and is verified by parsing the PNG IHDR header.
"""

import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)


def png_dimensions(path):
    """Return (width, height) read from the PNG IHDR chunk."""
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "assets", "entry.png")
    if not os.path.isfile(source):
        print(f"missing bundled image: {source}", file=sys.stderr)
        return 1

    size = png_dimensions(source)
    if size != EXPECTED_SIZE:
        print(f"unexpected image size {size}, want {EXPECTED_SIZE}", file=sys.stderr)
        return 1

    # Prefer the grader's /output; fall back to a local output/ folder when
    # /output is not writable (e.g. running on a dev machine).
    output_dir = "/output"
    try:
        os.makedirs(output_dir, exist_ok=True)
        probe = os.path.join(output_dir, ".write-probe")
        with open(probe, "wb"):
            pass
        os.remove(probe)
    except OSError:
        output_dir = os.path.join(here, "output")
        os.makedirs(output_dir, exist_ok=True)

    destination = os.path.join(output_dir, "entry.png")
    shutil.copyfile(source, destination)
    os.chmod(destination, 0o644)

    written = png_dimensions(destination)
    if written != EXPECTED_SIZE:
        print(f"output size mismatch: {written}", file=sys.stderr)
        return 1
    if os.path.getsize(destination) != os.path.getsize(source):
        print("output byte size differs from bundled image", file=sys.stderr)
        return 1
    print(f"wrote {destination} ({written[0]}x{written[1]}, "
          f"{os.path.getsize(destination)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
