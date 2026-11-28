#!/usr/bin/env python3
"""Update the Dalamud custom plugin repository entry for a release.

The entry is stored in ``repo.json`` on the ``plugin-repo`` branch. Stable
releases update ``AssemblyVersion`` and the install/update links; pre-releases
update ``TestingAssemblyVersion``, ``TestingDalamudApiLevel`` and the testing
link. All other fields are preserved.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

INTERNAL_NAME = "FreeChat.Dalamud"
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+\.\d+$")
CHANGELOG_LIMIT = 6000
MANIFEST_FIELDS = (
    "Author",
    "Name",
    "Punchline",
    "Description",
    "RepoUrl",
    "ApplicableVersion",
    "Tags",
)


def load_entries(path: Path) -> list[dict]:
    if not path.exists():
        return []

    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return []

    data = json.loads(raw)
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        raise ValueError(f"{path} must contain a JSON array")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--channel", choices=("stable", "testing"), required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--repo-json", type=Path, required=True)
    parser.add_argument("--template", type=Path, required=True)
    parser.add_argument("--repository", required=True, help="owner/repo")
    parser.add_argument("--changelog", type=Path, default=None)
    args = parser.parse_args()

    if VERSION_RE.match(args.version) is None:
        raise SystemExit(f"error: version must be numeric and 4-part: {args.version!r}")

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    internal_name = manifest.get("InternalName") or INTERNAL_NAME

    manifest_version = str(manifest.get("AssemblyVersion", ""))
    if manifest_version != args.version:
        raise SystemExit(
            "error: built manifest version "
            f"{manifest_version!r} does not match resolved version {args.version!r}"
        )

    api_level = manifest.get("DalamudApiLevel")
    if not isinstance(api_level, int):
        raise SystemExit("error: manifest is missing an integer DalamudApiLevel")

    entries = load_entries(args.repo_json)
    entry = next(
        (
            item
            for item in entries
            if isinstance(item, dict) and item.get("InternalName") == internal_name
        ),
        None,
    )
    if entry is None:
        entry = json.loads(args.template.read_text(encoding="utf-8"))
        entries.append(entry)

    for field in MANIFEST_FIELDS:
        if field in manifest and manifest[field] is not None:
            entry[field] = manifest[field]
    entry["InternalName"] = internal_name
    entry["DalamudApiLevel"] = api_level

    asset_name = f"FreeChat-{args.tag}.zip"
    asset_url = (
        f"https://github.com/{args.repository}/releases/download/"
        f"{args.tag}/{asset_name}"
    )

    stable_version = entry.get("AssemblyVersion")
    has_stable = (
        bool(stable_version)
        and str(stable_version) != "0.0.0.0"
        and entry.get("IsTestingExclusive") is not True
    )

    if args.channel == "testing":
        entry["TestingAssemblyVersion"] = args.version
        entry["TestingDalamudApiLevel"] = api_level
        entry["DownloadLinkTesting"] = asset_url
        if not has_stable:
            # Before the first stable release the plugin is testing-only.
            # Keep AssemblyVersion in sync so updates are delivered.
            entry["AssemblyVersion"] = args.version
            entry["IsTestingExclusive"] = True
            entry["DownloadLinkInstall"] = asset_url
            entry["DownloadLinkUpdate"] = asset_url
        else:
            entry["IsTestingExclusive"] = False
    else:
        entry["AssemblyVersion"] = args.version
        entry["DownloadLinkInstall"] = asset_url
        entry["DownloadLinkUpdate"] = asset_url
        entry["IsTestingExclusive"] = False

    if args.changelog is not None and args.changelog.exists():
        changelog = args.changelog.read_text(encoding="utf-8").strip()
        if changelog:
            if len(changelog) > CHANGELOG_LIMIT:
                changelog = changelog[:CHANGELOG_LIMIT].rstrip() + "\n..."
            entry["Changelog"] = changelog

    args.repo_json.parent.mkdir(parents=True, exist_ok=True)
    args.repo_json.write_text(
        json.dumps(entries, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(
        json.dumps(
            {
                "channel": args.channel,
                "version": args.version,
                "tag": args.tag,
                "entries": len(entries),
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
