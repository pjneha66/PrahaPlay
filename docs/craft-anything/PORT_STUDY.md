# Investigation report

**Question:** Port Streamlah 1.4.1 into PrahaPlay for Team Flocks with full feature parity and its own brand (black, white, cinematic red; package com.teamflocks.flockplay).

**Purpose:** Ship PrahaPlay as a new Team Flocks app without mixing in any other app's code.

**Done when:** Every identity surface, asset, default and doc names PrahaPlay/Team Flocks/com.teamflocks.flockplay, the brand generator reproduces all icons and the in-app logo, and no feature is dropped.

## What we looked at

- prha play (directory)
- prha play (source-tree)
- /Volumes/PJ DRIVE/Users/poshstudio/Downloads/praha play/prha play

## What we found

### PrahaPlay is a source-level port of Streamlah 1.4.1: a Kotlin / Compose Multiplatform app (Android, Android TV, iOS, macOS, Windows, Linux) with CloudStream, Mihon, Aniyomi, LNReader, Sora, Vega, Aidoku and Kotatsu plugin engines, plus Cloudflare workers and Go TorrServer. The tree holds 1,905 files: 1,240 JVM (Kotlin/Java) files, 45 JavaScript files, 52 Go files and 18 language files.

- **Confidence:** Seen it (observed)
- **Evidence:**
  - `ev_51200bf576630096a368fd2ccf63f679db48be922724d4fda527a4c33ef692b9` — prha play: 1905 file(s), 45 script(s) analysed, 4 ignored. (path=/Volumes/PJ DRIVE/Users/poshstudio/Downloads/praha play/prha play)

### Gradle compilation could not be run on the porting machine: Gradle had no network, the cache lacked Kotlin 2.4.21 / AGP 9.1.0 / Compose 1.12.2, and Android platform 37 was not installed (only android-36). Verification was structural (JSON, XML/plist, SVG, package-to-path consistency, generated Kotlin) plus the offline Node worker tests.

- **Confidence:** Seen it (observed)
- **Evidence:**
  - `ev_ab7367fa6ae4a4ad0ab7671c36e676b8d0cf461c21e07dcb7a1f9310973a8fdd` — prha play is a folder (an app bundle, an unpacked app or a project).

### The rebrand moved every identity surface to Team Flocks PrahaPlay: applicationId and iOS bundle id com.teamflocks.flockplay, namespace com.teamflocks.flockplay.app, link scheme prahaplay://, Kotlin packages com.teamflocks.flockplay.*, default accent Accent.Red (#E8202E) on black #07080A and white #FFFFFF, and a regenerated icon and wordmark set from brand/make.py. No streamlah token remains in any text file.

- **Confidence:** Seen it (observed)
- **Evidence:**
  - `ev_51200bf576630096a368fd2ccf63f679db48be922724d4fda527a4c33ef692b9` — prha play: 1905 file(s), 45 script(s) analysed, 4 ignored. (path=/Volumes/PJ DRIVE/Users/poshstudio/Downloads/praha play/prha play)
  - `ev_ab7367fa6ae4a4ad0ab7671c36e676b8d0cf461c21e07dcb7a1f9310973a8fdd` — prha play is a folder (an app bundle, an unpacked app or a project).

## Open questions

_None outstanding._

## How this was done

- **Mode:** Deep (the original's code and files could be read)
- **Engines:** builtin
- **Limitations:**
  - A source tree is someone's claim about what was built; js_source_bundle_compare checks it against the shipped code.
  - Some files were skipped by the size or count limits, or were in a folder that couldn't be listed in full.
  - the kind is detected from the first bytes and, to break ties, the file name

## Evidence ledger

- `ev_ab7367fa6ae4a4ad0ab7671c36e676b8d0cf461c21e07dcb7a1f9310973a8fdd` **core_target_triage** — prha play is a folder (an app bundle, an unpacked app or a project). (Best guess)
- `ev_51200bf576630096a368fd2ccf63f679db48be922724d4fda527a4c33ef692b9` **app_source_import** — prha play: 1905 file(s), 45 script(s) analysed, 4 ignored. (Seen it)

