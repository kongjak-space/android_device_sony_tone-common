#!/vendor/bin/sh

model=`grep -am1 '[Mm][Oo][Dd][Ee][Ll]:' /dev/block/by-name/LTALabel | sed -e 's/^.*[Mm][Oo][Dd][Ee][Ll]:[ ]*\([A-Za-z0-9-]*\).*$/\1/'` 2> /dev/null
ms_type=`grep -am1 '[Tt][Yy][Pp][Ee]:' /dev/block/by-name/LTALabel | sed -e 's/^.*[Tt][Yy][Pp][Ee]:[ ]*\([A-Za-z0-9-]*\).*$/\1/'` 2> /dev/null

[ -n "$model" ] && setprop vendor.radio.ltalabel.model "$model"
[ -n "$ms_type" ] && setprop vendor.radio.ltalabel.type "$ms_type"

MSIM_DEVICES=(
    F8132 # XPerf
    F8332 # XZ
    G8232 # XZs
)
MSIM_DEVICE=0

for device in "${MSIM_DEVICES[@]}"; do
    if [ "$model" = "$device" ]; then
        MSIM_DEVICE=1
        break
    fi
done

if [[ "${MSIM_DEVICE}" -eq 1 ]]; then
    setprop vendor.radio.hardware.sku ds
else
    setprop vendor.radio.hardware.sku ss
fi
