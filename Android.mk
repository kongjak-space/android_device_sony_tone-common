#
# Copyright (C) 2016 The CyanogenMod Project
# Copyright (C) 2017-2018, 2021 The LineageOS Project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

# This contains the module build definitions for the hardware-specific
# components for this device.
#
# As much as possible, those components should be built unconditionally,
# with device-specific names to avoid collisions, to avoid device-specific
# bitrot and build breakages. Building a component unconditionally does
# *not* include it on all devices, so it is safe even with hardware-specific
# components.

LOCAL_PATH := $(call my-dir)

ifneq ($(filter dora kagura keyaki,$(TARGET_DEVICE)),)

include $(call all-makefiles-under,$(LOCAL_PATH))

include $(call project-path-for,qcom-audio)/Android.mk
include $(call project-path-for,qcom-media)/Android.mk

# The legacy HALs and camera expect the current kernel's exported UAPI here.
tone_uapi_exports := EXPORTS.$(call intermediates-dir-for,HEADER_LIBRARIES,generated_kernel_headers)
tone_uapi_dir := $(patsubst -I%/include,%,$(filter -I%/usr/include,$($(tone_uapi_exports).FLAGS)))
tone_legacy_uapi := $(TARGET_OUT_INTERMEDIATES)/KERNEL_OBJ/usr
$(tone_legacy_uapi): PRIVATE_UAPI_DIR := $(abspath $(tone_uapi_dir))
$(tone_legacy_uapi): $($(tone_uapi_exports).DEPS)
	$(hide) test -s $(PRIVATE_UAPI_DIR)/include/linux/msm_audio.h
	$(hide) mkdir -p $(dir $@)
	$(hide) ln -sfnT $(PRIVATE_UAPI_DIR) $@

include $(CLEAR_VARS)

VENUS_IMAGES := venus.b00 venus.b01 venus.b02 venus.b03 venus.b04 venus.mdt
VENUS_SYMLINKS := $(addprefix $(TARGET_OUT_VENDOR)/firmware/,$(notdir $(VENUS_IMAGES)))
$(VENUS_SYMLINKS): $(LOCAL_INSTALLED_MODULE)
	@echo "VENUS firmware link: $@"
	@mkdir -p $(dir $@)
	@rm -rf $@
	$(hide) ln -sf /vendor/firmware_mnt/image/$(notdir $@) $@

ALL_DEFAULT_INSTALLED_MODULES += $(VENUS_SYMLINKS)

ODM_LINKS := lib lib64 firmware
ODM_SYMLINKS := $(addprefix $(TARGET_OUT_VENDOR)/odm/,$(notdir $(ODM_LINKS)))
$(ODM_SYMLINKS): $(LOCAL_INSTALLED_MODULE)
	@echo "ODM to vendor link: $@"
	@mkdir -p $(dir $@)
	@rm -rf $@
	$(hide) ln -sf /vendor/$(notdir $@) $@

ALL_DEFAULT_INSTALLED_MODULES += $(VENUS_SYMLINKS) $(ODM_SYMLINKS)

IMS_LIBS := libimscamera_jni.so libimsmedia_jni.so
IMS_SYMLINKS := $(addprefix $(TARGET_OUT_SYSTEM_EXT_APPS_PRIVILEGED)/ims/lib/arm64/,$(notdir $(IMS_LIBS)))
$(IMS_SYMLINKS): $(LOCAL_INSTALLED_MODULE)
	@echo "IMS lib link: $@"
	@mkdir -p $(dir $@)
	@rm -rf $@
	$(hide) ln -sf /system_ext/lib64/$(notdir $@) $@

ALL_DEFAULT_INSTALLED_MODULES += $(IMS_SYMLINKS)


endif
