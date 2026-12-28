# Initramfs / 스토리지 드라이버 실패 Contingency 테이블 v0.1

작성일: 2026-12-28  
성격: 이전 v0.2 연구 노트를 이어서 구체화. 검증 성공/실패와 무관하게 실패 경로를 명시적으로 기록하고 대안을 정리. 정적 분석 기준.

## 시나리오 개요

부팅 중 실제 root 파일시스템을 마운트하지 못하고 `(initramfs)` BusyBox shell로 떨어지는 경우.  
주요 원인: 스토리지 드라이버 누락, UUID 불일치, 파일시스템 dirty, LVM/crypt 미활성화, initramfs 이미지 손상 등.

## Contingency 테이블

| 단계 | 감지 조건 | 성공 경로 | 실패 시 동작 | 복구 후보 | 상태 태그 |
|------|-----------|-----------|--------------|-----------|-----------|
| 드라이버 로드 | root= 장치에 필요한 모듈 존재 여부 | 모듈 로드 후 장치 인식 → 다음 단계 | 모듈 없음 → shell 진입 전 로그 | initramfs에 드라이버 포함 확인, 재생성 | contingency-defined |
| 장치 프로브 | blkid / lsblk로 블록 장치 목록 확인 | 예상 UUID/LABEL 발견 | 장치 없음 또는 이름 불일치 | 수동 blkid, 다른 장치 시도, 지연 후 재프로브 | recoverable-normal |
| 파일시스템 검사 | fsck 또는 자동 검사 | clean 또는 자동 복구 완료 | dirty / 심각한 오류 | fsck -y (또는 수동), 재시도 | recoverable-normal |
| UUID / root= 매칭 | /proc/cmdline의 root=와 실제 장치 비교 | 일치 → mount | 불일치 (복제 디스크 등) | GRUB에서 임시 수정 후 재부팅, fstab 수정 | contingency-defined |
| LVM / crypt | 볼륨 그룹 활성화, LUKS 열기 | 활성화 후 장치 사용 가능 | 미활성화 | cryptsetup open, vgchange -ay 등 수동 | recoverable-normal |
| 최종 mount | 실제 root mount 성공 | switch_root → PID 1 실행 | mount 실패 | shell에서 수동 mount 후 switch_root, 또는 panic 준비 | dual-path |
| Shell 진입 | (initramfs) 프롬프트 | - | 사용자/스크립트 개입 가능 상태 | exit 또는 수동 명령 후 계속, 또는 재부팅 | safety-net |
| 완전 실패 | kernel panic (VFS: unable to mount root) | - | 시스템 정지 | 재부팅 + initramfs 재생성, 외부 복구 미디어 | fatal-early 가능 |

## 설계 반영 포인트

- **Dual Path**: 모든 주요 분기에 성공(진행)과 실패(로그 + 대안)를 동시에 정의.
- **Safety Net**: `(initramfs)` shell을 “실패해도 계속 가능한 명시적 경로”로 등록. PID 0 idle은 이보다 더 아래의 최종 폴백.
- **Memory Phase 연관**: early 단계에서 드라이버 관련 메모리 할당 실패는 fatal 가능성이 높고, normal 이후는 recoverable로 태깅.
- **다음 확장**: 특정 원인(예: NVMe 드라이버 누락)별 상세 명령 시퀀스, 또는 자동 재시도 횟수 제한 추가 가능.

## 상태

- 이 테이블은 `contingency-defined` 및 `static-grounded` (일반적인 Linux 부팅 동작 기반).
- `dynamic-pending`: 실제 부팅 로그나 에뮬레이션으로 확인 필요.
- 실패해도 문서는 계속 확장한다.

버전 0.1. 다음으로 특정 원인별 상세화나 프로토타입 태그 추가 가능.
