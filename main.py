#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261128 entry.

Copies the pre-rendered entry.png shipped in this repository to the
output directory the grader provides. Standard library only, no
network, deterministic: the same bytes are written on every run.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR") or "out"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("copied entry.png to", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
