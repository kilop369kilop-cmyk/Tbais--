# Adaptive Kernel 설계 반영 포인트 v0.3 (Contingency 통합)

작성일: 2026-12-28  
성격: 지금까지의 연구(드라이버 시나리오, 인터럽트, 시간, PID 0, early/normal 메모리)를 Adaptive Kernel 설계에 반영할 수 있는 포인트를 정리. 오류가 생겨도 성공해도 계속 기록.

## 반영 제안

1. **스토리지 드라이버 프로브 계층**  
   NVMe / Virtio / AHCI 비교 테이블을 기반으로 환경별 드라이버 집합 프로브 단계를 추가.  
   성공: 장치 인식 → root 후보 생성.  
   실패: shell safety net으로 진입 (dual path).

2. **Memory Phase Tracker 강화**  
   early (memblock) / transitional / normal (buddy+SLAB) 태그를 모든 주요 단계에 부착.  
   early 실패 → fatal-early 태그.  
   normal 이후 실패 → recoverable-normal + contingency.

3. **Idle / PID 0 최종 폴백**  
   모든 contingency 경로의 최하위에 “PID 0 idle은 항상 존재”를 명시.  
   인터럽트와 시간 초기화가 끝나야 idle이 정상 동작함을 연결.

4. **인터럽트 · 시간 초기화 Dual Path**  
   인터럽트 컨트롤러와 시간 소스 초기화에 성공/실패 분기를 추가.  
   실패 시 제한 모드 또는 로그 후 계속 시도.

5. **상태 태그 통일**  
   모든 노트에 `static-grounded`, `contingency-defined`, `dynamic-pending`을 일관되게 사용.  
   검증 결과가 성공이든 실패든 태그만 업데이트하고 문서는 계속 확장.

## 다음 계속할 작업 후보

- Python 프로토타입에 위 태그(드라이버 시나리오, memory phase, idle) 추가.
- NUMA / 메모리 존 초기화 노트.
- 기존 GROK_ADAPTIVE_KERNEL_DESIGN에 이 내용을 반영한 새 버전 파일 생성.

버전 0.3. 오류/성공과 무관하게 계속.
