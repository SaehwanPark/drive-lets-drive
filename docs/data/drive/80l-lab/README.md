# 80L 첫 물리 실험실 · L0/L1 인수, L2 부분 진단 (2027-01-02)

사용자 결정으로 Phase 79 후속 체감 평가를 이연하고 Phase 80부터 재개했다. **개발 전용 장치·관측과 실패 원인 분리만 병합한다.** 게임 v1.183.30의 물리·기록·조작·코스·배경은 그대로다. 어시스트 키를 켠 지속 드리프트나 퀄리티 인수는 아니다.

[설계](../../../drift-lab.md) · [조작/인수 명세](../../../keyboard-drift.md) · [실험 코드](../../../../dev/drift-lab/experiment.test.ts) · [#568](https://github.com/SaehwanPark/drive-lets-drive/issues/568) · [#569](https://github.com/SaehwanPark/drive-lets-drive/pull/569)

## 고정 조건과 근거

M1 Max에서 실제 `mountainSimulation`(Sport, 순정 차량, Rapier WASM, CircuitTerrain/CircuitGrip)을 120 Hz로 실행했다. 평탄 아스팔트, 150 m 가속 직선 → R24 m 90° 좌곡선 → 90 m 회복 직선, 도로 폭 12 m. 출발은 실제 주행으로 속도를 얻고 진입 7.5 m 전부터 개입한다. 목표 52 km/h; entry s=140, apex=158.844, exit=177.688, 회복 판정 s≥202.688 m. 손제동·드리프트 보조 OFF, 수동 analog raw input; 디지털 키보드 보조/인간 운전은 아직 평가하지 않았다. Seed 71. 모형 물리 엔진이나 위치/속도 강제 조정 없음.

- [summary.json](summary.json): 모든 실험의 SHA, 각 원시 출력의 SHA256, 분리 관측 및 집계. 런타임 소스 트리는 전 실험에서 `2fdd618453984b0fb9b8cf3d322234d484c94c25`로 동일하다.
- [observations.json.gz](observations.json.gz): 각 조건의 전체 raw 입력 테이프, 실제 순정 사양과 seed, 진입 이후 모든 틱의 관측; 정확히 같은 기준 재생 한 건만 중복 제외. 압축된 데이터(약 4 MB), 원시 JSON 반복 전체와 준비 과정 기록은 제거.
- [comparison.svg](comparison.svg): 실제 위치 궤적, signed β, 뒤축 사용률, 실제 복귀 요 임펄스의 같은 시간축. 진입·정점·탈출 표식은 실제 중심선 위치.
- 조건은 진입 전 관측 해시가 같고, 비교 쌍은 종료까지 같은 입력을 받는다. 기준 flick 재생 전체의 직렬화 해시도 동일했다. JSON에서 -0과 +0을 같은 값으로 직렬화하는 것을 고려한 비교다.
- β는 실제 차체 전후/횡속도에서 얻은 슬립각, 휠 α·κ·Fx/Fy·하중·접지 사용률과 구별한다. 사용률 >1은 실제 마찰타원 밖의 힘이 아니라 타이어 모델의 초과 요구 피드백이다. 요 임펄스는 실제 tire impulse와 direct yaw의 구분이며 N·m·s/틱. 제동 demand와 실제 종력은 별도다. 기타 direct yaw는 AE86의 경우 Sport 안정화이며 차종에 따라 lift-off 경로도 포함될 수 있다. β≥5°, 뒤축 사용률≥0.9, 뒤 α≥3°, 전진≥8 m/s, 네 바퀴 아스팔트의 동시 지속 시간은 현 초기 **진단 지표**일 뿐 합격 기준이 아니다.
- `left-asphalt`: 한 바퀴라도 아스팔트 이탈 또는 경로·접지 이탈 시 즉시 중단. `tape-end`는 종료까지 충분한 입력을 확보하지 못했다는 뜻이지 충돌/완주 성공이 아니다. `exit`는 코드상 탈출+25m 도달이며 사람 체감은 입증하지 않는다.

## 1. 순정 AE86 기준과 동일 입력 원인분리

| 조건 | 종료 | 최대 절대 β (°) | 뒤 α 최대 (°) | 동시 진단 지속 | 종료 s (m) |
| --- | --- | ---: | ---: | ---: | ---: |
| 순정 그립(폐루프 경로) | 정상 탈출 | 1.32 | 2.10 | 0 | 202.76 |
| 순정 수동 flick | 정상 탈출 | 1.53 | 4.39 | 0 | 202.79 |
| 순정 trail brake | 이탈 | 1.57 | 4.41 | 0 | 166.03 |
| flick: 뒤 복귀 yaw 제외 | 이탈 | 1.44 | 5.14 | 0 | 169.40 |
| flick: 앞 조향 clamp 제외 | tape-end | 1.58 | 4.41 | 0 | 202.06 |
| flick: axle side/yaw + 뒤 복귀 제외 | 이탈 | 2.55 | 7.06 | 0 | 172.52 |
| flick: rolling band 50% | tape-end | 1.56 | 4.66 | 0 | 202.50 |
| flick: rolling band 제외 | 이탈 | 2.36 | 6.95 | 0 | 172.47 |
| flick: band + corner support 제외 | 이탈 | 2.44 | 6.97 | 0 | 171.02 |
| flick: 위 + Sport stability 0 | 이탈 | 5.16 | 10.11 | 16틱 / 0.133s | 170.53 |
| flick: 위 + 뒤 복귀도 제외 | 이탈 | 5.19 | 10.11 | 34틱 / 0.283s | 165.31 |

band 개입은 **진입 이후** 35–45 km/h 매끈한 속도 전이로 원래 rollingGrip을 감쇠하는 진단용 변형이다. 타이어 μ를 조작하지 않는다. corner support는 stiffness와 steeringGrip에 동시에 영향을 준다. 표의 변경은 vi.mock을 통해 원래 함수를 호출하되 해당 반환값만 수정하거나 stability 입력을 0으로 설정하는 실험이다. 제품에서 값 삭제를 제안하는 것이 아니다.

**원인 확인:** 순정 flick에서 뒤 α 최대 부근(틱 1469, s≈142.1m)은 타이어 yaw 약 +8.67 N·m·s, 뒤 복귀 −20.26 N·m·s였다. 두 앞 타이어 역시 포화되어 있었다. 순정 flick 전체에서 별도 axle yaw와 side 값은 0이었다. 그러나 뒤 복귀를 제외한 틱 1473에는 side 보정 약 −11.71 N·s와 Sport 직접 요 −4.06 N·m·s가 새로 개입했다. 단순 복귀 제거나 steer clamp 해제는 정상 슬립으로 이어지지 않았다. 앞/뒤가 동시에 포화되고 지지 보정, 자세 안정화, 복귀가 서로 상호작용하므로 키 입력 자동화만 바꾸는 방법은 근거가 부족하다. band 및 support와 Sport를 함께 제거했을 때 슬립이 커졌지만 원래 테이프로 도로를 벗어났다. 저속으로 감속되자 rolling 복귀가 다시 작동할 수 있었으며 이 경로까지 제거해도 완주하지 못했다.

## 2. 조향 해제 타이밍의 한정 재실험

첫 실험의 안쪽 조향 유지가 너무 길고 앞 타이어도 포화되었다. 같은 진입과 외측→내측 flick 이후 85틱부터 조향 0.4, 126틱부터 0.05로 미리 풀고 단계적으로 재가속하는 하나의 대안 입력(`early-unwind`)을 비교했다. 실제 값은 [unwind 함수](../../../../dev/drift-lab/experiment.test.ts)에 있다. 차량 물리나 조향을 자동으로 구동하는 후보가 아닌, **고정 수동 입력 가설**이다.

| AE86 같은 대안 테이프 | 종료 | 최대 절대 β | 뒤 α 최대 | 경로 최대 편차 | 종료 속도 |
| --- | --- | ---: | ---: | ---: | ---: |
| 순정 | 이탈 s=184.33m | 1.44° | 4.39° | 5.02 m | 56.80 km/h |
| band + support + Sport 안정화 제외 | 정상 탈출 | 4.84° | 8.57° | 2.20 m | 55.82 km/h |
| 위 + 복귀 yaw 제외 | 정상 탈출, 관측 동일 | 4.84° | 8.57° | 2.20 m | 55.82 km/h |

정상 회복(최종 β≈0° / 요율≈0)과 일시 유의미한 슬립을 얻었다. 그러나 진단의 5° 동시 지속은 0틱이다. 마지막 둘의 궤적·타이어·수치는 동일하며 이 입력에서는 복귀 yaw가 실제로 작동하지 않았다. 그러므로 복귀 제거가 추가로 필요하다고 주장할 수 없다.

## 3. 대표 차종의 동일 입력 가설(차량별 stock vs 격리)

AE86과 같은 early-unwind 일정, 각 차의 실제 가속으로 얻은 개별 진입 상태와 공통 입력 접두사. stock/격리 각 1회. 서로 다른 차량에 최적화한 시도나 균형 기준이 아니다. NSX의 차체 슬립과 회복은 긍정적인 첫 관측이나 공통 보정 제거를 양산 채택할 근거는 아니다.

| 차량 | 구동 | stock 최대 절대 β / 종료 | band+support+Sport 제외 최대 절대 β / 종료 | 동시 진단 지속 (격리) |
| --- | --- | --- | --- | ---: |
| EG6 (ff_compact) | FF | 1.83° / 이탈 | 2.22° / 이탈 | 0 |
| AE86 | FR | 1.44° / 이탈 | 4.84° / 탈출 | 0 |
| NSX | MR | 1.10° / 이탈 | 5.88° / 탈출 | 36틱 / 0.30s |
| GC8 | AWD | 1.96° / 이탈 | 2.30° / 이탈 | 0 |
| Evo VI | AWD | 2.07° / 이탈 | 2.46° / 이탈 | 0 |

NSX 격리 후 경로 최대 편차 2.81m, 최종 β 약 −0.002°, 66.19 km/h. NSX는 FR과 다르게 회두 반응이 나타났으나, 이 결과를 실제 차의 절대 물리·그립 우위·AWD 차종간 인지 가능한 차이의 증명으로 과대해석하지 않는다. GC8/Evo/EG6에는 기존과 대안 모두 동일한 AE86 입력 가설이 맞지 않았다. 차량별 실제 파라미터와 속도에 맞는 조작을 별도 설계해야 한다.

## 판정과 다음 단계

- L0: 실제 제품과 격리된 재사용 실험실, 트랙/순정 차량/고정 입력·재현 경계 인수. L1: 관측 및 동일 접근의 검증, 타이어/보정의 개별 순간 적용값 확보. 초기 시작 인덱스가 도로 가장자리였던 준비 실험과 짧은 고정 테이프는 기각했고 계측을 수정했다.
- L2: 단일 보정 제거는 기각. **저속 주행에서 과도한 보정 경로의 상호작용과 입력 해제 타이밍**은 구체적인 원인 가설로 채택하되, 현재 실험 후보는 모두 제품 채택 보류. MR의 0.30s 슬립은 긍정적이지만 지속 드리프트·회복 가능한 제어 범위·다양한 차량·그립 보존은 미입증이다.
- 다음에는 수동 OFF 상태에서 저속/정상 코너의 기존 보호와 빠른 주행 중 실제 뒤 접지 손실을 구분하는 가설을 세우고, 앞뒤 타이어 포화의 차이를 반영해 **연속적인 게인 전이**를 격리 비교한다. stock보다 유의미하게 자연스러운 회두/제어 가능한 슬립이 유지되는지 AE86·NSX와 대표 FF/AWD에서 확인한다. 실제 순정 사양과 개연성 있는 입력으로 차량 문법을 유지할 것. 강제 yaw·가짜 슬립·단순 전역 안정화 OFF 불허. 통과하면 별도 승인 아래 80B/실제 하루나·기록 인수를 진행한다.
- Phase 79는 사용자 지시대로 이연, 신규 배경 작업 없음. 공용 물리·차량·기록·경쟁·배포 변경 없음. L3/80C 미착수. 주행 느낌, 완전한 조작 보조·드리프트 밸런스는 별도다.

## 재현

개발 전용 단일 실험 설정을 사용한다. `artifacts/drift-lab80/` 내부의 신규 파일만 출력한다 (덮어쓰기 방지). 현재 결과는 `summary.json`의 정확한 커밋에 매핑한다. 아래는 전체 장치 구현 이후 같은 실험을 다시 수행하는 방법이다.

```sh
# 기존 작업 결과 경로를 보존한 뒤 새 lab 경로로 실행
node_modules/.bin/vitest run --config dev/drift-lab/vitest.config.ts
DRIFT_LAB_STAGE=variants DRIFT_LAB_PRIMARY=flick DRIFT_LAB_OUT=artifacts/drift-lab80/variants.json node_modules/.bin/vitest run --config dev/drift-lab/vitest.config.ts
DRIFT_LAB_STAGE=variants DRIFT_LAB_PRIMARY=flick DRIFT_LAB_ONLY=combined-axle-recovery,band-half,band-off,band-support-off,band-support-stability-off,band-support-stability-recovery-off DRIFT_LAB_OUT=artifacts/drift-lab80/interaction.json node_modules/.bin/vitest run --config dev/drift-lab/vitest.config.ts
DRIFT_LAB_STAGE=variants DRIFT_LAB_PRIMARY=flick DRIFT_LAB_TAPE=early-unwind DRIFT_LAB_ONLY=stock,band-support-stability-off,band-support-stability-recovery-off DRIFT_LAB_OUT=artifacts/drift-lab80/unwind.json node_modules/.bin/vitest run --config dev/drift-lab/vitest.config.ts
DRIFT_LAB_STAGE=representative DRIFT_LAB_CARS=ff_compact,nsx,gc8,evo6 DRIFT_LAB_OUT=artifacts/drift-lab80/fleet.json node_modules/.bin/vitest run --config dev/drift-lab/vitest.config.ts
```

검증: 해당 dev 코드 ESLint, `tsc -p tsconfig.dev.json --noEmit`, 선택한 실험의 재현/동일 접두사 검증 통과. 제품 소스와 에셋의 Git tree 변경 없음. 브라우저, FPS, 메모리, 다해상도 테스트는 범위 밖이다.
