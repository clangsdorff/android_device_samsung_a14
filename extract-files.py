#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-FileCopyrightText: 2026 Langsdorff
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/samsung/s5e3830-common',
    'hardware/samsung',
    'hardware/samsung_slsi-linaro/exynos',
    'hardware/samsung_slsi-linaro/graphics',
]

blob_fixups: blob_fixups_user_type = {
    'vendor/lib/hw/audio.primary.s5e3830.so': blob_fixup()
        .replace_needed('libaudioroute.so', 'libaudioroute_sec.so')
        .replace_needed('libtinyalsa.so', 'libtinyalsa_sec.so'),
    'vendor/lib/libaboxdump.so': blob_fixup()
        .replace_needed('libaudioroute.so', 'libaudioroute_sec.so')
        .replace_needed('libtinyalsa.so', 'libtinyalsa_sec.so'),
    'vendor/lib/libalsautils_sec.so': blob_fixup()
        .replace_needed('libtinyalsa.so', 'libtinyalsa_sec.so'),
    'vendor/lib/lib_SoundAlive_play_plus_ver400.so': blob_fixup()
        .add_needed('liblog.so'),
    'vendor/lib/libaudioparamupdate.so': blob_fixup()
        .replace_needed('libaudioroute.so', 'libaudioroute_sec.so')
        .replace_needed('libtinyalsa.so', 'libtinyalsa_sec.so'),
    'vendor/lib/libaudioproxy.so': blob_fixup()
        .replace_needed('libalsautils.so', 'libalsautils_sec.so')
        .replace_needed('libaudioroute.so', 'libaudioroute_sec.so')
        .replace_needed('libtinyalsa.so', 'libtinyalsa_sec.so'),
    'vendor/lib/libaudioroute_sec.so': blob_fixup()
        .replace_needed('libtinyalsa.so', 'libtinyalsa_sec.so'),
    'vendor/lib/libsensorlistener.so': blob_fixup()
        .replace_needed('libsensorndkbridge.so', 'libsensorndkbridge_sec.so'),
    'vendor/lib64/libcodec2_soft_ac4dec.so': blob_fixup()
        .replace_needed('libcodec2_soft_common.so', 'libcodec2_soft_common_sec.so'),
    'vendor/lib64/libcodec2_soft_eac3dec.so': blob_fixup()
        .replace_needed('libcodec2_soft_common.so', 'libcodec2_soft_common_sec.so'),
    'vendor/lib/soundfx/libaudioeffectoffload.so': blob_fixup()
        .replace_needed('libtinyalsa.so', 'libtinyalsa_sec.so'),
    'vendor/lib64/libalsautils_sec.so': blob_fixup()
        .replace_needed('libtinyalsa.so', 'libtinyalsa_sec.so'),
    'vendor/lib64/libsensorlistener.so': blob_fixup()
        .replace_needed('libsensorndkbridge.so', 'libsensorndkbridge_sec.so'),
    'vendor/lib64/soundfx/libaudioeffectoffload.so': blob_fixup()
        .replace_needed('libtinyalsa.so', 'libtinyalsa_sec.so'),
    'vendor/lib64/unihal_android.so': blob_fixup()
        .replace_needed('libsensorndkbridge.so', 'libsensorndkbridge_sec.so'),
    ('vendor/lib/libsensorndkbridge_sec.so', 'vendor/lib64/libsensorndkbridge_sec.so'): blob_fixup()
        .replace_needed('android.hardware.sensors-V2-ndk.so', 'android.hardware.sensors-V3-ndk.so'),
    'vendor/etc/init/android.hardware.security.keymint-service.samsung.rc': blob_fixup()
        .regex_replace('(?m)keymint-service$', 'keymint-service.samsung'),
    # drop back mic so camcorder falls back to builtin mic and uses camcorder-dualmic
    'vendor/etc/audio_policy_configuration.xml': blob_fixup()
        .regex_replace('(?m)^[ \t]*<item>Built-In Back Mic</item>\n', '')
        .regex_replace('(?m)^[ \t]*<devicePort tagName="Built-In Back Mic"[\\s\\S]*?</devicePort>\n', '')
        .regex_replace(',Built-In Back Mic', ''),
    # route call txse output to ap capture for generic-ims and keep oem txse enabled during calls
    'vendor/etc/mixer_paths.xml': blob_fixup()
        .regex_replace(
            '(<ctl name="ABOX MCD_LBEFF_A" value="None" />)',
            '\\1\n\t<ctl name="ABOX OEM PROCESS" value="1" />',
        )
        .regex_replace(
            '(<path name="route-txse-to-vpcmindai3" />\n\t\t)<path name="route-wdma4-to-vpcmindai0" />',
            '\\1<path name="route-txse-chmatcher-to-vpcmindai0" />',
        )
        .regex_replace(
            '(<ctl name="ABOX OEM NXP Mode" value="1" />)',
            '\\1\n\t\t<ctl name="ABOX OEM PROCESS" value="0" />',
        ),
    # the camera hal never restores emstune if it dies with a session open
    'vendor/etc/init/vendor.samsung.hardware.camera.provider-service_64.rc': blob_fixup()
        .regex_replace('(?m)^(    task_profiles .*)$', '\\1\n    onrestart write /sys/devices/platform/ems/emstune/req_mode 0'),
    # drop the error level log for every netlink message
    'vendor/lib64/libsec-ril.so': blob_fixup()
        .binary_regex_replace(b'\xe3\x03\x14\xaa\xe4\x03\x15\xaa\xc2\x40\x04\x94\x61\x0b\x40\x79', b'\xe3\x03\x14\xaa\xe4\x03\x15\xaa\x1f\x20\x03\xd5\x61\x0b\x40\x79'),
    # skip the verify callback logging that reads the X509 struct layout directly
    'vendor/bin/hw/gpsd': blob_fixup()
        .binary_regex_replace(b'\x88\x02\x40\xf9\x76\x03\x40\xf9\x00\x01\x40\xf9', b'\x2b\x00\x00\x14\x76\x03\x40\xf9\x00\x01\x40\xf9'),
    (
        'vendor/lib/libExynosC2H263Dec.so', 'vendor/lib/libExynosC2H263Enc.so',
        'vendor/lib/libExynosC2H264Dec.so', 'vendor/lib/libExynosC2H264Enc.so',
        'vendor/lib/libExynosC2HevcDec.so', 'vendor/lib/libExynosC2HevcEnc.so',
        'vendor/lib/libExynosC2Mpeg4Dec.so', 'vendor/lib/libExynosC2Mpeg4Enc.so',
        'vendor/lib/libExynosC2Vp8Dec.so', 'vendor/lib/libExynosC2Vp8Enc.so',
        'vendor/lib64/libExynosC2H263Dec.so', 'vendor/lib64/libExynosC2H263Enc.so',
        'vendor/lib64/libExynosC2H264Dec.so', 'vendor/lib64/libExynosC2H264Enc.so',
        'vendor/lib64/libExynosC2HevcDec.so', 'vendor/lib64/libExynosC2HevcEnc.so',
        'vendor/lib64/libExynosC2Mpeg4Dec.so', 'vendor/lib64/libExynosC2Mpeg4Enc.so',
        'vendor/lib64/libExynosC2Vp8Dec.so', 'vendor/lib64/libExynosC2Vp8Enc.so',
    ): blob_fixup()
        .replace_needed('libexynosv4l2.so', 'libexynosv4l2_sec.so')
        .add_needed('libexynosgraphicbuffer_shim.so'),
    ('vendor/lib/libexynosv4l2_sec.so', 'vendor/lib64/libexynosv4l2_sec.so', 'vendor/lib64/libexynoscamera_tdnr_plugin.so'): blob_fixup()
        .replace_needed('libexynosutils.so', 'libexynosutils_sec.so'),
    'vendor/lib64/libcsc_sec.so': blob_fixup()
        .replace_needed('libexynosscaler.so', 'libexynosscaler_sec.so'),
    'vendor/lib64/libexynoscamera3.so': blob_fixup()
        .replace_needed('libcsc.so', 'libcsc_sec.so')
        .replace_needed('libexynosutils.so', 'libexynosutils_sec.so')
        .replace_needed('libexynosv4l2.so', 'libexynosv4l2_sec.so')
        .replace_needed('libhwjpeg.so', 'libhwjpeg_sec.so'),
    'vendor/lib64/hw/camera.s5e3830.so': blob_fixup()
        .replace_needed('libhwjpeg.so', 'libhwjpeg_sec.so'),
    'vendor/lib64/libscaler_hw.unifunc.so': blob_fixup()
        .replace_needed('libcsc.so', 'libcsc_sec.so'),
}  # fmt: skip

def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None


def lib_fixup_sec_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_sec' if partition == 'vendor' else None


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'libalsautils',
        'libaudioroute',
        'libcsc',
        'libexynosscaler',
        'libexynosutils',
        'libexynosv4l2',
        'libhwjpeg',
        'libsensorndkbridge',
        'libtinyalsa',
    ): lib_fixup_sec_suffix,
    (
        'libomp',
        'libuuid',
    ): lib_fixup_vendor_suffix,
}

module = ExtractUtilsModule(
    'a14',
    'samsung',
    namespace_imports=namespace_imports,
    lib_fixups=lib_fixups,
    blob_fixups=blob_fixups,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
