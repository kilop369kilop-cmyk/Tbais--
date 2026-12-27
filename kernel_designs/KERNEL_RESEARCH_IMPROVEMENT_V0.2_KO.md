# 커널 연구·개선 노트 v0.2 — 계속 진행 (성공/실패 모두)

작성일: 2026-12-27  
성격: 이전 설계(Grok Adaptive, GFF, Contingency, Core Roles, Memory-Driver-Root)를 이어서 연구·수정. 검증 결과가 성공이든 실패든 기록하고 다음 단계로 진행. 정적 분석 중심, 동적 실행 없음.

## 1. 이번 라운드에서 확인·보강한 점

### Early 메모리 할당
- `start_kernel()` 이전/초반에는 일반 `kmalloc`/`vmalloc`이 없다.
- `setup_arch()` 단계에서 memblock(또는 이전 bootmem)과 early fixed mapping, `early_ioremap` 등을 사용한다.
- `mm_init()` / `mm_core_init()` 이후 페이지 할당자(buddy)와 SLAB이 본격 동작한다.
- 연구 포인트: early 단계 실패는 거의 항상 fatal. normal 단계 이후 실패는 contingency(재시도, 제한 모드, 로그)로 다룰 수 있다.

### PID 0 / Idle Task
- PID 0은 사용자 프로세스가 아니다. 부팅 시 커널이 만든 첫 태스크(`init_task`)이며, 이후 각 CPU의 idle task가 된다.
- 멀티코어: CPU마다 `swapper/N` 형태로 존재, 모두 PID 0.
- 동작: 해당 CPU에 runnable 태스크가 없으면 스케줄됨 → 할 일 확인 → 없으면 HLT/MWAIT 등으로 CPU를 대기시켜 전력 절약 → 인터럽트에 깨어남.
- PID 1과 PID 2의 PPID가 0인 이유: 커널이 직접 생성했음을 표시.
- 설계 반영: Adaptive Kernel의 스케줄러 계층에 “idle은 항상 존재하며 실패하지 않는 최하위 경로”로 명시.

### Initramfs / Root 전환 실패 경로
- 흔한 실패: 드라이버 누락, UUID 불일치, 파일시스템 dirty, LVM/crypt 미활성화.
- 결과: `(initramfs)` shell로 떨어지거나 kernel panic.
- 복구 가능 경우: fsck, blkid로 UUID 확인, 수동 mount 후 switch_root, 또는 재부팅 후 initramfs 재생성.
- Contingency 보강: “실패해도 계속”을 위해 initramfs shell을 명시적 안전 경로로 등록. 성공 경로와 실패 경로를 둘 다 그래프에 남긴다.

## 2. 추가 수정 제안 (기존 설계에 반영 가능)

1. **Memory Phase Tracker** 강화  
   - early (memblock / early_ioremap)  
   - transitional (`mm_init` 직전후)  
   - normal (buddy + SLAB)  
   각 단계에서 실패 시 상태 태그(`fatal-early`, `recoverable-normal`)를 붙인다.

2. **Idle / PID 0 Registry**  
   - CPU별 idle task 생성 시점과 전력 절약 루프를 기록.  
   - “할 일이 없을 때의 기본 동작”을 항상 성공으로 간주하고, 다른 contingency의 최종 폴백으로 사용.

3. **Success/Failure Dual Path**  
   - 모든 주요 분기(드라이버 로드, root probe, init 후보)에  
     - 성공 시 다음 단계로 진행  
     - 실패 시 로그 + 대안(shell, delay, 제한 모드, panic 준비)  
     를 동시에 정의. 검증이 실패해도 문서는 계속 확장.

4. **정적 vs 동적 상태**  
   - `static-grounded`: 소스 경로·함수 존재 확인  
   - `contingency-defined`: 실패/성공 시나리오 명시  
   - `dynamic-pending`: 실제 부팅·에뮬레이션 필요  
   실패해도 다음 연구로 넘어간다.

## 3. 다음 계속할 작업

- 특정 실패 시나리오(예: 스토리지 드라이버 부재 + initramfs shell)에 대한 상세 contingency 테이블.
- Python 프로토타입에 early/normal 메모리 키워드와 idle 관련 태그 추가.
- GFF Firmware Fusion에 “idle은 아키텍처 독립적 안전망”으로 연결.
- 또 다른 초점(인터럽트 초기화 순서, 또는 NUMA/메모리 존) 노트 생성.

버전 0.2: 연구와 수정 계속. 검증 성공/실패와 무관하게 기록하고 진행.
