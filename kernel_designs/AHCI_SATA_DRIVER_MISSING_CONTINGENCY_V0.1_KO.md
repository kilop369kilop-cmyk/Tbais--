# AHCI / SATA 드라이버 누락 시나리오 Contingency v0.1

작성일: 2026-12-28  
성격: NVMe·Virtio에 이은 물리적 SATA 환경 contingency. 정적 분석, 성공/실패와 무관하게 계속.

## 시나리오

- root가 SATA/AHCI 장치(예: `/dev/sda`)에 있음.
- initramfs에 `ahci`, `libahci`, `libata` 등 모듈 누락.
- 결과: 디스크 미인식 → root mount 실패 → `(initramfs)` shell 또는 panic.

## 단계별 Contingency

| 단계 | 감지 방법 | 성공 경로 | 실패 시 동작 / 명령 후보 | 태그 |
|------|-----------|-----------|---------------------------|------|
| 모듈 확인 | `/lib/modules/.../ahci*` 존재 또는 `modprobe -n ahci` | 로드 가능 | 없음 | contingency-defined |
| 장치 프로브 | `ls /dev/sd*` 또는 `lsblk` | SATA 장치 보임 | 없음 | recoverable-normal |
| 수동 로드 | - | - | `modprobe ahci` (가능한 경우) | dual-path |
| UUID 매칭 | `blkid` | root= 일치 | 불일치 | contingency-defined |
| 임시 mount | - | - | `mount /dev/sda2 /mnt/root` | recoverable-normal |
| switch_root | mount 성공 | PID 1 실행 | `switch_root /mnt/root /sbin/init` | dual-path |
| 재생성 | 정상 부팅 후 | - | `update-initramfs -u` 또는 `dracut -f --add-drivers "ahci libahci"` | static-grounded |
| Shell / Panic | `(initramfs)` 또는 VFS panic | - | 수동 시도 또는 외부 복구 | safety-net / fatal |

## Dual Path

- 성공: AHCI 모듈 포함 → 장치 인식 → mount → 정상 부팅.
- 실패: 모듈 없음 → shell → 수동 로드/mount 시도 → 성공 시 계속, 실패 시 재부팅 또는 외부 미디어.

버전 0.1.
