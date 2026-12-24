package com.teamflocks.flockplay

import androidx.compose.ui.platform.ClipEntry

@OptIn(androidx.compose.ui.ExperimentalComposeUiApi::class)
internal actual suspend fun ClipEntry.plainText(): String? = getPlainText()
internal actual fun commandKey() = "⌘"
