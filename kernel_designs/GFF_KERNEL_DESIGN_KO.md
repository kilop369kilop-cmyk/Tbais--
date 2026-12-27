# GFF Kernel — Generalized Firmware Fusion Kernel 설계 노트 (v0.1)

작성일: 2026-12-27  
성격: 다양한 펌웨어/부트로더 환경에서 부팅 프로토콜을 유연하게 융합하는 개념적 커널 모델. Linux 7.2.8 x86 분석에서 확인된 다중 진입 경로와 조건부 초기화를 출발점으로 삼음.

## 제품 정의

GFF Kernel은 단일 고정 부팅 경로를 가정하지 않고, Legacy BIOS, UEFI, 64-bit direct protocol, 그리고 잠재적 하이브리드 환경을 하나의 융합 프레임 안에서 처리하는 설계다.  
“커널”은 여기서 실제 스케줄러/메모리 관리자를 포함한 풀 운영체제 커널이 아니라, 펌웨어 인계 → 커널 진입 → 초기화 분기까지의 유연한 핸드오프 계층을 의미한다. 연구·모델링·정적 분석 용도로 시작하며, 실행 가능한 구현은 후속 단계로 분리한다.

## 핵심 관찰 (Linux 7.2.8에서)

- 진입 방식은 하나가 아님: real-mode setup (`main()` in boot/main.c), 64-bit protocol entry (`+0x200`), compressed `startup_64` 등.
- 부트로더는 단순 복사 이상이 필요: boot_params 준비, CPU 모드, paging, identity map, GDT, interrupts disabled 등 조건 충족.
- 압축 해제와 초기화는 assembly + C 함수로 역할 분담 (`extract_kernel` → `decompress_kernel`).
- 이후 경로는 조건부: initramfs 유무, early userspace 존재, `prepare_namespace()` 호출 여부.

## GFF 고유 설계

### 1. Firmware Fusion Layer
- 입력으로 가능한 펌웨어 유형을 열거하고, 각각에 대해 필요한 handoff 구조를 정규화.
- 공통 추상화: `NormalizedBootContext` (boot_params 동등 구조, command line, optional initrd 포인터, CPU state snapshot).
- 융합 규칙: 특정 펌웨어가 제공하는 정보를 다른 경로에서 요구하는 형태로 매핑하거나, 부족한 경우 안전한 기본값 + 로그.

### 2. Protocol Flexibility
- Legacy BIOS 경로와 64-bit/UEFI 경로를 병렬로 모델링.
- 전환점(예: `go_to_protected_mode`, paging level 조정)에서 실패 시 폴백 경로를 명시.
- 5-level paging, 메모리 암호화, KASLR 관련 재배치를 “필수”가 아닌 “조건부 적응”으로 취급.

### 3. Contingency Fusion
- 각 펌웨어 유형별로 최소(가장 제한된 하드웨어), 정상, 최대(최신 기능 활용) 시나리오를 정의.
- 요소 수에 따라 자연수 개의 대응안 생성 후, 하나의 적응적 시퀀스로 합성.
- 예: root device probe 실패 시 → initramfs 내 임시 root 유지 → 사용자 개입 대기 또는 기본 shell.

### 4. 상태 및 증거
- `fused-modeled`: 여러 프로토콜을 하나의 모델로 통합
- `protocol-specific`: 특정 펌웨어에만 해당
- `static-grounded`: 소스 트리 대조로 확인
- `dynamic-pending`: 실제 부팅 테스트 필요

## 구성 (연구용 프로토타입 방향)

- Firmware Profile Registry: BIOS / UEFI / hybrid 프로파일
- Handoff Normalizer: boot_params 등 구조를 공통 형태로 변환
- Stage Fusion Engine: 부팅 단계별 조건부 분기 그래프
- Contingency Synthesizer: 다중 시나리오를 단일 실행 가능 시퀀스로 결합 (개념)
- Report Generator: Markdown / JSON으로 융합 결과와 미검증 항목 출력

## 다음 단계 제안

1. 구체적인 펌웨어 유형 2~3개에 대한 handoff 차이 테이블 작성
2. `startup_64` / `extract_kernel` 구간에 대한 fusion 규칙 상세화
3. Python 기반 정적 분류기: 소스 주석·함수명으로 프로토콜 경로 태깅 (실행 없음)
4. 격리 에뮬레이터에서 검증 가능한 최소 시나리오 정의

## 버전 상태

`0.1`: Linux 7.2.8 부팅 경로 분석과 CFGPT 스타일 연구 커널 개념을 결합해 Firmware Fusion 계층을 정의. 빌드·실행·동적 검증은 범위 밖.
