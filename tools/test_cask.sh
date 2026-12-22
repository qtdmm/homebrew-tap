#!/bin/bash
# Copyright (c) 2026 The QtDMM developers
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Checks and installs the cask as committed in this repository. For the CI's
# macOS runner: it installs QtDMM, starts it and removes it again.
set -euo pipefail

if [ "${CI:-}" != true ]; then
  echo "test_cask.sh installs and removes QtDMM; it is meant for the CI" >&2
  exit 1
fi
repo=$(cd "$(dirname "$0")/.." && pwd)
cask=qtdmm/tap/qtdmm

brew update --quiet
brew --version
brew tap qtdmm/tap "file://$repo"
brew trust qtdmm/tap
# the cask only: Homebrew's own shell style is not ours
brew style --cask "$cask"
brew audit --cask --strict "$cask"

# every program of the disk image has to be in the cask
brew fetch --cask "$cask"
mount=$(mktemp -d)
hdiutil attach -nobrowse -readonly -mountpoint "$mount" "$(brew --cache --cask "$cask")"
missing=0
for app in "$mount"/*.app; do
  name=$(basename "$app")
  grep -qF "  app \"$name\"" "$repo/Casks/qtdmm.rb" || { echo "::error::$name is in the .dmg but not in the cask"; missing=1; }
done
hdiutil detach "$mount"
[ $missing -eq 0 ]

brew install --cask "$cask"
# what QtDMM can tell a Homebrew installation by
ls -la "$(brew --prefix)/Caskroom/qtdmm" "$(brew --prefix)"/Caskroom/qtdmm/*
want=$(sed -n 's/^  version "\(.*\)"$/\1/p' "$repo/Casks/qtdmm.rb")
# nobody is there to click "Open Anyway"
xattr -dr com.apple.quarantine /Applications/QtDMM.app
got=$(/Applications/QtDMM.app/Contents/MacOS/qtdmm --version)
echo "$got"
case "$got" in *"$want"*) ;; *) echo "::error::expected version $want"; exit 1 ;; esac
brew uninstall --cask "$cask"
[ ! -e /Applications/QtDMM.app ]
