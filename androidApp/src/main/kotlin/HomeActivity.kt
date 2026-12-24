package com.teamflocks.flockplay.app

import android.os.Bundle
import com.teamflocks.flockplay.AndroidCrashes
import com.teamflocks.flockplay.Shared
import com.teamflocks.flockplay.StartTrouble
import com.teamflocks.flockplay.showPrahaPlay

/**
 * The app's one screen. Its launcher entries are activity-aliases (AndroidManifest.xml): Classic's keeps the name this had, .AppActivity,
 * so a home screen's icon from before still opens it; the others carry the icons chosen in Settings (AndroidPlatform.iconOnLeaving).
 */
class HomeActivity : com.lagradost.cloudstream3.MainActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        // Marked before anything else starts (CloudStream's part too): a run that ends on its way up is told at the next.
        val failed = AndroidCrashes.opening(this)
        super.onCreate(savedInstanceState)
        AndroidCrashes.step("screen")
        // Its first picture: how far a start that fails came (AndroidCrashes.step).
        window.decorView.viewTreeObserver.addOnDrawListener(object : android.view.ViewTreeObserver.OnDrawListener {
            var drawn = 0
            override fun onDraw() { if (drawn++ == 1) AndroidCrashes.step("drawn") }
        })
        val open = { AndroidCrashes.step("opening"); showPrahaPlay(); offer(intent) }
        if (!StartTrouble.showIfFailed(this, failed, open)) open()
    }
    // Up and seen a while, or left as usual: it started.
    private val seen = Runnable { AndroidCrashes.settled(this) }
    override fun onResume() { super.onResume(); AndroidCrashes.step("shown"); window.decorView.postDelayed(seen, 15_000) }
    override fun onPause() { window.decorView.removeCallbacks(seen); super.onPause() }
    override fun onStart() { super.onStart(); AndroidCrashes.back(this) }
    override fun onStop() { AndroidCrashes.left(this); if (!isChangingConfigurations) Shared.leaving(); super.onStop() }
    override fun onNewIntent(intent: android.content.Intent) { super.onNewIntent(intent); offer(intent) }
    override fun onWindowFocusChanged(hasFocus: Boolean) { super.onWindowFocusChanged(hasFocus); if (hasFocus) Shared.settleBars() }
    override fun dispatchKeyEvent(event: android.view.KeyEvent): Boolean { Shared.key(event); return super.dispatchKeyEvent(event) }
    override fun dispatchTouchEvent(ev: android.view.MotionEvent): Boolean { Shared.touched(ev); return super.dispatchTouchEvent(ev) }
    private fun offer(intent: android.content.Intent?) {
        intent?.data?.let { Shared.offer(it.toString(), intent.type) }; intent?.data = null
        // A notification of something new: its title's page.
        intent?.getStringExtra("com.teamflocks.flockplay.open")?.let { Shared.openTitle(it); intent.removeExtra("com.teamflocks.flockplay.open") }
        // The home screen's widgets: a title of Continue's goes on where it was left; Music's opens Music.
        intent?.getStringExtra(com.teamflocks.flockplay.HomeWidgets.RESUME)?.let { Shared.resumeTitle(it); intent.removeExtra(com.teamflocks.flockplay.HomeWidgets.RESUME) }
        if (intent?.getBooleanExtra(com.teamflocks.flockplay.HomeWidgets.MUSIC, false) == true) { Shared.openMusic(); intent.removeExtra(com.teamflocks.flockplay.HomeWidgets.MUSIC) }
    }
    override fun onDestroy() { if (isFinishing) Shared.attach(null); super.onDestroy() }
}
