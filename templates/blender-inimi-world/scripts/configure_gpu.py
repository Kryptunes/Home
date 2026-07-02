"""Enable NVIDIA GPU for Cycles (EEVEE uses GPU automatically on RTX)."""

from __future__ import annotations

import bpy


def configure_gpu(*, prefer_optix: bool = True) -> list[str]:
    prefs = bpy.context.preferences
    cycles_addon = prefs.addons.get("cycles")
    if cycles_addon is None:
        return ["cycles addon missing"]

    cp = cycles_addon.preferences
    enabled: list[str] = []

    try:
        device_types = cp.get_device_types(bpy.context)
    except TypeError:
        device_types = []

    chosen = None
    for candidate in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        if device_types and candidate not in device_types:
            continue
        try:
            cp.compute_device_type = candidate
            chosen = candidate
            break
        except TypeError:
            continue

    if chosen:
        enabled.append(f"compute_device_type={chosen}")

    cp.refresh_devices()
    try:
        cp.get_devices(bpy.context)
    except TypeError:
        pass

    for device in cp.devices:
        if device.type in {"CUDA", "OPTIX", "HIP", "ONEAPI", "METAL"}:
            device.use = True
            enabled.append(f"{device.name} ({device.type})")

    return enabled


if __name__ == "__main__":
    for line in configure_gpu():
        print(line)
