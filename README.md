# Homebrew tap for QtDMM

[QtDMM](https://qtdmm.de/) reads, plots and logs digital multimeters. This is
its own tap for [Homebrew](https://brew.sh/) on macOS 13 or newer, Apple
Silicon and Intel.

Install:

```bash
brew install --cask qtdmm/tap/qtdmm
```

Update:

```bash
brew upgrade --cask qtdmm/tap/qtdmm
```

QtDMM is not signed with an Apple developer certificate. macOS blocks the first
start, also after an update: open *System Settings → Privacy & Security*, scroll
down to the message about QtDMM and click **Open Anyway**.

## For maintainers

- A published QtDMM release comes into the cask by the workflow *Update*, once a
  day or with *Actions → Update → Run workflow*. It installs the new version on a
  Mac runner before it pushes. Release candidates are left out.
- When the `.dmg` holds a new program, the test stops until `Casks/qtdmm.rb` has
  an `app` line for it.

Problems with QtDMM itself: [qtdmm/QtDMM](https://github.com/qtdmm/QtDMM/issues).
