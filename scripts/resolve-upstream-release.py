#!/usr/bin/env python3
"""Determine whether a new upstream block/proto-fleet release should be packaged."""

import argparse
import json
import os
import pathlib
import re
import subprocess
import sys


def derive_version(tag: str) -> str:
    if tag.startswith("v"):
        return tag[1:]
    m = re.match(r"^nightly-\d{8}-([0-9a-f]{7,12})$", tag)
    if m:
        return m.group(1)[:7]
    return re.sub(r"[^A-Za-z0-9._-]", "-", tag)


def emit(gh_output: str, should_build: bool, upstream_tag: str = "", image_tag: str = "") -> None:
    lines = [
        f"should_build={'true' if should_build else 'false'}",
        f"upstream_tag={upstream_tag}",
        f"image_tag={image_tag}",
    ]
    if gh_output:
        with pathlib.Path(gh_output).open("a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    else:
        print("\n".join(lines))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream-tag", default="")
    parser.add_argument("--image-tag", default="")
    parser.add_argument("--current-tag-file", default=".upstream-tag")
    args = parser.parse_args()

    gh_output = os.environ.get("GITHUB_OUTPUT", "")
    tag_file = pathlib.Path(args.current_tag_file)
    current = tag_file.read_text(encoding="utf-8").strip() if tag_file.exists() else ""
    manual_tag = args.upstream_tag.strip()
    manual_img = args.image_tag.strip()

    if manual_tag:
        img_tag = manual_img or derive_version(manual_tag)
        print(f"Manual dispatch for upstream_tag={manual_tag} -> version={img_tag}")
        emit(gh_output, True, manual_tag, img_tag)
        return 0

    raw = subprocess.check_output(
        ["gh", "api", "repos/block/proto-fleet/releases/latest"],
        text=True,
    )
    rel = json.loads(raw)
    latest_tag = rel["tag_name"]

    # Never downgrade below the initial 0.7.0-series schema baseline (ed2ac82).
    m = re.match(r"^v(\d+)\.(\d+)\.(\d+)$", latest_tag)
    if not m:
        print(f"Latest release {latest_tag!r} is not a standard vX.Y.Z tag; skipping.")
        emit(gh_output, False)
        return 0

    semver = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
    if semver < (0, 7, 0):
        print(f"Latest stable release {latest_tag} is older than baseline v0.7.0 (current={current}); skipping.")
        emit(gh_output, False)
        return 0

    if latest_tag == current:
        print(f"Already synced to {latest_tag}; nothing to do.")
        emit(gh_output, False)
        return 0

    img_tag = manual_img or derive_version(latest_tag)
    print(f"New upstream release detected: {latest_tag} (previous={current}) -> version={img_tag}")
    emit(gh_output, True, latest_tag, img_tag)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
