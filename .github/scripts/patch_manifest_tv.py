#!/usr/bin/env python3
"""Make the Android manifest work on an Android TV.

Two changes:

1. Declare android.software.leanback and mark android.hardware.touchscreen as
   not required. A TV has no touchscreen, and an app that requires one is
   treated as incompatible with the device.
2. Add the LEANBACK_LAUNCHER category to MainActivity, so the TV launcher
   lists the app and it can be started from the home screen.

The edits are idempotent.
"""
import os
import re
import sys

MANIFEST = os.environ.get(
    "MANIFEST", "flutter/android/app/src/main/AndroidManifest.xml"
)

FEATURES = (
    '    <uses-feature android:name="android.software.leanback" android:required="false" />\n'
    '    <uses-feature android:name="android.hardware.touchscreen" android:required="false" />\n'
)

LAUNCHER_CATEGORY = '<category android:name="android.intent.category.LAUNCHER" />'

LEANBACK_CATEGORY = (
    '<category android:name="android.intent.category.LEANBACK_LAUNCHER" />'
)

if not os.path.exists(MANIFEST):
    sys.exit("error: manifest not found: %s" % MANIFEST)

with open(MANIFEST, encoding="utf-8") as f:
    src = f.read()

if "android.software.leanback" not in src:
    # Insert the uses-feature lines ahead of the first uses-permission.
    new_src, count = re.subn(
        r"(\n\s*<uses-permission)", "\n" + FEATURES + r"\1", src, count=1
    )
    if count == 0:
        sys.exit("error: no <uses-permission> found in %s" % MANIFEST)
    src = new_src
    print("added leanback/touchscreen uses-feature")
else:
    print("uses-feature already present")

if "LEANBACK_LAUNCHER" not in src:
    if LAUNCHER_CATEGORY not in src:
        sys.exit("error: LAUNCHER category not found in %s" % MANIFEST)
    src = src.replace(
        LAUNCHER_CATEGORY,
        LAUNCHER_CATEGORY + "\n                " + LEANBACK_CATEGORY,
        1,
    )
    print("added LEANBACK_LAUNCHER category")
else:
    print("LEANBACK_LAUNCHER already present")

with open(MANIFEST, "w", encoding="utf-8") as f:
    f.write(src)

print("manifest patched for Android TV")
