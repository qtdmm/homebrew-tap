#!/usr/bin/env python3
# Copyright (c) 2026 The QtDMM developers
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests of update_cask.update(): python3 tools/test_update_cask.py"""
import unittest

from update_cask import CASK, update

URL = "https://github.com/qtdmm/QtDMM/releases/download/{0}/QtDMM-{0}-macos.dmg"
OLD = 'cask "qtdmm" do\n  version "26.4.1"\n  sha256 "' + "a" * 64 + '"\nend\n'


def feed(version, sha256="b" * 64, url=None):
    return {"stable": {"version": version,
                       "files": {"macos": {"url": url or URL.format(version), "sha256": sha256}}}}


class UpdateCask(unittest.TestCase):
    def test_newer(self):
        text, version = update(OLD, feed("27.1"))
        self.assertEqual(version, "27.1")
        self.assertEqual(text, OLD.replace("26.4.1", "27.1").replace("a" * 64, "b" * 64))

    def test_real_cask(self):
        text, version = update(CASK.read_text(encoding="utf-8"), feed("99.1"))
        self.assertEqual(version, "99.1")
        self.assertIn('  version "99.1"\n  sha256 "' + "b" * 64 + '"\n', text)

    def test_same_or_older(self):
        for version in ("26.4.1", "26.4", "25.12"):
            self.assertEqual(update(OLD, feed(version)), (OLD, None))

    def test_numbers_not_text(self):
        self.assertEqual(update(OLD, feed("26.10"))[1], "26.10")

    def test_refused(self):
        for bad in (feed("27.1-rc1"), feed('27.1"\n  system "x'), feed("27.1\n"), feed("27.1", "b" * 63),
                    feed("27.1", 'b"#{x}'), feed("27.1", url="https://example.org/QtDMM-27.1-macos.dmg")):
            with self.assertRaises(ValueError):
                update(OLD, bad)

    def test_no_dmg(self):
        with self.assertRaises(ValueError):
            update(OLD, {"stable": {"version": "27.1", "files": {}}})


if __name__ == "__main__":
    unittest.main()
