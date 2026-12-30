[app]
title = PROMO CHECKER
package.name = promochecker
package.domain = org.whitefrosty
source.dir = .
source.include_exts = py,png,jpg,json,txt
version = 1.0.0

requirements = python3==3.11.5,kivy==2.3.0,requests,urllib3,chardet,idna,certifi

orientation = portrait
fullscreen = 0
android.permission.INTERNET = True
android.permission.ACCESS_NETWORK_STATE = True
android.permission.WAKE_LOCK = True

android.api = 34
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
android.sdk_path = /home/runner/android-sdk
android.skip_update = False
p4a.fork = https://github.com/kivy/python-for-android
p4a.branch = develop
