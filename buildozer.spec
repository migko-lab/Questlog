[app]
title = QuestLog
package.name = questlog
package.domain = com.migkolab
source.dir = .
source.include_exts = py,png,jpg,jpeg,json
version = 1.0

requirements = python3,kivy==2.4.0,openssl==1.1.1w

android.api = 33
android.minapi = 24
android.ndk_api = 24
android.archs = arm64-v8a,armeabi-v7a
android.build_tools_version = 37.0.0
android.skip_update = True
android.accept_sdk_license = True

p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
