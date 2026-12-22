#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-FileCopyrightText: 2026 Langsdorff
# SPDX-License-Identifier: Apache-2.0
#

DEVICE_PATH := device/samsung/a14

# Inherit from the common tree
$(call inherit-product, device/samsung/s5e3830-common/common.mk)

# Audio
PRODUCT_COPY_FILES += \
    $(DEVICE_PATH)/configs/audio/mixer_paths.xml:$(TARGET_COPY_OUT_VENDOR)/etc/mixer_paths.xml

# Fstab
PRODUCT_PACKAGES += \
    fstab.s5e3830 \
    fstab.s5e3830.vendor_ramdisk

PRODUCT_SOONG_NAMESPACES += \
    $(DEVICE_PATH)/configs/init/fstab

# NFC
PRODUCT_VENDOR_PROPERTIES += \
    ro.vendor.nfc.feature.chipname=SLSI

PRODUCT_PACKAGES += \
    sec.android.hardware.nfc-service

PRODUCT_SOONG_NAMESPACES += \
    $(DEVICE_PATH)/nfc/sec

# Permissions
PRODUCT_COPY_FILES += \
    frameworks/native/data/etc/android.hardware.sensor.light.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.light.xml

# RIL
PRODUCT_PACKAGES += \
    libsec-ril \
    sehradiomanager

PRODUCT_SOONG_NAMESPACES += \
    $(DEVICE_PATH)

# Touchscreen firmware, requested before /vendor is mounted
PRODUCT_COPY_FILES += \
    $(foreach f,ft8720_a14.bin ft8720_a14_ramtest.bin ili7807_a14.hex nt36672_a14_csot.bin nt36672_a14_csot_mp.bin nt36672_a14_tianma.bin nt36672_a14_tianma_mp.bin,\
        vendor/samsung/a14/proprietary/vendor/firmware/$(f):$(TARGET_COPY_OUT_VENDOR_RAMDISK)/vendor/firmware/$(f) \
        vendor/samsung/a14/proprietary/vendor/firmware/$(f):$(TARGET_COPY_OUT_RECOVERY)/root/vendor/firmware/$(f))

# Call the proprietary setup
$(call inherit-product, vendor/samsung/a14/a14-vendor.mk)

# Device identifier
PRODUCT_NAME := lineage_a14
PRODUCT_DEVICE := a14
PRODUCT_SYSTEM_DEVICE := a14
PRODUCT_MODEL := SM-A145F

PRODUCT_SYSTEM_NAME := a14nsxx
PRODUCT_SYSTEM_MODEL := SM-A145F

PRODUCT_BUILD_PROP_OVERRIDES += \
    BuildDesc="a14nsxx-user 15 AP3A.240905.015.A2 A145FXXSGDZK1 release-keys" \
    BuildFingerprint=samsung/a14nsxx/a14:15/AP3A.240905.015.A2/A145FXXSGDZK1:user/release-keys \
    DeviceProduct=a14nsxx \
    SystemName=a14nsxx

# MistOS About phone specs (ro.mist.*)
TARGET_SYSTEM_EXT_PROP += $(DEVICE_PATH)/system_ext.prop

# backuptool, the OTA updater-script extracts the install/ folder
PRODUCT_COPY_FILES += \
    vendor/lineage/prebuilt/common/bin/backuptool.sh:install/bin/backuptool.sh \
    vendor/lineage/prebuilt/common/bin/backuptool.functions:install/bin/backuptool.functions
