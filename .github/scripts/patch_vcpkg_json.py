#!/usr/bin/env python3
"""Declare the vcpkg overlay triplets in vcpkg.json.

The fork is missing res/vcpkg-triplets, which upstream added in PR #14850
("Fix default Android API version mismatch between vcpkg and rest of build").
Without them vcpkg falls back to its own android triplets, whose default
Android API level does not match the API 21 the rest of this build uses, and
the installed tree does not land where scrap/build.rs looks for it -- the
Android job then fails with "vpx/vp8.h file not found".

The triplet files themselves are written by the workflow step that calls this
script; this only registers them in vcpkg.json.
"""
import json
import os

VCKG_JSON = os.environ.get("VCKG_JSON", "vcpkg.json")
TRIPLET_DIR = "./res/vcpkg-triplets"

with open(VCKG_JSON, encoding="utf-8") as f:
    cfg = json.load(f)

configuration = cfg.setdefault("vcpkg-configuration", {})
triplets = configuration.setdefault("overlay-triplets", [])
if TRIPLET_DIR not in triplets:
    triplets.append(TRIPLET_DIR)

with open(VCKG_JSON, "w", encoding="utf-8") as f:
    json.dump(cfg, f, indent=2, ensure_ascii=False)
    f.write("\n")

print("overlay-triplets:", configuration["overlay-triplets"])
