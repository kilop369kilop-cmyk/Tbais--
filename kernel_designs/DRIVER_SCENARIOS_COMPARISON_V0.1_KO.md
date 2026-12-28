# 드라이버 시나리오 비교 테이블 v0.1 (NVMe / Virtio / AHCI)

작성일: 2026-12-28  
성격: 개별 contingency 노트를 통합 비교. 공통 패턴과 차이를 기록.

## 비교

| 항목 | NVMe | Virtio | AHCI / SATA |
|------|------|--------|-------------|
| 대표 장치 | `/dev/nvme0n1pX` | `/dev/vda`, `/dev/vd*` | `/dev/sda`, `/dev/sd*` |
| 주요 모듈 | nvme, nvme_core | virtio_blk, virtio_pci, virtio_ring | ahci, libahci, libata |
| 환경 | 물리 NVMe | 가상화 (KVM/QEMU) | 물리 SATA |
| 실패 시 공통 | 장치 미인식 → `(initramfs)` shell 또는 panic | 동일 | 동일 |
| 수동 복구 공통 | modprobe (가능 시), blkid, mount, switch_root | 동일 | 동일 |
| 재생성 명령 | `--add-drivers "nvme nvme_core"` | `--add-drivers "virtio_blk virtio_pci"` | `--add-drivers "ahci libahci"` |
| Safety Net | `(initramfs)` shell | 동일 | 동일 |
| 최종 폴백 | PID 0 idle | 동일 | 동일 |
| Memory Phase | early 실패 시 fatal 가능, normal 이후 recoverable | 동일 | 동일 |

## 공통 Dual Path

- 성공: 필요 모듈 포함 → 장치 인식 → UUID 매칭 → mount → switch_root → 정상.
- 실패: 모듈 없음 → shell 진입 → 수동 명령 시도 → 성공 시 계속 / 실패 시 재부팅·외부 복구.
- 태그: 모두 `contingency-defined`, `static-grounded`, `dynamic-pending`.

## 설계 활용

- Adaptive Kernel에 “스토리지 드라이버 집합 프로브” 계층으로 통합 가능.
- 환경별(물리/가상) contingency 분기 추가 가능.

버전 0.1. 계속 확장 가능.
