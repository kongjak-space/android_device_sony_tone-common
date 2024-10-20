#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import blob_fixup, blob_fixups_user_type
from extract_utils.main import ExtractUtils, ExtractUtilsModule

# Explicit groups replace the shell's ;& chain. The old secure-library chain
# accidentally ran the Vulkan substitution (a no-op for these libraries), and
# also shadowed libtpm's binder-shim case. Keep the intended firmware relocation
# and the binder shim already present in the saved vendor libtpm.
blob_fixups: blob_fixups_user_type = {
    (
        'vendor/lib/libcameralight.so',
        'vendor/lib64/libcameralight.so',
        'vendor/lib/lib_fpc_tac_shared.so',
        'vendor/lib64/lib_fpc_tac_shared.so',
        'vendor/lib/libSecureUILib.so',
        'vendor/lib/libGPTEE_vendor.so',
        'vendor/lib/libGPTEE_system.so',
        'vendor/lib/lib_asb_tee.so',
        'vendor/lib/libtzdrmgenprov.so',
        'vendor/lib64/libGPTEE_vendor.so',
        'vendor/lib64/libGPTEE_system.so',
        'vendor/lib64/lib_asb_tee.so',
        'vendor/lib64/libtee.so',
        'vendor/lib64/libtzdrmgenprov.so',
    ): blob_fixup().binary_regex_replace(b'/system/etc/', b'/vendor/etc/'),
    'vendor/lib64/libtpm.so': blob_fixup()
        .binary_regex_replace(b'/system/etc/', b'/vendor/etc/')
        .add_needed('libshim_binder.so'),
    (
        'vendor/lib/hw/vulkan.msm8996.so',
        'vendor/lib64/hw/vulkan.msm8996.so',
    ): blob_fixup().binary_regex_replace(b'vulkan\\.msm8953\\.so', b'vulkan.msm8996.so'),
    'system_ext/etc/init/dpmd.rc': blob_fixup()
        .regex_replace('/system/product/bin/', '/system/system_ext/bin/'),
    (
        'system_ext/etc/permissions/com.qti.dpmframework.xml',
        'system_ext/etc/permissions/dpmapi.xml',
    ): blob_fixup().regex_replace('/system/product/framework/', '/system/system_ext/framework/'),
    'system_ext/lib64/libdpmframework.so': blob_fixup()
        .add_needed('libcutils_shim.so'),
    'vendor/lib64/libwvhidl.so': blob_fixup()
        .replace_needed('libprotobuf-cpp-lite.so', 'libprotobuf-cpp-lite-v29.so'),
    'system_ext/lib64/lib-imsvideocodec.so': blob_fixup()
        .remove_needed('libims-shim.so')
        .add_needed('libims-shim.so'),
    # All eight trusted-UI HIDL consumers must share one constructor registry.
    # SecureUILib needs both fixes; do not let either group shadow the other.
    'vendor/lib64/libSecureUILib.so': blob_fixup()
        .binary_regex_replace(b'/system/etc/', b'/vendor/etc/')
        .replace_needed('libhidlbase.so', 'libhidlbase-v32.so'),
    (
        'system/lib/vendor.qti.hardware.tui_comm@1.0.so',
        'system/lib64/vendor.qti.hardware.tui_comm@1.0.so',
        'vendor/bin/hw/vendor.qti.hardware.tui_comm@1.0-service-qti',
        'vendor/lib64/libsecureui.so',
        'vendor/lib64/libsecureui_svcsock.so',
        'vendor/lib/vendor.qti.hardware.tui_comm@1.0_vendor.so',
        'vendor/lib64/vendor.qti.hardware.tui_comm@1.0_vendor.so',
    ): blob_fixup().replace_needed('libhidlbase.so', 'libhidlbase-v32.so'),
    # pm-service needs the RefBase ABI predating stack-pointer rejection.
    'vendor/bin/pm-service': blob_fixup()
        .replace_needed('libutils.so', 'libutils-v33.so'),
}


module = ExtractUtilsModule(
    'tone-common',
    'sony',
    blob_fixups=blob_fixups,
    check_elf=False,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
