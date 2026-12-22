#!/usr/bin/env python3
# Copyright (c) 2026 The QtDMM developers
# SPDX-License-Identifier: GPL-3.0-or-later
"""Puts the newest QtDMM release into Casks/qtdmm.rb.

Reads latest.json, which QtDMM's Pages workflow writes for every published
release, and changes version and sha256 of the cask when the release is newer.
Prints the new version, or nothing when the cask is up to date.

    tools/update_cask.py [--feed URL-or-file] [--cask FILE]
"""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

FEED = "https://qtdmm.github.io/QtDMM/latest.json"
CASK = Path(__file__).resolve().parent.parent / "Casks" / "qtdmm.rb"
# the feed ends up in Ruby code: nothing but these forms gets in
VERSION = re.compile(r"[0-9]{2}\.[0-9]{1,3}(\.[0-9]{1,3})?")
SHA256 = re.compile(r"[0-9a-f]{64}")


def read_feed(source):
    if re.match(r"https?://", source):
        with urllib.request.urlopen(source, timeout=30) as answer:
            return json.load(answer)
    return json.loads(Path(source).read_text(encoding="utf-8"))


def number(version):
    return tuple(int(n) for n in version.split("."))


def update(text, feed):
    """The cask's text for the feed's stable release and its version;
    None as version when the cask has it already."""
    stable = feed["stable"]
    version = stable["version"]
    if not VERSION.fullmatch(version):
        raise ValueError(f"not a release version: {version!r}")
    current = re.search(r'^  version "([^"]+)"$', text, re.M)
    if not current:
        raise ValueError("no version line in the cask")
    if number(version) <= number(current[1]):
        return text, None
    dmg = stable["files"].get("macos")
    if not dmg:
        raise ValueError(f"release {version} has no macOS .dmg")
    expected = f"https://github.com/qtdmm/QtDMM/releases/download/{version}/QtDMM-{version}-macos.dmg"
    if dmg["url"] != expected:
        raise ValueError(f"the .dmg is not where the cask looks: {dmg['url']!r}")
    if not SHA256.fullmatch(dmg["sha256"]):
        raise ValueError(f"not a SHA256: {dmg['sha256']!r}")
    text, versions = re.subn(r'^  version "[^"]+"$', f'  version "{version}"', text, flags=re.M)
    text, sums = re.subn(r'^  sha256 "[^"]+"$', f'  sha256 "{dmg["sha256"]}"', text, flags=re.M)
    if (versions, sums) != (1, 1):
        raise ValueError("version and sha256 have to be in the cask once each")
    return text, version


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--feed", default=FEED)
    parser.add_argument("--cask", type=Path, default=CASK)
    args = parser.parse_args()
    try:
        text, version = update(args.cask.read_text(encoding="utf-8"), read_feed(args.feed))
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"update_cask: {type(error).__name__}: {error}")
    if version:
        args.cask.write_text(text, encoding="utf-8")
        print(version)


if __name__ == "__main__":
    main()
