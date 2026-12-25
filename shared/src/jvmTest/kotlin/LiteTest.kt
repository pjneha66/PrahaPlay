package com.teamflocks.flockplay

import kotlin.test.*

/** PrahaPlay TV ([Lite]): only films, anime and shorts shown, the person's choices untouched, its own APK. */
class LiteTest {
    @AfterTest fun off() { Lite.on = false }

    @Test fun showsOnlyVideosLeavingChoicesAsTheyAre() {
        val p = Prefs(media = Media.Manga, hiddenMedia = setOf(Media.Shorts))
        Lite.on = true
        assertEquals(listOf(Media.Films, Media.Anime), p.mediaShown())
        assertEquals(Media.Films, p.mediaNow)
        assertTrue(mediaChoices().none { it == Media.Manga || it == Media.Novels || it == Media.Music })
        // Nothing the person chose is changed, so nothing is synced away from the phones.
        assertEquals(Media.Manga, p.media); assertEquals(setOf(Media.Shorts), p.hiddenMedia)
        Lite.on = false
        assertTrue(Media.Manga in p.mediaShown())
    }

    @Test fun noMusicOrBrowserTab() {
        val p = Prefs(categories = false)
        assertTrue(Tab.Music in p.tabs(false))
        Lite.on = true
        assertTrue(Tab.Music !in p.tabs(false)); assertTrue(Tab.Browser !in p.tabs(false))
    }

    @Test fun eachAppTakesItsOwnApk() {
        val names = listOf("prahaplay-android-arm64-v8a-v1.5.0.apk", "prahaplay-android-armeabi-v7a-v1.5.0.apk",
            "prahaplay-android-tv-64bit-v1.5.0.apk", "prahaplay-android-tv-32bit-v1.5.0.apk", "PrahaPlay-1.5.0-mac.dmg")
        assertEquals("prahaplay-android-tv-32bit-v1.5.0.apk", updateApk(names, wide = false, tv = true))
        assertEquals("prahaplay-android-tv-64bit-v1.5.0.apk", updateApk(names, wide = true, tv = true))
        assertEquals("prahaplay-android-armeabi-v7a-v1.5.0.apk", updateApk(names, wide = false, tv = false))
        assertEquals("prahaplay-android-arm64-v8a-v1.5.0.apk", updateApk(names, wide = true, tv = false))
        // Apps up to 1.4.1 take the first APK with their chip's word in it, whatever the order: never PrahaPlay TV's.
        for (chip in listOf("arm64-v8a", "armeabi-v7a")) assertEquals(listOf("prahaplay-android-$chip-v1.5.0.apk"), names.filter { chip in it })
        // A release from before PrahaPlay TV: the phones' app, as before.
        assertEquals("prahaplay-android-armeabi-v7a-v1.5.0.apk", updateApk(names.filter { "-tv-" !in it }, wide = false, tv = true))
    }
}
