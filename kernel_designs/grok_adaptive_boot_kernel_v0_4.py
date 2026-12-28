#!/usr/bin/env python3
"""Grok Adaptive Boot Research Kernel v0.4 (static-only)

Seal is integrity, not hiding. Read and execute stay allowed.
Mutation and unseal stay denied, including for uid 0.
Security errors do not stop classification or the boot model.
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

INTEGRITY = {
    "seal": ("seal", "boot-essential"),
    "read-keep": ("read-keep", "read keep", "읽고", "읽기"),
    "exec-keep": ("exec-keep", "exec keep", "실행"),
    "no-mutate": ("no-mutate", "변질", "수정 거부", "unseal"),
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
    integrity = {name: _hits(text_lower, keys) for name, keys in INTEGRITY.items()}
    integrity = {k: v for k, v in integrity.items() if v}
    boot_blocked = "panic-on-security" in text_lower or "security blocks boot" in text_lower
    return {
        "input_length": len(text),
        "detected_stages": stages,
        "stage_count": len(stages),
        "integrity_tags": integrity,
        "root_can_read_boot_essential": True,
        "root_can_exec_boot_essential": True,
        "root_can_mutate_or_unseal": False,
        "boot_continues_on_security_error": not boot_blocked,
        "note": "seal blocks mutation only; read and execute stay open",
        "status": "modeled-v0.4",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Static boot classifier v0.4")
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, default=Path("boot_stage_report_v0_4.json"))
    args = parser.parse_args()
    content = args.input.read_text(encoding="utf-8", errors="replace")
    report = classify_boot_description(content)
    report["source_file"] = str(args.input)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
