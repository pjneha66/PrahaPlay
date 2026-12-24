package com.teamflocks.flockplay

internal actual suspend fun pictureSlice(path: String, top: Int, bottom: Int, most: Int): ByteArray? = pageJpegSkia(path, top, bottom, most)
