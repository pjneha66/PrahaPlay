# PrahaPlay — notes for agents

PrahaPlay is a Team Flocks app: a 100% port of Streamlah 1.5.0 (GPL-3.0). Read [docs/PORT.md](docs/PORT.md) before touching branding,
package IDs or default servers, and [brand/README.md](brand/README.md) before touching any icon or logo.

## Map first

The code graph is in `graphify-out/graph.json` (built with graphify; `graphify-out/` is git-ignored, rebuild it with
`graphify update .`). Ask it before a broad search:

```sh
graphify query "how does the home screen pick sources?"
graphify explain "Store"
graphify callers "pickStream"
graphify def "PlayerScreen"
graphify path "ExtensionsScreen" "Engine"
```

If the graph is missing, build it with `graphify update .` after reading `.graphifyignore`.

## Where things live

| Area | Path |
|---|---|
| Shared app code (Compose Multiplatform) | `shared/src/commonMain/kotlin/` |
| Android-only code | `shared/src/androidMain/kotlin/`, `androidApp/src/main/kotlin/` |
| Desktop (JVM) code | `shared/src/jvmMain/kotlin/`, `desktopApp/src/main/kotlin/Main.kt` |
| iOS code | `shared/src/iosMain/kotlin/`, `iosApp/` |
| CloudStream extension engine (Android + JVM) | `engine-android/`, `engine-desktop/` |
| Manga/anime/novel plugin hosts | `engine-manga/`, `engine-manga-jvm/` |
| Version, repo and download URLs | `shared/src/commonMain/kotlin/AppVersion.kt` |
| Theme, palette and accent | `shared/src/commonMain/kotlin/Theme.kt`, `Playing.kt` (`Room`, `Accent`) |
| Brand generator (icons, logos, in-app logo) | `brand/make.py` → `Logo.kt`, Android res, iOS assets, desktop icons |
| Tests | `shared/src/commonTest`, `shared/src/jvmTest`, `shared/src/iosTest`, `engine-*/src/test` |
| Workers (sync, party, bot, get) | `sync/`, `party/`, `bot/`, `get/` (Node tests: `node --test <dir>/*.test.mjs`) |
| Brand & port docs | `brand/README.md`, `docs/PORT.md`, `docs/FEATURES.md` |

## Invariants to preserve

- **Package ID** is `com.teamflocks.prahaplay` (Android `applicationId`, iOS `CFBundleIdentifier`, Flatpak id; desktop bundle id
  `com.teamflocks.prahaplay.desktop`). It is PrahaPlay's own: `com.teamflocks.flockplay` belongs to the separate Team Flocks app
  FlockPlay, so never reuse it here. The Android `namespace` is `com.teamflocks.prahaplay.app` and must keep matching `PrahaPlayApp`.
  The internal Kotlin packages stay `com.teamflocks.flockplay.*` (the port's module namespace) — only the app identity is `prahaplay`.
- **Brand:** black `#07080A`, white `#FFFFFF`, cinematic red `#E8202E` (deep `#A80F1C` on light). `Accent.Red` is the default accent.
  Do not reintroduce the old lime/ivory palette.
- **Icons, logos and `Logo.kt` are generated.** Change `brand/make.py`, run `python3 brand/make.py` (needs Pillow), never edit the outputs.
- **Version is said once**: `APP_VERSION` in `AppVersion.kt`. `APP_REPO` is `pjneha66/PrahaPlay`.
- **TMDB is built in**: `builtInTmdb` in `shared/build.gradle.kts` fills `TrackerIds.tmdb` (same key FlockPlay ships) so Explore's films and
  shows work without a user key; `trackers.local.json` can override it. Keep it built in — do not make Explore depend on a user-entered key.
- **TV build**: `:androidApp:assembleTvRelease` makes PrahaPlay TV (gradle `tv` build type, `Platform.lite`, label PrahaPlay TV, same package id).
- **Nothing of any other Team Flocks app belongs here** (no Praha Stream code, names or links).
- **Sync and back up together:** when you add something a person keeps or chooses, add it to `Sync.kt` and `Backup.kt` and a case to
  `SyncTest`. Only per-device things (screen, network, downloads, player) stay out.
- **GPL-3.0:** keep `LICENSE`, `SOURCES.md` and the root notices intact; this is a derivative of Streamlah by Latrixz.
