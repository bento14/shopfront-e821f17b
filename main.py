#!/usr/bin/env python3
"""THE TEAPOT, number 7 - a tea shop whose building is one giant teapot.

The shopfront picture (shopfront.png, 600x800 portrait) was made with an
image model under art direction, then checked by eye: one teapot building
on a cobblestone pavement, the name THE TEAPOT on the sign band, the
number 7 on a brass plaque beside the door, teapots and cups glowing in
the windows, and a ribbon of steam curling from the spout into a heart.
You know what it sells before you read a word.

This program validates the picture (PNG signature, 600x800, under the
1 MiB gate) and writes it to /output/entry.png. Standard library only,
no network.
"""
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "shopfront.png")
EXPECTED_W, EXPECTED_H = 600, 800
MAX_BYTES = 1024 * 1024


def png_size(path):
    """Return (width, height) from the PNG IHDR chunk."""
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise ValueError("shopfront.png is not a PNG")
    return struct.unpack(">II", head[16:24])


def png_is_whole(path):
    """Walk every chunk, checking CRCs, and require a final IEND.

    The gate refuses a truncated picture, so prove wholeness here
    rather than copying a file that would score 0.
    """
    with open(path, "rb") as f:
        data = f.read()
    pos = 8
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        end = pos + 8 + length
        if end + 4 > len(data):
            return False
        crc = struct.unpack(">I", data[end:end + 4])[0]
        if zlib.crc32(data[pos + 4:end]) & 0xFFFFFFFF != crc:
            return False
        pos = end + 4
        if tag == b"IEND":
            return pos == len(data)
    return False


def main():
    if not os.path.isfile(SOURCE):
        sys.exit("shopfront.png missing next to main.py")
    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        sys.exit(f"shopfront.png is {size} bytes, over the 1 MiB gate")
    width, height = png_size(SOURCE)
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        sys.exit(f"shopfront.png is {width}x{height}, expected 600x800")
    if not png_is_whole(SOURCE):
        sys.exit("shopfront.png is truncated or corrupt")
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(SOURCE, "rb") as f:
        picture = f.read()
    tmp = out + ".tmp"
    with open(tmp, "wb") as f:
        f.write(picture)
    os.replace(tmp, out)
    print(f"wrote {out}: {width}x{height}, {size} bytes")


if __name__ == "__main__":
    main()
