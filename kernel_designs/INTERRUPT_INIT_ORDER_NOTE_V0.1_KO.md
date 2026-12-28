# 인터럽트 초기화 순서 연구 노트 v0.1

작성일: 2026-12-28  
성격: 부팅 중 인터럽트 관련 초기화 순서를 정리. 정적 분석 기준.

## 주요 순서 (x86 기준 개략)

1. 부팅 초반: 인터럽트 비활성화 상태 (`local_irq_disable`, `early_boot_irqs_disabled`).
2. `setup_arch()` 내 아키텍처별 early 설정 (APIC, IOAPIC 등 일부).
3. `trap_init()`: 예외 핸들러, IDT 설정. 이 이전 예외는 fatal.
4. `mm_init()` 이후 등 메모리 준비.
5. `init_IRQ()` / `irqchip` 초기화: 인터럽트 컨트롤러 설정.
6. `time_init()` / `tick` 관련: 타이머 인터럽트 준비.
7. `rest_init()` 전후: 스케줄러와 함께 인터럽트 활성화 가능 시점.
8. 이후: 장치 드라이버가 자신 인터럽트를 등록 (`request_irq` 등).

## Contingency 포인트

- early 단계 인터럽트/예외 실패: 거의 항상 fatal (복구 어려움).
- `trap_init` 이후: 일부 예외 처리 가능.
- 드라이버 인터럽트 등록 실패: 해당 장치 기능 제한 또는 재시도 가능 (recoverable-normal 후보).
- Dual Path: 인터럽트 컨트롤러 초기화 성공 → 정상 진행 / 실패 → 로그 + 제한 모드 또는 panic 준비.

## PID 0 연관

- Idle task는 인터럽트에 의해 깨어나는 구조. 인터럽트 초기화가 끝나야 idle 루프가 정상 동작.

## 상태

- `static-grounded` (일반적인 부팅 순서).
- `contingency-defined` (실패 시 동작 후보).
- `dynamic-pending` (실제 로그·트레이스 필요).

버전 0.1. 다음으로 특정 아키텍처 상세 또는 드라이버 인터럽트 등록 실패 시나리오 확장 가능.
