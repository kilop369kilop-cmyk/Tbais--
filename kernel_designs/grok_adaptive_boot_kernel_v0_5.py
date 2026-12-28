#!/usr/bin/env python3
"""Grok Adaptive Boot Research Kernel v0.5 (static-only)

Accounts: root, core-service, seal-record.
Seal-record file is readable, not usable and not writable.
Firmware security may be absent; remaining boot continues and errors are recorded.
Python 3.10+ standard library only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

CHECKS = {
    "preboot": ("부팅 전", "preboot", "firmware"),
    "in_boot": ("부팅 중", "memblock", "start_kernel"),
    "seal_record": ("seal-record", "특수 보호"),
    "core_service": ("core-service", "핵심 서비스"),
    "multi_start": ("멀티 시작", "multi-start", "보안 없는 경로"),
}


def _hits(text_lower: str, needles: tuple[str, ...]) -> list[str]:
    return [n for n in needles if n in text_lower]


def classify_boot_description(text: str) -> dict[str, Any]:
    text_lower = text.lower()
    found = {name: _hits(text_lower, keys) for name, keys in CHECKS.items()}
    found = {k: v for k, v in found.items() if v}
    security_off = "보안이 시작되지" in text or "보안 없는" in text_lower or "security absent" in text_lower
    return {
        "input_length": len(text),
        "checks": found,
        "root_can_read_seal_record": True,
        "root_can_use_or_write_seal_record": False,
        "core_service_is_not_root": True,
        "seal_record_can_login": False,
        "firmware_security_optional": True,
        "remaining_boot_continues_if_security_absent": True,
        "errors_emitted_without_stopping": security_off or "오류" in text or "error" in text_lower,
        "note": "missing security start records an error and does not stop the rest",
        "status": "modeled-v0.5",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Static boot account classifier v0.5")
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, default=Path("boot_stage_report_v0_5.json"))
    args = parser.parse_args()
    content = args.input.read_text(encoding="utf-8", errors="replace")
    report = classify_boot_description(content)
    report["source_file"] = str(args.input)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
