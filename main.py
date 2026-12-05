#!/usr/bin/env python3
"""Entrypoint for news-image-20261205 (pure standard library).

Copies the already-rendered entry.png (in this repository) to
/output/entry.png, or to $MAKEFUN_OUTPUT_DIR/entry.png when set.
No network, no rendering, no imports beyond the standard library.
"""
import os
import shutil
import stat

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    os.chmod(dst, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
