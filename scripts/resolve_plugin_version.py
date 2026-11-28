#!/usr/bin/env python3
"""Resolve the four-part Dalamud plugin version for a release tag.

Tag conventions:
    vX.Y.Z          stable release
    vX.Y.Z-pre.N    pre-release (testing channel)
    vX.Y.Z-rc.N     release candidate (testing channel)

The fourth version component keeps the plugin manifest and ``repo.json``
in sync while ensuring the testing version is always newer than the stable
version it replaces.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

INTERNAL_NAME = "FreeChat.Dalamud"

TAG_RE = re.compile(
    r"^v(?P<core>\d+\.\d+\.\d+)(?:-(?P<kind>pre|rc)\.(?P<n>\d+))?$"
)
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+\.\d+$")


def parse_version(value: str) -> tuple[int, int, int, int]:
    """Parse a 3- or 4-part numeric version into a 4-tuple."""
    parts = [int(part) for part in value.split(".")]
    if len(parts) == 3:
        parts.append(0)
    if len(parts) != 4:
        raise ValueError(f"Expected a 3- or 4-part version, got {value!r}")
    return parts[0], parts[1], parts[2], parts[3]


def format_version(parts: tuple[int, int, int, int]) -> str:
    return ".".join(str(part) for part in parts)


def load_entry(repo_json: Path | None) -> dict | None:
    if repo_json is None or not repo_json.exists():
        return None

    raw = repo_json.read_text(encoding="utf-8").strip()
    if not raw:
        return None

    data = json.loads(raw)
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        raise ValueError(f"{repo_json} must contain a JSON array")

    for item in data:
        if isinstance(item, dict) and item.get("InternalName") == INTERNAL_NAME:
            return item
    return None


def resolve(tag: str, entry: dict | None) -> tuple[str, bool]:
    """Return ``(version, is_prerelease)`` for the given tag."""
    match = TAG_RE.match(tag)
    if match is None:
        raise ValueError(
            f"Invalid tag {tag!r}; expected vX.Y.Z, vX.Y.Z-pre.N, or vX.Y.Z-rc.N"
        )

    core = match.group("core")
    kind = match.group("kind")
    is_prerelease = kind is not None
    pre_number = int(match.group("n")) if is_prerelease else 0

    if is_prerelease and pre_number < 1:
        raise ValueError(f"Pre-release number must be at least 1 in {tag!r}")

    core_tuple = parse_version(f"{core}.0")
    stable_tuple = (
        parse_version(str(entry["AssemblyVersion"]))
        if entry and entry.get("AssemblyVersion")
        else None
    )
    # 0.0.0.0 is the placeholder used before the first stable release. A
    # testing-exclusive entry (first prerelease) is also not a stable baseline.
    has_stable = (
        stable_tuple is not None
        and stable_tuple != (0, 0, 0, 0)
        and not (entry and entry.get("IsTestingExclusive") is True)
    )
    core_parts = tuple(int(part) for part in core.split("."))

    if is_prerelease:
        if has_stable and core_tuple <= stable_tuple:
            raise ValueError(
                f"Pre-release core {core} must be greater than the current stable "
                f"{format_version(stable_tuple)}."
            )

        expected = parse_version(f"{core}.{pre_number}")
        testing = entry.get("TestingAssemblyVersion") if entry else None
        if testing:
            testing_tuple = parse_version(str(testing))
            if testing_tuple > expected:
                raise ValueError(
                    f"Testing version {testing} is already newer than "
                    f"{format_version(expected)}; refusing to publish an "
                    "out-of-order pre-release."
                )

        return format_version(expected), True

    # Stable release.
    if has_stable and stable_tuple[:3] == core_parts:
        # Re-running a release for an already published stable tag.
        return format_version(stable_tuple), False

    if has_stable and core_tuple <= stable_tuple:
        raise ValueError(
            f"Stable version {core} must be greater than the current stable "
            f"{format_version(stable_tuple)}."
        )

    build = 0
    testing = entry.get("TestingAssemblyVersion") if entry else None
    if testing:
        testing_tuple = parse_version(str(testing))
        if testing_tuple[:3] == core_parts:
            build = testing_tuple[3] + 1

    return format_version((*core_parts, build)), False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="Release tag, e.g. v0.2.0-pre.1")
    parser.add_argument(
        "--repo-json",
        type=Path,
        default=None,
        help="Current repo.json (optional, used to keep versions ordered)",
    )
    parser.add_argument(
        "--github-output",
        type=Path,
        default=None,
        help="Write tag/version/prerelease to this GitHub Actions output file",
    )
    args = parser.parse_args()

    try:
        entry = load_entry(args.repo_json)
        version, is_prerelease = resolve(args.tag, entry)
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    result = {
        "tag": args.tag,
        "version": version,
        "prerelease": "true" if is_prerelease else "false",
    }

    if args.github_output is not None:
        with args.github_output.open("a", encoding="utf-8") as handle:
            for key, value in result.items():
                handle.write(f"{key}={value}\n")

    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
