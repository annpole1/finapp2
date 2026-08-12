[app]

# (str) Title of your application
title = Финкомпас

# (str) Package name
package.name = finapp

# (str) Package domain (needs to be a real domain like org.myorg)
package.domain = org.diploma

# (str) Source code where the main.py lives
source.dir = .

# (list) Source files to include (globs)
source.include_exts = py,png,jpg,kv,atlas,ttf

# (str) Application versioning (method 1)
version = 0.1.0

# (str) Application versioning (method 2)
# version.filename = VERSION

# (list) Application requirements
requirements = python3,kivy==2.3.1,kivymd==1.2.0,requests,pygments

# (str) Custom source folders for requirements
# source.include_patterns =

# (str) Presplash of the application
presplash.filename = %(source.dir)s/presplash.png

# (str) Icon of the application
icon.filename = %(source.dir)s/icon.png

# (str) Supported orientation
orientation = portrait

# (bool) Indicate if the application should be fullscreen
fullscreen = 0

#
# Android specific
#

# (bool) Enable Android application to be started with service
# services =

# (int) Android API to use
android.api = 33

# (int) Minimum API version
android.minapi = 21

# (int) Android SDK version to use
android.sdk = 21

# (str) Android NDK version to use
android.ndk = 25b

# (bool) Use Android private storage
android.private_storage = True

# (list) Android permissions
android.permissions = INTERNET,ACCESS_NETWORK_STATE

# (list) Android architectures
android.archs = arm64-v8a,armeabi-v7a

# (str) Android entry point
android.entrypoint = main.py

# (str) Java runtime (openjdk8/openjdk11)
java.runtime = openjdk17

#
# iOS specific
#

# (str) Minimum iOS version
# ios.min_ios_version = 11

# (str) iOS deployment target
# ios.deployment_target = 12.0
