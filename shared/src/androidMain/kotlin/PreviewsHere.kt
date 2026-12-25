package com.teamflocks.flockplay

import androidx.compose.runtime.*

/** Not where memory is short (a small TV, an old phone): a second stream beside the video could make it stop. Told as the app starts. */
internal var previewsFit by mutableStateOf(false)
actual val previewsHere: Boolean get() = previewsFit
