# PrahaPlay brand

**PrahaPlay** — *Your World. Just Press Play.* A **Team Flocks** app.

Black, white and cinematic red. The mark is a cinematic-red play triangle beside a strip of four white film perforations: a film run into a play button, in a 1024 box (mark bounds x 150…900, y 150…874).

| Colour | Hex | Use |
|---|---|---|
| Cinematic red | `#E8202E` | the play triangle, accent on dark, the "Play" of the name |
| Deep red | `#A80F1C` | the accent on light backgrounds |
| White | `#FFFFFF` | the perforations, text on dark, the "Praha" of the name |
| Top black | `#15161A` | the icon tile's top |
| Base black | `#07080A` | the icon tile's bottom, the app's dark ground |

The name is set in Bricolage Grotesque (`display_bold.ttf`); `make.py` reads its outlines straight from the app's font, so no font tool is needed.

Everything here, the Android icons and TV banner, the iOS and desktop icon sets, `shared/src/commonMain/kotlin/Logo.kt` (the in-app logo and mark) and `desktopApp/icons` come from `make.py`: change it, run it (`python3 brand/make.py`, needs Pillow), don't edit the outputs.
