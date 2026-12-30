[app]
title = PROMO CHECKER
package.name = promochecker
package.domain = org.whitefrosty
source.dir = .
source.include_exts = py,png,jpg,json,txt
version = 1.0.0

requirements = hostpython3==3.11.9,python3==3.11.9,kivy==2.2.1,requests,urllib3,idna,certifi,cython==0.29.36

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
