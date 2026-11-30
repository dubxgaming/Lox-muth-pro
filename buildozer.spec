[app]
title = LUXE MATH PRO
package.name = luxemathpro
package.domain = org.luxemath
source.dir = .
source.include_exts = py,kv,ttf,png,jpg,txt,md
version = 0.1.0
requirements = python3,kivy,sympy
orientation = portrait
fullscreen = 0
android.archs = arm64-v8a, armeabi-v7a
android.api = 35
android.minapi = 23
android.ndk = 27c
android.accept_sdk_license = True
android.permissions =
android.private_storage = True
android.presplash_color = #0b0b0d
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
