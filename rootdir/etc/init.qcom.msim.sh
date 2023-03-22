#!/vendor/bin/sh

model=`grep -am1 '[Mm][Oo][Dd][Ee][Ll]:' /dev/block/by-name/LTALabel | sed -e 's/^.*[Mm][Oo][Dd][Ee][Ll]:[ ]*\([A-Za-z0-9-]*\).*$/\1/'` 2> /dev/null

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
    setprop persist.vendor.radio.multisim.config dsds
else
    setprop persist.vendor.radio.multisim.config ss
fi
