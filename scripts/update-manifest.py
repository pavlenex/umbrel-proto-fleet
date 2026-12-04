#!/usr/bin/env python3
"""Update docker-compose.yml image digests and umbrel-app.yml version/releaseNotes."""

import argparse
import pathlib
import re
import sys


def format_folded_block(key: str, text: str) -> str:
    cleaned = text.strip()
    if not cleaned:
        return f'{key}: ""'
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", cleaned) if p.strip()]
    indented_paragraphs = []
    for para in paragraphs:
        lines = ["  " + line.rstrip() for line in para.splitlines()]
        indented_paragraphs.append("\n".join(lines))
    body = "\n\n\n".join(indented_paragraphs)
    return f"{key}: >-\n{body}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--app-dir", required=True)
    parser.add_argument("--upstream-tag", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--api-image", required=True)
    parser.add_argument("--client-image", required=True)
    parser.add_argument("--db-image", required=True)
    parser.add_argument("--release-notes-file", default="")
    args = parser.parse_args()

    app_dir = pathlib.Path(args.app_dir)
    compose_path = app_dir / "docker-compose.yml"
    manifest_path = app_dir / "umbrel-app.yml"
    upstream_tag_path = app_dir.parent / ".upstream-tag"

    compose = compose_path.read_text(encoding="utf-8")
    replacements = {
        r"ghcr\.io/[^/\s]+/umbrel-proto-fleet/client:[^\s]+": args.client_image,
        r"ghcr\.io/[^/\s]+/umbrel-proto-fleet/api:[^\s]+": args.api_image,
        r"ghcr\.io/[^/\s]+/umbrel-proto-fleet/timescaledb:[^\s]+": args.db_image,
    }
    for pattern, repl in replacements.items():
        updated, count = re.subn(pattern, repl, compose)
        if count != 1:
            print(f"Expected 1 match for {pattern}, found {count}", file=sys.stderr)
            return 1
        compose = updated
    compose_path.write_text(compose, encoding="utf-8")

    manifest = manifest_path.read_text(encoding="utf-8")
    manifest, count = re.subn(
        r'^version:\s*".*"$',
        f'version: "{args.version}"',
        manifest,
        count=1,
        flags=re.MULTILINE,
    )
    if count != 1:
        print("Failed to update version in umbrel-app.yml", file=sys.stderr)
        return 1

    notes = ""
    if args.release_notes_file:
        p = pathlib.Path(args.release_notes_file)
        if p.exists():
            notes = p.read_text(encoding="utf-8").strip()

    notes_block = format_folded_block("releaseNotes", notes)
    manifest, count = re.subn(
        r"^releaseNotes:.*?(?=\n\ndeveloper:|\ndeveloper:)",
        notes_block,
        manifest,
        count=1,
        flags=re.MULTILINE | re.DOTALL,
    )
    if count != 1:
        print("Failed to update releaseNotes in umbrel-app.yml", file=sys.stderr)
        return 1

    manifest_path.write_text(manifest, encoding="utf-8")
    upstream_tag_path.write_text(args.upstream_tag.strip() + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
