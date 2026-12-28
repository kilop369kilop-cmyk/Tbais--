# NVMe 드라이버 누락 시나리오 상세 Contingency v0.1

작성일: 2026-12-28  
성격: 이전 Initramfs 드라이버 실패 테이블을 구체화. NVMe 스토리지 드라이버가 initramfs에 포함되지 않아 root를 찾지 못하는 경우를 단계별로 기록. 정적 분석 기준, 검증 성공/실패와 무관하게 계속.

## 시나리오

- 실제 root가 NVMe 장치(예: `/dev/nvme0n1pX`)에 있음.
- initramfs에 `nvme`, `nvme_core` 등 관련 모듈이 없음.
- 결과: 장치 미인식 → root mount 실패 → `(initramfs)` shell 또는 panic.

## 상세 단계와 명령 후보

| 단계 | 감지 / 확인 방법 | 성공 시 | 실패 시 명령 예시 (shell 내) | 비고 |
|------|------------------|---------|-------------------------------|------|
| 모듈 존재 확인 | `ls /lib/modules/$(uname -r)/kernel/drivers/nvme/` 또는 `modprobe -n nvme` | 모듈 로드 가능 | 모듈 없음 확인 | initramfs 재생성 필요 |
| 장치 목록 | `ls /dev/nvme*` 또는 `lsblk` / `blkid` | NVMe 장치 보임 | 장치 없음 | 드라이버 로드 후 재확인 |
| 수동 로드 시도 | - | - | `modprobe nvme` (가능한 경우) | initramfs에 없으면 실패 |
| UUID 확인 | `blkid` | root UUID 발견 | 불일치 또는 없음 | GRUB root= 임시 수정 |
| 임시 mount | - | - | `mkdir /mnt/root; mount /dev/nvme0n1p2 /mnt/root` | 파티션 번호는 환경별 |
| switch_root | mount 성공 후 | PID 1 실행 | `switch_root /mnt/root /sbin/init` | shell에서 수동 |
| 재생성 (부팅 후) | - | - | `update-initramfs -u` 또는 `dracut -f --add-drivers "nvme nvme_core"` | 정상 부팅 후 실행 |
| 완전 실패 | panic 메시지 | - | 외부 복구 미디어로 부팅 후 chroot | fatal 경로 |

## Dual Path 기록

- **성공 경로**: 드라이버 포함 → 장치 인식 → UUID 매칭 → mount → switch_root → 정상 부팅.
- **실패 경로**: 드라이버 없음 → shell 진입 → 위 명령으로 수동 복구 시도 → 성공 시 계속, 실패 시 재부팅 또는 외부 복구.
- **Safety Net**: `(initramfs)` shell이 개입 가능한 지점. PID 0 idle은 그 아래 최종 폴백.

## 설계 반영

- Memory Phase: 드라이버 로드 관련 할당이 early에 가까우면 fatal 가능성 높음, normal 이후면 recoverable.
- 태그: `contingency-defined`, `static-grounded` (일반 NVMe 부팅 동작), `dynamic-pending` (실제 로그 확인 필요).

## 다음 확장 가능

- 다른 드라이버(예: virtio, ahci) 시나리오 추가.
- Python 프로토타입에 “nvme-missing” 태그 및 단계 분류 추가.
- 자동 재시도 횟수 제한 또는 로그 수집 포인트 정의.

버전 0.1. 실패해도 계속 확장.
