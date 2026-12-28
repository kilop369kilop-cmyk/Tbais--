# NUMA / 메모리 존 초기화 연구 노트 v0.1

작성일: 2026-12-28  
성격: early 메모리와 normal 할당자 사이를 잇는 NUMA·존 초기화. 성공/실패와 무관하게 기록하고 계속. 정적 분석.

## 개략 순서

1. 부트로더가 넘긴 메모리 맵(e820 등)을 `setup_arch()`에서 읽는다.
2. memblock이 early 단계의 예약·할당을 담당한다. 일반 `kmalloc`은 아직 없다.
3. ACPI SRAT/SLIT 등이 있으면 NUMA 노드 토폴로지를 구성한다. 없으면 단일 노드(node 0).
4. `build_all_zonelists()`가 노드별 zone(DMA, DMA32, NORMAL, 가능하면 MOVABLE/HIGHMEM) 목록을 만든다.
5. `mem_init()` / `mm_init()` 부근에서 memblock을 buddy 할당자로 넘긴다.
6. 이후 SLAB/SLUB가 작은 객체 할당을 담당한다. 페이지 폴트와 reclaim은 이 이후다.

## Contingency

| 조건 | 성공 경로 | 실패 시 | 태그 |
|------|-----------|---------|------|
| 메모리 맵 파싱 | 사용 가능 RAM 범위 확정 | 맵 손상 → early fatal | fatal-early |
| NUMA 토폴로지 | 노드별 zonelist | SRAT 없음 → 단일 노드로 계속 | recoverable-normal |
| zonelist 구성 | 할당 정책 준비 | zone 불일치 → 제한 노드로 폴백 후보 | contingency-defined |
| memblock → buddy | normal 할당 시작 | 전환 실패 → 부팅 중단 가능 | fatal-early 또는 transitional |
| 노드 간 거리 | 로컬 할당 우선 | 거리 정보 없음 → 균등 폴백 | recoverable-normal |

## Dual Path

- 성공: 맵 → memblock → (NUMA 또는 단일 노드) → zonelist → buddy → SLAB → 이후 드라이버·root 단계.
- 실패: early 맵/전환 실패는 거의 fatal. NUMA 정보 부재는 단일 노드로 계속 가능한 경우가 많다.
- PID 0 idle과 직접 연결되지는 않지만, 할당자가 서야 이후 커널 스레드와 idle 경로의 자료구조가 안정된다.

## 상태

- `static-grounded`: 일반적인 x86 부팅 순서.
- `contingency-defined`: NUMA 부재·존 폴백.
- `dynamic-pending`: 실제 `dmesg`의 NUMA node / zone 로그 대조.

버전 0.1. 다음으로 존별 워터마크·reclaim, 또는 프로토타입 태그와 연결 가능.
