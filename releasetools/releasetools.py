#!/bin/env python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-FileCopyrightText: 2026 Langsdorff
# SPDX-License-Identifier: Apache-2.0
#

import common

# SM-A145FB needs the SEA overlays, the dtbo we flash only has the EUR ones
MODELS = ("SM-A145F", "SM-A145M")

# Stops non_ab_ota.py from patching boot, that aborts on a custom kernel
UPDATES_BOOT = True

# Set by the Updater app
FORCE_FLAG = "/cache/recovery/force_kernel_update"

def FullOTA_Assertions(info):
    OTA_Assertions(info)
    return

def IncrementalOTA_Assertions(info):
    OTA_Assertions(info)
    return

def FullOTA_InstallEnd(info):
    OTA_InstallEnd(info)
    return

def IncrementalOTA_InstallEnd(info):
    info.input_zip = info.target_zip
    AddImage(info, "dtbo.img", "/dev/block/by-name/dtbo")
    AddImage(info, "init_boot.img", "/dev/block/by-name/init_boot")
    for name in ("vbmeta", "vendor_boot", "boot"):
        AddImageUnlessCustom(info, name)
    info.script.AppendExtra('delete("%s");' % FORCE_FLAG)
    return

def OTA_Assertions(info):
    model = 'getprop("ro.boot.em.model")'
    cond = " || ".join('%s == "%s"' % (model, m) for m in MODELS)
    info.script.AppendExtra(
        '%s || abort("E3004: This package does not support your model; '
        'you have \\"" + %s + "\\".");' % (cond, model))
    return

def AddImage(info, basename, dest):
    data = info.input_zip.read("IMAGES/" + basename)
    common.ZipWriteStr(info.output_zip, basename, data)
    info.script.Print("Patching {} image unconditionally...".format(dest.split('/')[-1]))
    info.script.AppendExtra('package_extract_file("%s", "%s");' % (basename, dest))

def AddImageUnlessCustom(info, name):
    basename = name + ".img"
    dest = "/dev/block/by-name/" + name
    # Left behind when the write gets interrupted, the hash matches nothing then
    flag = "/cache/recovery/writing_" + name
    target, source = (
        '"EMMC:%s:%d:%s"' % (dest, len(data), common.sha1(data).hexdigest())
        for data in (z.read("IMAGES/" + basename) for z in (info.target_zip, info.source_zip)))
    info.script.AppendExtra(
        'if (read_file("%s") == "1" || read_file("%s") == "1" || '
        'patch_partition_check(%s, %s)) then' % (FORCE_FLAG, flag, target, source))
    info.script.AppendExtra('write_value("1", "%s");' % flag)
    AddImage(info, basename, dest)
    info.script.AppendExtra('delete("%s");\nelse' % flag)
    info.script.Print("Custom {} image found, keeping it...".format(name))
    info.script.AppendExtra('endif;')

def OTA_InstallEnd(info):
    AddImage(info, "dtbo.img", "/dev/block/by-name/dtbo")
    AddImage(info, "init_boot.img", "/dev/block/by-name/init_boot")
    AddImage(info, "vbmeta.img", "/dev/block/by-name/vbmeta")
    AddImage(info, "vendor_boot.img", "/dev/block/by-name/vendor_boot")
    return
