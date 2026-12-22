# Copyright (c) 2026 The QtDMM developers
# SPDX-License-Identifier: GPL-3.0-or-later

# version and sha256 are kept up to date by tools/update_cask.py
cask "qtdmm" do
  version "26.4.1"
  sha256 "0d431cc92382157bb14ccca97445b8569d1faa104769e84dfeb51030e5ebf8c3"

  url "https://github.com/qtdmm/QtDMM/releases/download/#{version}/QtDMM-#{version}-macos.dmg",
      verified: "github.com/qtdmm/QtDMM/"
  name "QtDMM"
  desc "Readout, plotting and logging for digital multimeters"
  homepage "https://qtdmm.de/"

  livecheck do
    url "https://qtdmm.github.io/QtDMM/latest.json"
    strategy :json do |json|
      json.dig("stable", "version")
    end
  end

  depends_on macos: :ventura

  app "QtDMM.app"

  # own scripts and device descriptions beside the settings are left alone
  zap trash: [
    "~/Library/Caches/QtDMM",
    "~/Library/Preferences/com.qtdmm.QtDMM.plist",
    "~/Library/Saved Application State/org.qtdmm.qtdmm.savedState",
  ]

  caveats <<~EOS
    QtDMM is not signed with an Apple developer certificate, so macOS blocks
    its first start, also after an upgrade. To allow it, open
      System Settings > Privacy & Security
    scroll down to the message about QtDMM and click "Open Anyway".

    More: https://qtdmm.de/docs/
  EOS
end
