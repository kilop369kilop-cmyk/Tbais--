# Memory-Driver-Root Focused Kernel — 설계 노트 (v0.1)

작성일: 2026-12-27  
성격: 이전 Grok Adaptive / GFF / Contingency 커널 개념을 확장. 메모리 할당, 드라이버 초기화, root/PID1 전환에 초점을 맞춘 연구·모델링 커널. 기존 저장 파일을 덮어쓰지 않는 신규 노트.

## 정의

이 커널 모델은 Linux 부팅 흐름에서 “메모리 관리자가 언제부터 사용 가능한가”, “드라이버가 언제 로드되어 root를 찾을 수 있게 하는가”, “PID 1이 어떻게 만들어지고 실제 init으로 이어지는가”를 핵심 축으로 삼는다. 연구용·정적 모델링이며 실행 바이너리가 아니다.

## 핵심 축

### 1. 메모리 할당 계층
- Early 단계: 제한된 early allocator / 고정 매핑 (부팅 초반, 페이징 완전 정착 전).
- Normal 단계: `start_kernel` 이후 페이지 할당자, SLAB/SLUB, vmalloc 등.
- 적응: 할당 실패 시 재시도, 폴백 위치, 로그, 또는 최소 기능으로 계속 진행하는 contingency.

### 2. 드라이버·장치 초기화
- 내장 드라이버 vs 모듈(initramfs에서 로드).
- 버스 프로브 → 드라이버 바인딩 → 장치 등록 순서.
- root 장치를 찾기 위해 필요한 스토리지/FS 드라이버를 initramfs가 제공하는 구조.
- 실패 시: 특정 드라이버 누락 → initramfs 내 디버그 shell 또는 지연 재시도.

### 3. Root / PID 1 전환
- 커널이 `kernel_init` 작업을 만들고, 그 작업이 후보 init을 순서대로 시도.
- early userspace(initramfs /init)가 있으면 그것이 먼저 root를 준비하고 switch/pivot.
- 없으면 `prepare_namespace()`가 root= 해석 후 마운트.
- “시스템 뿌리” 계정/프로세스는 이 전환 이후 사용자 공간에서 본격적으로 동작.

## Contingency 예시 (요소 기반)

1. 메모리 할당자 초기화 실패 → early 제한 모드 + panic 준비.
2. 필수 스토리지 드라이버 부재 → initramfs 유지 + 사용자 개입 대기.
3. root 장치 probe 타임아웃 → rootdelay/rootwait 적용 또는 대체 장치.
4. init 후보 모두 실패 → 커널 panic (기존 분석과 동일).
5. pivot/switch 실패 → 이전 rootfs 유지 + 로그.

## 구성 모듈 (연구용)

- Memory Phase Tracker: early vs normal 할당 가능 시점 기록
- Driver Dependency Graph: root 마운트에 필요한 드라이버 의존성 (정적)
- Root Transition Simulator: 조건부 분기 그래프 (initramfs 유무, init= 지정 등)
- Evidence Logger: 상태 태그 + 소스 경로 참조

## 버전

`0.1`: 핵심 역할 검증 노트와 이전 부팅 분석을 결합한 신규 설계. 기존 저장본과 분리.
