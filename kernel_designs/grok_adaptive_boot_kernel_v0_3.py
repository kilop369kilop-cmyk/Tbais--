#!/usr/bin/env python3
"""Grok Adaptive Boot Research Kernel v0.3 (static-only)

Adds non-blocking security tags: seal, no-root, observe, defer,
continue-on-error. Does not boot, patch, or change privileges.
Python 3.10+ standard library only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

STAGES = [
    "firmware_bootloader_handoff",
    "compressed_entry_or_setup",
    "extract_decompress",
    "start_kernel",
    "rest_init_kernel_init",
    "initramfs_or_early_userspace",
    "prepare_namespace_root",
    "userspace_pid1",
]

MEMORY_PHASES = {
    "early": ("memblock", "bootmem", "early_ioremap", "e820"),
    "transitional": ("zonelist", "build_all_zonelists", "numa", "mem_init"),
    "normal": ("buddy", "slab", "slub", "kmalloc", "vmalloc"),
}

DRIVER_SCENARIOS = {
    "nvme-missing": ("nvme", "nvme0"),
    "virtio-missing": ("virtio", "vda", "virtio_blk"),
    "ahci-missing": ("ahci", "libata", "sda"),
}

IDLE_MARKERS = ("pid 0", "swapper", "do_idle", "idle task", "kthreadd")

SECURITY_TAGS = {
    "seal": ("seal", "boot-essential", "boot essential"),
    "no-root": ("no-root", "no root", "uid 0 deny", "cap_sys_admin"),
    "observe": ("observe", "audit"),
    "defer": ("defer", "after pid 1", "userspace_pid1"),
    "continue-on-error": ("continue-on-error", "security-skipped", "boot continues"),
}


def _hits(text_lower: str, needles: tuple[str, ...]) -> list[str]:
    return [n for n in needles if n in text_lower]


def classify_boot_description(text: str) -> dict[str, Any]:
    text_lower = text.lower()
    stages = []
    for stage in STAGES:
        keywords = [k for k in stage.replace("_", " ").split() if len(k) > 3]
        if any(k in text_lower for k in keywords):
            stages.append(stage)

    phases = {name: _hits(text_lower, keys) for name, keys in MEMORY_PHASES.items()}
    phases = {k: v for k, v in phases.items() if v}
    drivers = {name: _hits(text_lower, keys) for name, keys in DRIVER_SCENARIOS.items()}
    drivers = {k: v for k, v in drivers.items() if v}
    security = {name: _hits(text_lower, keys) for name, keys in SECURITY_TAGS.items()}
    security = {k: v for k, v in security.items() if v}
    boot_blocked = "panic-on-security" in text_lower or "security blocks boot" in text_lower
    return {
        "input_length": len(text),
        "detected_stages": stages,
        "stage_count": len(stages),
        "memory_phases": phases,
        "driver_scenario_hints": drivers,
        "idle_pid0_markers": _hits(text_lower, IDLE_MARKERS),
        "security_tags": security,
        "boot_continues_on_security_error": (not boot_blocked),
        "root_can_unseal_boot_essential": False,
        "note": "static tags; security miss does not stop classification",
        "status": "modeled-v0.3",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Static boot classifier v0.3")
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, default=Path("boot_stage_report_v0_3.json"))
    args = parser.parse_args()
    content = args.input.read_text(encoding="utf-8", errors="replace")
    report = classify_boot_description(content)
    report["source_file"] = str(args.input)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
