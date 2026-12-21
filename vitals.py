#!/usr/bin/env python3
"""Read the machine's own vital signs, and be explicit about what cannot be read.

The design rule, from README.md: a working regulator holds its variable constant, so
reading the regulated variable tells you nothing. What drifts is the *effort* — the
clock ceiling the governor will allow, the voltage the cell sags to under load, the
correction rate the controller is absorbing. Those ratios are what this records.

Nothing here is a benchmark. A single sample is close to meaningless; the signal is in
the derivative over months, which is why `--watch` appends to a line-delimited file
rather than printing a dashboard.

Windows only for now (WMI/CIM). The Linux and Android readers are the obvious next
step — /sys/class/thermal, /sys/class/power_supply, /sys/block/*/stat — and the shape
of a Reading is deliberately platform-neutral so they drop in.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Reading:
    ts: float
    # Measured, when the platform allows it.
    values: dict[str, Any] = field(default_factory=dict)
    # Derived ratios -- the allostatic-load quantities the README argues for.
    derived: dict[str, Any] = field(default_factory=dict)
    # Senses this machine does not have. An agent should read this as a shopping list,
    # not as an error: each entry is a capability request waiting to be written.
    absent: dict[str, str] = field(default_factory=dict)


def _ps(script: str) -> list[dict[str, Any]]:
    """Run PowerShell, return parsed JSON rows. Empty list on any failure."""
    exe = shutil.which("powershell") or shutil.which("pwsh")
    if not exe:
        return []
    try:
        out = subprocess.run(
            [exe, "-NoProfile", "-NonInteractive", "-Command",
             f"$ErrorActionPreference='SilentlyContinue'; {script} | ConvertTo-Json -Compress"],
            capture_output=True, text=True, timeout=25,
        ).stdout.strip()
    except (subprocess.SubprocessError, OSError):
        return []
    if not out:
        return []
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return []
    return data if isinstance(data, list) else [data]


def read() -> Reading:
    r = Reading(ts=time.time())

    # ---- thermal ----------------------------------------------------------
    zones = _ps("Get-CimInstance -Namespace root/wmi -ClassName MSAcpi_ThermalZoneTemperature "
                "| Select-Object InstanceName,CurrentTemperature")
    if zones:
        # ACPI reports deci-kelvin.
        r.values["temp_c"] = {
            z.get("InstanceName", f"zone{i}"): round(z["CurrentTemperature"] / 10 - 273.15, 1)
            for i, z in enumerate(zones) if z.get("CurrentTemperature")
        }
    else:
        r.absent["temp_c"] = (
            "ACPI thermal zones not exposed. Most of the degradation model needs this. "
            "Options: elevated WMI, a vendor SDK (Ryzen Master SMU), or a USB thermal "
            "probe on the chassis -- the last is the honest capability request."
        )

    # ---- power ------------------------------------------------------------
    bat = _ps("Get-CimInstance Win32_Battery | Select-Object EstimatedChargeRemaining,"
              "BatteryStatus,DesignVoltage,DesignCapacity,FullChargeCapacity")
    if bat:
        b = bat[0]
        r.values["battery_pct"] = b.get("EstimatedChargeRemaining")
        r.values["battery_status"] = b.get("BatteryStatus")   # 1 discharging, 2 on AC
        r.values["design_mv"] = b.get("DesignVoltage")
        design, full = b.get("DesignCapacity"), b.get("FullChargeCapacity")
        if design and full:
            # State of health: the integral of SEI growth, in one number.
            r.derived["soh_pct"] = round(100 * full / design, 1)
        else:
            r.absent["soh_pct"] = (
                "Design and full-charge capacity not reported by Win32_Battery. "
                "`powercfg /batteryreport` has them; parsing it is the workaround."
            )

    # ---- clock: the governor's ceiling, not the instantaneous speed --------
    cpu = _ps("Get-CimInstance Win32_Processor | Select-Object Name,CurrentClockSpeed,"
              "MaxClockSpeed,LoadPercentage,NumberOfLogicalProcessors")
    if cpu:
        c = cpu[0]
        r.values["cpu"] = c.get("Name", "").strip()
        r.values["clock_mhz"] = c.get("CurrentClockSpeed")
        r.values["clock_max_mhz"] = c.get("MaxClockSpeed")
        r.values["load_pct"] = c.get("LoadPercentage")
        if c.get("CurrentClockSpeed") and c.get("MaxClockSpeed"):
            # Headroom at a known load is the thermal-budget proxy. Only comparable
            # against other samples at similar load and ambient -- hence the pairing.
            r.derived["clock_ratio"] = round(c["CurrentClockSpeed"] / c["MaxClockSpeed"], 4)

    # ---- memory -----------------------------------------------------------
    os_ = _ps("Get-CimInstance Win32_OperatingSystem | Select-Object FreePhysicalMemory,"
              "TotalVisibleMemorySize")
    if os_:
        free_kb, total_kb = os_[0].get("FreePhysicalMemory"), os_[0].get("TotalVisibleMemorySize")
        if free_kb and total_kb:
            r.values["mem_free_mb"] = round(free_kb / 1024)
            r.values["mem_total_mb"] = round(total_kb / 1024)
            r.derived["mem_pressure"] = round(1 - free_kb / total_kb, 4)

    # ---- storage ----------------------------------------------------------
    disks = _ps("Get-PhysicalDisk | Select-Object FriendlyName,MediaType,HealthStatus,Wear,"
                "Temperature")
    if disks:
        r.values["disks"] = [
            {"name": d.get("FriendlyName"), "health": d.get("HealthStatus"),
             "wear_pct": d.get("Wear"), "temp_c": d.get("Temperature")}
            for d in disks
        ]
        if all(d.get("Wear") in (None, "") for d in disks):
            r.absent["ssd_wear"] = (
                "Wear indicator empty. NVMe SMART (log page 02h, percentage_used) has it; "
                "reading it needs smartctl or an admin-level device IOCTL."
            )

    # ---- fan: the single best allostatic-load signal, and almost never free -
    r.absent["fan_rpm"] = (
        "No vendor-neutral interface on Windows. Fan RPM rising for constant temperature "
        "and load is the cleanest dust-accumulation signal there is -- van der Waals "
        "adhesion on the fin stack, measured in revolutions. Needs a vendor SDK or an "
        "EC-reading driver such as LibreHardwareMonitor."
    )
    return r


def render(r: Reading) -> str:
    out = [time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(r.ts))]
    out.append("\n  measured")
    for k, v in r.values.items():
        out.append(f"    {k:<16} {v}")
    if r.derived:
        out.append("\n  derived (the quantities that drift)")
        for k, v in r.derived.items():
            out.append(f"    {k:<16} {v}")
    if r.absent:
        out.append("\n  cannot perceive -- each of these is a capability request")
        for k, why in r.absent.items():
            out.append(f"    {k}")
            out.append(f"      {why}")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--watch", type=float, metavar="SECS",
                    help="append a sample every SECS to the log instead of printing once")
    ap.add_argument("--log", default="vitals.jsonl")
    ap.add_argument("--json", action="store_true", help="emit one JSON object and exit")
    args = ap.parse_args(argv)

    if args.json:
        print(json.dumps(asdict(read()), indent=1))
        return 0
    if not args.watch:
        print(render(read()))
        return 0

    print(f"sampling every {args.watch:g}s into {args.log}; the signal is in the "
          f"derivative, so leave it running for weeks. ctrl-c to stop.")
    try:
        while True:
            with open(args.log, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(asdict(read()), separators=(",", ":")) + "\n")
            time.sleep(args.watch)
    except KeyboardInterrupt:
        print("\nstopped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
