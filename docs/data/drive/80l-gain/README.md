# 80L-2 · 실제 뒤축 슬립을 읽는 보정 전이 (2027-01-02)

[이전 80L 실험실/실패 원인](../80l-lab/README.md) 다음 단계. **NSX에서 지속 슬립과 실제 탈출·회복을 함께 관측했지만 제품 물리 인수는 아니다.** Phase 79 후속 확인은 계속 보류한다. 개발 전용 실험만 병합한다. 기존 게임 v1.183.30, 차량·공용 물리·기록·코스·조작은 불변.

[#570](https://github.com/SaehwanPark/drive-lets-drive/issues/570) · [#571](https://github.com/SaehwanPark/drive-lets-drive/pull/571) · [실험 순수 함수](../../../../dev/drift-lab/rear-slide-gate.ts) · [실험 진입점](../../../../dev/drift-lab/experiment.test.ts) · [80L 설계](../../../drift-lab.md)

![실제 궤적·차체 슬립·보정 게인 및 경로 편차](comparison.svg)

## 1. 고정 조건과 후보

M1 Max 실제 `mountainSimulation`, Sport, 정규 순정 사양, CircuitTerrain/Rapier WASM, seed 71, 120 Hz. 직선 150m → R24m 좌 90° → 직선 90m, 아스팔트 폭 12m. 실가속으로 52km/h(실제 52.45–52.57) 진입. 저속 보호 사례는 AE86 30km/h 실제 진입. 위치·속도·요·타이어 힘을 강제하지 않는다. 수동 analog 입력(손제동/드리프트 키 OFF)과 이전 stock 폐루프 그립 원시 입력 재생을 구분한다. `exit`는 곡선 탈출 후 25m까지 전 바퀴 아스팔트 유지; 사람이 직접 플레이하는 감각은 별도다.

게이트는 **이전 실제 물리 틱** 뒤 타이어의 수직하중 가중 절대 횡슬립 각도(각 차량 tire plateau / lateral stiffness로 나눈 비율), 마찰 사용률을 읽는다. 초기 정상 AE86의 비율 ≈0.32, flick에서 0.60 이상을 근거로 0.36–0.62/0.72–0.95의 smoothstep을 곱한다. 50ms attack / 220ms release; 전진 35–45km/h에서 부드럽게 활성화한다. 접지 상실, 접촉·페널티, 비아스팔트, 저속/후진은 순정 복귀; β 16–28°에서 과도한 스핀 보호를 부드럽게 복원한다. 이 수치는 초기 **진단 범위**이며 물리 보증이나 인수 목표 슬립각이 아니다.

| 개발 전용 비교 | 실제 변화 |
| --- | --- |
| stock | 실제 제품 함수 그대로 |
| rear-selective | 현재 axle yaw/side correction 및 rolling recovery yaw 임펄스만 비례 감쇠, 기존 stability 입력 배율도 감쇠. 타이어·조향/코너 지지·rollingDemand 유지 |
| rear-coherent | 위와 함께 rollingGrip·cornerSupport도 비례 감쇠. 타이어 μ·차량 프리셋은 그대로 |
| rear-steering | selective + 실제 앞 조향 clamp 반환값만 원래 운전자 요청 쪽으로 복원. 새로운 조향 입력 없음 |
| rear-directional | selective + 실제 `β × clamp(yawRate/0.25,-1,1)` 부호로 회전 방향의 오버스티어만 부드럽게 인정 |
| rear-onset | directional + 25 ms 필터·제한된 실제 signed β 변화율을 기존 50 ms attack horizon만큼 앞서 읽음. 순수 감쇠율에만 사용, yaw/steer 생성 없음 |

개입은 개발 스테이지의 Vitest mock으로 실제 함수의 반환값/입력 설정에 국한한다. 제품 기능을 우회해 힘을 추가하거나 궤적을 연출하지 않는다. 사용률 >1은 타이어 초과 요구의 피드백이지 마찰타원 밖의 힘을 실제 인가한 것이 아니다.

**진단 기준:** β 절대값 ≥5°, 뒷축 사용률≥0.9, 뒤 타이어 α≥3°, 전진≥8m/s 및 4륜 아스팔트인 연속 틱(1틱=1/120초). 이 초기 수치는 궤적·실패·회복까지 함께 본다. ≥60틱(0.5초)을 탐색 중 실용적인 지속 징후로 삼되, 사람의 드리프트 퀄리티 합격으로 단정하지 않는다.

## 2. 첫 두 후보와 입력 반응 원인

지난 장치의 같은 early-unwind 입력을 사용했다. 실제 접촉을 읽는 새 후보들이 정상 그립 및 저속 구간을 그대로 통과했다. 그러나 최초 입력의 NSX에서 selective로 뒤 회두가 유지되면서 **코스 안쪽을 과도하게 절단**했다. coherent는 완주하지만 유의미한 슬립 지속을 잃었다. 조향 clamp만 별도로 복원한 steering의 NSX도 안쪽 이탈이다.

| 차량/early-unwind | 종료 | 최대 절대 β | 동시 진단 틱 | 최대 경로 편차 |
| --- | --- | ---: | ---: | ---: |
| AE86 stock | 이탈 | 1.44° | 0 | 5.02m |
| AE86 selective | 이탈 | 4.65° | 0 | 5.27m |
| AE86 coherent | 완주 | 3.60° | 0 | 3.72m |
| AE86 steering | 완주 | 4.17° | 0 | 4.17m |
| NSX stock | 이탈 | 1.10° | 0 | 4.95m |
| NSX selective | 안쪽 이탈 | 7.55° | 179 | 4.89m |
| NSX coherent | 완주 | 4.34° | 0 | 3.41m |
| NSX steering | 안쪽 이탈 | 7.00° | 96 | 4.94m |

NSX selective 200틱의 β≈5.70°, yaw≈0.70rad/s, 요구 앞 조향 약 4.7°인데 실제 한 앞바퀴 ≈1.5°; 앞·뒤가 포화됐다. 앞 clamp가 원인 일부로 보였지만 실제 운전자 조향을 복원해도 경로 안쪽 이탈이 유사했다. 따라서 조향 clamp 하나의 결함으로 단정할 수 없다.

다음 **한정 수동 입력 가설**은 118–158틱의 실제 반대 조향(-0.14) 후 더 작은 안쪽 조향이었다. NSX selective는 6.29°/21틱, AE86은 4.72°/0틱에서 **반대로 바깥쪽 이탈**했다. 너무 긴 역조향으로 회두가 일찍 죽었다. 이를 근거로 180–194틱에 짧은 -0.08 counter, 194–260틱 0.30의 완만한 안쪽 입력으로 수정했다. 모든 조건에서 동일한 raw schedule을 적용했다. 경로/차체 자세에 따른 자동 전환은 없다.

| late-counter | 종료 | 최대 절대 β | 동시 진단 틱(초) | 편차 | 최종 β |
| --- | --- | ---: | ---: | ---: | ---: |
| AE86 stock | 이탈 | 1.44° | 0 | 5.00m | 1.22° |
| AE86 selective | 완주 | 5.03° | 1 (0.008) | 3.60m | 0.003° |
| AE86 steering | 완주 | 4.17° | 0 | 2.92m | 0.003° |
| NSX stock | 이탈 | 1.10° | 0 | 4.89m | −0.37° |
| NSX selective | 완주 | 7.13° | **79 (0.658)** | 5.15m | −0.002° |
| NSX steering | 완주 | 7.00° | **76 (0.633)** | 4.94m | ≈0° |

55km/h(실제 55.45)로 올린 AE86의 selective는 4.71°와 2.49m 편차에 정상 탈출했지만 지속 5°는 없었다. steering은 회복 직선에서 이탈했다. R24m의 55km/h 이상은 이미 약 1g에 가까운 횡가속 요구이므로 속도를 올리기만 하거나 기계적 차이를 없애는 접근은 기각한다.

## 3. FF/AWD에 대한 중요한 반례 → 실제 오버스티어 방향 조건

같은 입력으로 EG6, GC8 및 Evo VI 순정과 selective/steering을 대조했다. 세 차 모두 stock도 후보도 이탈했다. **rear utilization/α만 보는 최초 게이트가 세 차에서 (정상 그립은 아니지만) 1까지 열렸음에도 차체 β 절대값은 약 1.8–2°에 불과했다.** GC8 selective의 90틱에는 β≈−0.62°, yaw≈+0.80rad/s, 게이트 1; 이는 몸이 기존 yaw 방향의 오버스티어가 아닌 반대쪽을 향하는 상태다. 최초 게이트를 공용 제품 후보로 인수하지 않는다.

따라서 signed body β×yaw 방향의 실제 움직임을 반영한 directional을 비교했다. FF·AWD의 오개입은 제거되었고 각각 stock과 모든 관측이 정확히 같았다. NSX는 정상 탈출을 유지했고, AE86은 반대로 실제 뒤 슬립이 막히는 초기 구간에 보호가 너무 오래 유지되어 다시 이탈했다. AE86과 NSX의 초기 계측에서 signed β가 7–9°/s로 증가할 때 FF/AWD의 동일 구간은 더 느리고 음수 방향을 오래 유지했다. **실제 signed β의 부드러운 증가율을 보정의 기존 50ms attack horizon만큼 앞서 읽는 onset**을 추가했다. 이는 속도/μ 튜닝이나 차종별 조작이 아니며, 모든 차에 동일한 기준이다.

| 같은 late-counter 입력 | stock | rear-directional | rear-onset |
| --- | --- | --- | --- |
| AE86 FR | 1.44° / 이탈 | 1.45° / 이탈 | 3.84° / 완주, 편차 2.33m |
| NSX MR | 1.10° / 이탈 | 6.43° / 완주, 70틱·0.583s, 편차 4.74m | **7.11° / 완주, 79틱·0.658s**, 편차 5.13m |
| EG6 FF | 1.83° / 이탈 | 순정과 정확히 동일(gate=0) | 순정과 정확히 동일(gate=0) |
| GC8 AWD | 1.96° / 이탈 | 순정과 정확히 동일(gate=0) | 순정과 정확히 동일(gate=0) |
| Evo VI AWD | 2.07° / 이탈 | 순정과 정확히 동일(gate=0) | 순정과 정확히 동일(gate=0) |

**선별 판단:** directional은 MR에서 더 넓은 경로 여유(편차 4.74m)와 0.58초 슬립, onset은 MR 0.66초 및 FR의 정상 탈출을 확보했다. onset NSX는 종료 65.42km/h, 최종 β 약 −0.002° 및 거의 0 yaw; AE86은 종료 57.39km/h, 최종 β≈0°. 그러나 FR은 지속 5°에 미달이고 FF/AWD의 연습 궤적은 부적합한 공통 FR/MR 입력이라는 한계 때문에 별도 차량별 입력 설계가 필요하다. 같은 AWD끼리 실제 체감이 같아야 한다거나 드리프트가 불가능하다는 결론이 아니다.

5종의 52km/h 기존 그립 정상 주행은 directional/onset 모두 **실제 틱별 주행·타이어·임펄스 값 완전 동일**(gate=0). AE86 30km/h 정상 그립 역시 동일. 조작대는 headless, reverse/정차/충돌 후 실도로/키보드·패드 전환과 다양한 코스까지 검증한 것이 아니다. 제품 안정성 보증으로 일반화하지 않는다.

## 4. 인수 판정과 다음 단계

- **L2 부분 달성:** 순정 물리를 그대로 두고 실제 슬립 상태에 반응하는 새 게이트와 NSX의 물리적 지속 슬립·회복 조작이 성립함을 확인했다. onset/directional을 *후속 실험 후보*로 유지한다. 무조건적인 완화/앞조향 clamp 해제/일률적인 band 제거는 제품 채택 기각. 실제 NSX의 안쪽 편차가 가장자리 근처(5.13m; 반폭 6m, 전 바퀴 아스팔트)라 여유 있는 조작 범위 확보가 다음 필수 관문이다.
- **미달:** 실제 FR 지속 슬립, FF/AWD 고유 차량 입력·드리프트 특성, 실전 코스·인간 조작, 기존 안정성 보호 전 범위, 80B 디지털 키 보조 및 80C 경쟁 기록. 차량별 ride/기록·일반 게임의 물리 변경은 하지 않는다.
- 후속은 개발 전용 실제 하루나 대표 코너의 입력/속도·기울기·경로 특성으로 onset과 directional을 검증한다. 방향과 차종의 동작 차이는 실제 물리와 선행 입력으로 설명한다. 실제 코스가 성공한 뒤에는 **보조 OFF 기존 계약을 보존하는 제한된 연습 모드의 제품 물리·기록 경계**를 별도 승인받고, 80B 조작/중단·복구·사람 평가로 전달한다. 비주얼/성능 테스트는 범위 밖. Phase 79 후속과 신규 배경 제작은 이연한다.

## 5. 증거 및 재현

- [summary.json](summary.json): 각 실험 Git SHA와 원시 파일 해시, 전 조건 집계, 정확한 입력·사양 및 관측 해시, 아카이브 보존 여부. 63 쌍의 진입 전 실제 상태와 공통 원시 입력 접두사를 재검증했다. 게이트가 완전 닫힌 33쌍의 결과가 gate 자체의 세 관측 필드 이외에는 모두 일치했다. 마지막 AE86/NSX stock/onset 4건은 코드 정리 뒤 사양·테이프·관측 전체가 정확히 동일했다. 해당 반복은 재현 확인 목적이다.
- [tapes.json.gz](tapes.json.gz): 해시 키로 중복 제거한 각 실제 원시 입력 테이프 및 차 사양. [traces.json.gz](traces.json.gz): 주요 원인분리 실패/후속 채택 후보/정상 기준 32개의 고유 진입 이후 전체 틱. 반복 기준·나머지 케이스는 집계와 해시, 테이프 및 코드로 재현할 수 있다. 압축 총 약 7MB. 원시 로그·준비 자료 삭제. v1.183.30 기존 제품 src tree `2fdd618453984b0fb9b8cf3d322234d484c94c25` 불변.
- 뒤 접지 사용률과 슬립 관측은 게이트의 이전 틱 입력값으로 기록한다(`rearAlphaRatio`, `rearUtilization`). `rearGate`는 해당 현재 틱에 실제 적용된 감쇠율. 기존 물리 통계와 구분한다. signed β/추세 식은 [소스](../../../../dev/drift-lab/rear-slide-gate.ts)에 있다.

재현 (새 파일명, 기존 출력 덮어쓰기 금지; 전체 일반 테스트에 들어가지 않음):

```sh
# 기본: AE86/NSX grip, late-counter, AE86 low 비교 (stock 및 onset)
DRIFT_LAB_STAGE=gain-transition DRIFT_LAB_OUT=artifacts/drift-lab80/recheck.json node_modules/.bin/vitest run --config dev/drift-lab/vitest.config.ts
# 공통 입력 가설 비교: 실제 5종
DRIFT_LAB_STAGE=gain-transition DRIFT_LAB_CARS=ae86,nsx,ff_compact,gc8,evo6 DRIFT_LAB_CASES=grip,low,late-counter DRIFT_LAB_ONLY=stock,rear-directional,rear-onset DRIFT_LAB_OUT=artifacts/drift-lab80/directional-new.json node_modules/.bin/vitest run --config dev/drift-lab/vitest.config.ts
# 이전 실패 조건은 필요할 때만 개별 재현.
# DRIFT_LAB_CASES=unwind,counter,late-counter; DRIFT_LAB_ONLY=stock,rear-selective,rear-coherent,rear-steering
# 단일 대안 속도: DRIFT_LAB_CARS=ae86 DRIFT_LAB_SPEED_KMH=55 DRIFT_LAB_CASES=late-counter DRIFT_LAB_ONLY=stock,rear-selective,rear-steering
```

검증: 변경 dev 파일 ESLint 및 dev TypeScript 컴파일 통과, 고정 물리 실험·동일 접근/테이프와 반복 확인. 사용자 요청대로 무음 headless이며, 제품 파일 및 버전/기록 변경 없음.
