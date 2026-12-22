#!/usr/bin/env python3
"""Patch build.rs so the Android build links getifaddrs()/freeifaddrs().

bionic only exports those two functions from API 24, but the jniLibs are built
against the API 21 sysroot (flutter/ndk_arm64.sh, flutter/ndk_arm.sh) and
webrtc-util calls them whenever WebRTC gathers ICE candidates. Without the
shim the Android link fails on undefined symbols.

Upstream carries this in src/platform/android_ifaddrs.c plus a call in
build.rs; this fork predates it, so the workflow downloads the C file and this
script adds the matching Rust side. The edit is idempotent.
"""
import os
import sys

BUILD_RS = os.environ.get("BUILD_RS", "build.rs")

SHIM_FN = """// bionic only exports getifaddrs()/freeifaddrs() from API 24, while the jniLibs
// are built against the API 21 sysroot (flutter/ndk_*.sh). webrtc-util calls
// them, so without this the android link fails on undefined symbols.
fn build_android_ifaddrs() {
    let file = "src/platform/android_ifaddrs.c";
    cc::Build::new().file(file).compile("android_ifaddrs");
    println!("cargo:rerun-if-changed={}", file);
}"""

ANCHOR_FN = "fn install_android_deps() {"

MACOS_BLOCK = """    if target_os == "macos" {
        #[cfg(target_os = "macos")]
        build_mac();"""

ANDROID_BLOCK = """    if target_os == "android" {
        build_android_ifaddrs();
    }
    if target_os == "macos" {
        #[cfg(target_os = "macos")]
        build_mac();"""

with open(BUILD_RS, encoding="utf-8") as f:
    src = f.read()

if "android_ifaddrs" in src:
    print("build.rs already carries the android_ifaddrs shim")
    sys.exit(0)

if ANCHOR_FN not in src:
    sys.exit("error: could not find %r in %s" % (ANCHOR_FN, BUILD_RS))

src = src.replace(ANCHOR_FN, SHIM_FN + "\n\n" + ANCHOR_FN, 1)

if MACOS_BLOCK not in src:
    sys.exit("error: could not find the macOS block in %s" % BUILD_RS)

src = src.replace(MACOS_BLOCK, ANDROID_BLOCK, 1)

with open(BUILD_RS, "w", encoding="utf-8") as f:
    f.write(src)

print("build.rs patched with android_ifaddrs")
