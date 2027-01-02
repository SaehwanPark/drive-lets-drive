# 80L-3 · 하루나 실제 코스에서 조건부 진입 보정 완화

2027-01-02 사용자 결정으로 실제 제품 드리프트 보조까지 연속 진행한다. 이 단계는 제품 물리 변경 **전** 실제 코스 검증이다. [80L-2](../80l-gain/README.md)의 후보를 그대로 옮기는 방식은 실제 하루나에 부족했다. 실제 운전자가 드리프트를 요청한 때에만 기존 elastic corner support를 완화하는 후보가 유효하였다. 보조 미요청 시 기존 보호·기록 물리를 온전히 유지한다.

[#572](https://github.com/SaehwanPark/drive-lets-drive/issues/572) · [#573](https://github.com/SaehwanPark/drive-lets-drive/pull/573) · [관측](summary.json) · [실제 입력과 사양](inputs.json.gz) · [선별 틱](traces.json.gz)

![실제 하루나 위치와 조건별 슬립](comparison.svg)

## 실제 검증과 문제 구분

실제 하루나 v1 내리막 원본 track, 실제 CircuitTerrain/Rapier, 도로 반폭 3m, 실제 경사·충돌·접지 유지. M1 Max, 순정 선별 차량, Sport, seed 71, 120Hz. 실제 출발 정지 후 가속. ‘switchbacks’는 제품 메뉴의 실제 출발 index 2118, 나머지는 실제 풀코스 정본의 개발용 centreline spawn에서 시작. 두꺼운 가상 실험 코스나 차량 위치/속도 강제 주입을 쓰지 않는다. 실험 조향은 진입 outside→inside 고정 raw input, 이후 실제 궤적을 읽는 개발용 운전자가 페달·조향을 수정하여 tape를 만들고 **상품용 보조에는 어떠한 경로 추종도 넣지 않는다**. 이후 다른 후보에 같은 원시 tape를 공급한다.

| 실제 구간 | 관측 및 결론 |
| --- | --- |
| switchbacks 2133–2178(준비구간) 62km/h | 두 차의 stock·이전 onset 최대 β 1.06° 이하. 게이트 0. 정상 주행은 동등. |
| 1970–1995 실제 좁은 헤어핀 42km/h | FR grip은 출구 전 이탈, MR은 완주. 이후 늦은 서비스 브레이크 trail 입력으로 FR도 완주했지만 stock 대비 유의미한 슬립 차이 없음. |
| 2091–2115 중반경 굽이 60km/h | stock 5종 정상 주행 가능. 직선 접근, R 약 30–40m 구간, 이후 점차 완만해짐. 최초 rear-onset 0; NSX의 뒤 접지 사용률≈0.97, 실제 cornerSupport≈0.7, 뒤 복귀 −10.5N·m·s/틱에도 과도한 보호 때문에 β가 반대 방향으로 머무름. |
| 실제 support에 따른 elastic angle을 반영한 진단 | 후륜 α를 stiffness=`1+1.85*support`에 맞춰 정규화하였으나 기존 실제 오버스티어 상태에서만 감쇠하는 방식은 여전히 게이트가 거의 열리지 않았고 drift 미달. |

**원인:** 실험실 52km/h에서는 급조향 때 코너 지지가 약했다. 실제 60km/h에서 기존 코너 지지의 elastic stiffness 증가가 앞/뒤 휠의 각도 및 복귀 경로와 맞물려 의도적인 하중 이동 직후에도 후륜 슬립 형성을 억제했다. 일반 주행의 이 보호를 전역에서 없애는 것은 부적합하다. 명시적인 버튼 요청과 실제 접지/속력 범위에 한정하여 support 이득을 점진 완화하고, 방향·실측 rear slip을 기반으로 필요한 복귀 이득만 감쇠하는 개발용 후보를 비교하였다. 정지·기존 그립·직접 조작 보호 지속.

## 실제 의도 게인 대안

진입을 요청한 180틱의 구간(개발용 입력 버튼 요청), 12틱에서 1까지 완화, release 18틱. 속력 35–45km/h에서도 부드럽게 전이. 접지·비아스팔트·충돌/페널티·저속 이탈 시 즉시 순정. `rear-intent-support`는 cornerSupport만 요청량에 비례 감소, rollingGrip/타이어 μ/모터 force 그대로; 후륜 실측 directional onset에 따른 axle side/yaw, rolling recovery 및 Sport만 감쇠. `rear-intent-band`는 추가로 rollingGrip까지 최대 80%를 완화하는 대조안. 정상 그립용 tape에는 요청하지 않는다.

**2091–2115, 실제 입력 맞춤 비교 (60km/h, 후보 조작·회복 테이프 재생).** 5°/접지 등 연속 진단 지표는 이전과 동일하다.

| 차량 | 동일 band pilot tape stock | intent-support | intent-band |
| --- | --- | --- | --- |
| AE86 FR | β 1.19°, 이탈 | 5.21°, 16틱, 완주 | 5.37°, 34틱, 완주 |
| NSX MR | β 0.91°, 이탈 | 7.67°, 72틱, 완주 | 8.23°, 78틱, 완주 |

band 추가 완화는 NSX 6틱(0.05초), FR 18틱 증가뿐이고 stock의 보호 범위를 더 많이 바꾼다. 따라서 **최소 개입인 intent-support만** 제품 후보로 선별. 이후 support 후보 자신이 생성한 동일 driver tape에서도 아래를 확인하였다.

| 순정 차종 | 정상 그립 (요청 OFF) | 지원 요청 pilot | 최대 절대 β / 지속 틱 | 최대 편차 |
| --- | --- | --- | --- | --- |
| AE86 FR | 틱별 동등 | 완주 | 5.10° / 9 | 0.97m |
| NSX MR | 틱별 동등 | 완주 | 7.64° / 74 (0.617초) | 0.80m |
| EG6 FF | 틱별 동등 | 완주 | 1.91° / 0 | 1.00m |
| GC8 AWD | 틱별 동등 | 완주 | 1.97° / 0 | 0.88m |
| Evo VI AWD | 틱별 동등 | 완주 | 2.10° / 0 | 0.84m |

같은 RAW 테이프의 stock 두 FR/MR만 이탈했고 FF/AWD는 정상 탈출. 후보의 실제 회복 구간까지 네 바퀴 아스팔트, 충돌·페널티 없음; NSX 최종 β≈0.035°, AE86≈0.043°. FF/AWD는 억지 슬립을 일으키지 않았다. 게이트가 접지 한계에서 열릴 수 있으므로 모든 입력에서 동등한 것은 아니며, 명시적 요청 경계를 지켜야 한다. 차종별 최대 슬립/지속 차이는 실제 기구와 입력의 결과이다.

**두 번째 실제 구간 switchbacks 2118 출발, 2133–2178, 62km/h.** support 후보 AE86 6.13°/19틱, NSX 7.29°/26틱, 둘 다 회복까지 완주(최대 경로 편차 0.54/0.71m). 같은 후보 입력의 stock은 둘 다 도로 이탈. 요청이 없는 실제 정상 그립 tape는 두 차 모두 모든 관측 동일.

## 결론과 제품 진입 게이트

사용자가 승인한 연속 진행에 따라 support-only 물리 게인을 제품의 **명시적 드리프트키·버전이 구분된 미기록 솔로 하루나 모드**로 옮길 근거를 확보하였다. 기존 ordinary rollingGrip/타이어 curve/차량 사양/본 물리와 기록은 그대로 보존한다. 기존 v1 연습 재생 및 OFF 경계를 유지한다. 실제 키보드 flick 및 회복은 위 아날로그 수동 테이프와 다른 별도 가설이다. 다음 슬라이스에서 디지털 입력을 실제 제품 파이프라인에 넣어 120Hz로 검증하고, 명시적 시작·중단·반대 조향·직접 입력·접지 취소와 같은 증거를 요구한다. 가짜 슬립·직접 요 충격·자동 페달·코스 정보를 이용한 자동 조향 불허. FR의 지속 5°는 짧고 MR의 0.6초 사례보다 약하다. FF/AWD는 이 입력에서 지속 드리프트 없음. 아직 전체 코스/인간 조작/경쟁 기록/다른 모드 인수 아님.

## 보존 범위

모든 결과의 집계·정확한 입력 및 사양·진입 전 정규화 해시, 원시 파일 해시와 현재 소스 SHA는 summary/inputs에 보존했다. 중요한 실제 원인 분리 및 대표회복은 진입 후 전체 틱으로 압축. 임시 원시 파일만 제거. 기존 제품 src 트리는 `2fdd618453984b0fb9b8cf3d322234d484c94c25`로 동일. 처음 intent-band 비교의 `rearGate`는 arm 전 rear gate이고 마지막 fleet/switchbacks 데이터에서는 실제 적용 gain(arm 곱 이후)과 intentArm을 별도 수집한다. 정상 grip의 raw tape와 상태 전후는 등가 비교. 자체 pilot tape의 재실행 조건이 같으면 모든 틱 동일함을 확인. 브라우저 성능·다해상도/메모리 검증은 하지 않았다.

```sh
DRIFT_LAB_STAGE=haruna DRIFT_LAB_SEGMENT=medium DRIFT_LAB_SPEED_KMH=60 DRIFT_LAB_PILOT=long DRIFT_LAB_PILOT_VARIANT=rear-intent-support DRIFT_LAB_ONLY=stock,rear-intent-support DRIFT_LAB_CARS=ae86,nsx,ff_compact,gc8,evo6 DRIFT_LAB_OUT=artifacts/drift-lab80/new-medium.json node_modules/.bin/vitest run --config dev/drift-lab/vitest.config.ts
DRIFT_LAB_STAGE=haruna DRIFT_LAB_SEGMENT=switchbacks DRIFT_LAB_SPEED_KMH=62 DRIFT_LAB_PILOT=long DRIFT_LAB_PILOT_VARIANT=rear-intent-support DRIFT_LAB_ONLY=stock,rear-intent-support DRIFT_LAB_OUT=artifacts/drift-lab80/new-switchbacks.json node_modules/.bin/vitest run --config dev/drift-lab/vitest.config.ts
```
