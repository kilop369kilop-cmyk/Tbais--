# Virtio 드라이버 누락 시나리오 Contingency v0.1

작성일: 2026-12-28  
성격: NVMe 노트를 이어서 가상화 환경(KVM/QEMU 등)에서 virtio 스토리지 드라이버가 없을 때의 실패 경로를 기록. 정적 분석, 성공/실패와 무관하게 계속.

## 시나리오

- 게스트 root가 virtio-blk 또는 virtio-scsi 장치(예: `/dev/vda`, `/dev/sda` virtio)에 있음.
- initramfs에 `virtio_blk`, `virtio_pci`, `virtio_ring` 등 모듈 누락.
- 결과: 가상 디스크 미인식 → root mount 실패 → `(initramfs)` shell 또는 panic.

## 단계별 Contingency

| 단계 | 감지 방법 | 성공 경로 | 실패 시 동작 / 명령 후보 | 태그 |
|------|-----------|-----------|---------------------------|------|
| 모듈 확인 | `lsmod` 또는 `/lib/modules/.../virtio*` 존재 | 모듈 로드 가능 | 없음 확인 | contingency-defined |
| 장치 프로브 | `ls /dev/vd*` 또는 `lsblk` | virtio 장치 보임 | 장치 없음 | recoverable-normal |
| 수동 로드 | - | - | `modprobe virtio_blk` (가능한 경우) | dual-path |
| UUID / 이름 매칭 | `blkid` | root= 일치 | 불일치 또는 없음 | contingency-defined |
| 임시 mount | - | - | `mount /dev/vda1 /mnt/root` | recoverable-normal |
| switch_root | mount 성공 | PID 1 실행 | `switch_root /mnt/root /sbin/init` | dual-path |
| 재생성 | 정상 부팅 후 | - | `update-initramfs -u` 또는 `dracut -f --add-drivers "virtio_blk virtio_pci"` | static-grounded |
| Shell / Panic | `(initramfs)` 또는 VFS panic | - | shell에서 수동 시도 또는 외부 복구 | safety-net / fatal |

## Dual Path 및 Safety Net

- 성공: virtio 모듈 포함 → 장치 인식 → mount → 정상 부팅.
- 실패: 모듈 없음 → shell 진입 → 수동 modprobe/mount/switch_root 시도 → 성공 시 계속, 실패 시 재부팅 또는 호스트 측 복구.
- `(initramfs)` shell을 개입 가능한 안전 경로로 유지. PID 0 idle은 최종 폴백.

## 설계 반영

- 가상화 환경 특화 contingency로 Adaptive Kernel / GFF에 “게스트 드라이버 집합” 계층 추가 가능.
- Memory Phase: 드라이버 로드가 early에 가까우면 fatal 가능성, normal 이후 recoverable.
- 상태: `contingency-defined`, `static-grounded`, `dynamic-pending`.

## 다음 가능

- ahci / SATA 시나리오 추가.
- 여러 드라이버 시나리오를 통합한 비교 테이블.
- Python 프로토타입에 virtio-missing 태그 추가.

버전 0.1. 계속 확장.
