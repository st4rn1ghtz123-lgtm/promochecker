[app]
title = PROMO CHECKER
package.name = promochecker
package.domain = org.whitefrosty
source.dir = .
source.include_exts = py,png,jpg,json,txt
version = 1.0.0

requirements = python3,kivy,requests

orientation = portrait
fullscreen = 0
android.permission.INTERNET = True

android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
