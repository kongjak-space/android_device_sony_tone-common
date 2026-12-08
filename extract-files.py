#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from pathlib import Path
from re import escape
from struct import pack, pack_into, unpack_from

from extract_utils.fixups_blob import blob_fixup, blob_fixups_user_type
from extract_utils.main import ExtractUtils, ExtractUtilsModule


def fix_hvdcp_vadc_discovery(ctx, file, file_path, *args, **kwargs):
    # Stock F8131's unrolled SPMI fallback exits on failure, leaving the ADC
    # path empty. Match the initial scan: exit on success, try the next bus
    # on failure. Preserve the final failure path and all charging policy.
    branches = {
        0x444c: 0x37f80e80, 0x447c: 0x37f80d00,
        0x44b0: 0x37f80b60, 0x44e0: 0x37f809e0,
        0x4514: 0x37f80840, 0x4544: 0x37f806c0,
        0x4578: 0x37f80520, 0x45a8: 0x37f803a0,
        0x45dc: 0x37f80200, 0x460c: 0x37f80080,
    }
    path = Path(file_path)
    data = bytearray(path.read_bytes())
    for offset, original in branches.items():
        corrected = original ^ 0x01000000  # TBNZ -> TBZ, same register/target.
        if unpack_from('<I', data, offset)[0] not in (original, corrected):
            raise ValueError(f'Unexpected hvdcp ADC branch at {offset:#x}')
        pack_into('<I', data, offset, corrected)
    path.write_bytes(data)


# Explicit groups replace the shell's ;& chain. The old secure-library chain
# accidentally ran the Vulkan substitution (a no-op for these libraries), and
# also shadowed libtpm's binder-shim case. Keep the intended firmware relocation
# and the binder shim already present in the saved vendor libtpm.
blob_fixups: blob_fixups_user_type = {
    'vendor/bin/hvdcp_opti': blob_fixup()
        .call(fix_hvdcp_vadc_discovery, need_tmp_dir=False),
    'vendor/etc/seccomp_policy/atfwd@2.0.policy': blob_fixup()
        .regex_replace(r'(?m)^clock_gettime: 1\n(?!gettid: 1\n)', 'clock_gettime: 1\ngettid: 1\n'),
    'vendor/etc/init/dataqti.rc': blob_fixup()
        .regex_replace(
            r'(?m)^(    group radio oem_2901 diag usb inet\n)(?!    task_profiles)',
            r'\1    task_profiles ServiceCapacityLow\n'),
    'vendor/etc/init/netmgrd.rc': blob_fixup()
        .regex_replace(
            r'(?m)^(    class main\n)(?!    user root\n)',
            r'\1    user root\n    group root wifi wakelock radio inet\n    task_profiles ServiceCapacityLow\n'),
    'vendor/etc/perf/perfboostsconfig.xml': blob_fixup()
        .regex_replace(
            '        <!-- CPUBOOST_MAX_FREQ BIG Core resource opcode, value-->\n'
            '        <!-- CPUBOOST_MAX_FREQ LITTLE Core resource opcode, value-->\n',
            '        <!-- Thermal CPU ceilings remain owned by thermanager. -->\n')
        .regex_replace('0x40804000, 0xFFF, 0x40804100, 0xFFF, ', '')
        .regex_replace(
            r'(?m)^(            Resources="0x40C00000, 0x1" />\n)(    </PerfBoost>)',
            r'\1'
            '\n    <!--Display state resources from Qualcomm\'s msm8996 configuration-->\n'
            '        <Config\n'
            '            Id="0x00001041" Enable="true" Timeout="0" Target="msm8996"\n'
            '            Resources="0x40000000, 1" />\n'
            '        <Config\n'
            '            Id="0x00001040" Enable="true" Timeout="0" Target="msm8996"\n'
            '            Resources="0x40000000, 0" />\n'
            r'\2'),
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
        .add_needed('libims-shim.so')
        .replace_needed('libqdMetaData.so', 'libqdMetaData.system.so')
        # The imported PT_PHDR points 0x2000 past the actual header table.
        .binary_regex_replace(
            escape(pack('<IIQQQ', 6, 4, 0x40, 0x2040, 0x2040)),
            pack('<IIQQQ', 6, 4, 0x40, 0x40, 0x40)),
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
