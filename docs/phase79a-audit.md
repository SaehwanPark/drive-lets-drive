# 79A · 같은 코너에서 무엇을 다르게 운전해야 하는가

[승인 기준](vehicle-handling-rebalance.md) · [감사 원본 v1.171.0](https://github.com/SaehwanPark/drive-lets-drive/tree/78299290d671a30ff30f8b8980bd9822a8d5632d) · 2026-12-30 UTC. 아래 소스 경로와 수치는 모두 이 커밋 기준이다. #413–417·#453–459의 내부 시연 인수 이후 첫 조사다. FH6는 조작 경험 참조에 한정한다. 실기 동등성·사용자 선호·운전 체감은 미확인이다.

**판정** 두 AWD는 이미 다른 궤적을 그린다. GC8 입력을 그대로 쓰면 Evo의 출구 횡위치가 GC8과 1.344 m 벌어지지만 50 m 뒤에는 오히려 Evo가 중앙선에 가깝다. 가속을 누르기 전부터 상태가 달라진다. 어느 차가 더 잘 도는지, 어떤 기구가 원인인지, 운전자가 조향을 얼마나 바꿀지는 이 결과로 확정할 수 없다.

## 실차와 프리셋

링크의 공표·카탈로그 수치와 기존 [산길 자료](haruna-cars.md)·[기록차 자료](legends-reference.md)를 구별했다. 실차를 직접 계량하지 않았다. 게임 수치는 [일반차](../src/shared/presets.ts), [스포츠](../src/shared/mountain-cars.ts), [Legends](../src/shared/circuit/legends.ts)의 설정이다. 마지막 열은 후속 검증 가설이다.

| ID와 기준차 | 실차 근거 및 남은 차이 | 게임에서 확인할 운전 판단 |
| --- | --- | --- |
| ff_compact · 일본 1991.09 E-EG6 SiR 3도어 5MT | [Honda](https://www.honda.co.jp/factbook/auto/CIVIC/19910910/cv91-028.html) 1040 kg, [기존 대조](data/av/civic-414/reference.md) B16A 16 kgf·m, 축거 2570 mm. 게임 1220 kg, 260 Nm, 2560 mm, 6단 | 제동 해제 뒤 앞바퀴가 조향과 구동을 나눈다. 가속을 늦추거나 조향을 더 풀 때 곡률과 전륜 슬립이 어떻게 달라지는가 |
| ae86 · 일본 1983.05 E-AE86-FCMVF Trueno 3도어 GT APEX 5MT | [Toyota](https://www.toyota.co.jp/jpn/company/history/75years/vehicle_lineage/car/id60009032/index.html) FR 2400 mm, 중량 1215 kg 표기. [별도 카탈로그](https://response.jp/assistance/catalog/model/TO/S083/F001/M001/G001/) 기반 게임 940 kg, 149 Nm, 앞 53%·CG 0.48 m 추정. 중량 정의 재확인 | 제동으로 잃은 속도를 만회할 때 단수 선택과 후륜 슬립, 보정 조향의 관계 |
| nsx · 일본 1990.09 E-NA1 5MT | [Honda](https://www.honda.co.jp/factbook/auto/NSX/19900913/ns90-036.html) 1350 kg, 가로 V6, 앞 205/50ZR15·뒤 225/50ZR16. 게임 앞 42%는 1인 탑승 자료 기반, CG 0.46 m 추정 | S자 반전 지연과 정점에서 페달을 놓았다가 다시 밟을 때 후축 하중·요 복귀 |
| r32 · 일본 1989.08 E-BNR32 GT-R 5MT | [Nissan](https://www.nissan-global.com/EN/HERITAGE_COLLECTION/skyline_gt-r_1989.html) 1430 kg, RB26DETT·ATTESA E-TS. 게임 앞 59%·CG 0.51 m 추정, 4륜 조향 생략 | 후륜 슬립 뒤 전륜 개입 시점과 페달 해제 후 복귀, 다음 턴인 조향량 |
| rr_classic · 1992 964 Carrera RS 3.6 Basic 5MT | [#448 기준차와 자료 C·D·F](data/av/cars-417/rr_classic/reference.md) 1220/1230 kg 조건 불명, 2272 mm, 325 Nm. 게임 1260 kg, 2540 mm, 405 Nm, 6단 | 뒤 엔진 차량의 감속 진입과 재가속 접지, 리프트 후 요 잔류를 분리한다. 기존 추가 후륜 감속 효과를 먼저 분리할 수 있어 RR 대표로 선택 |

일반차 두 대는 외형 기준차와 물리 사양의 차이가 크다. 질량만 교체하면 감속·기어·접지·바퀴 위치가 따로 바뀐다. #460에서 차축과 시각 가이드 호환, 부품·기존 ID를 포함해 적용 범위를 정한다.

### 상시 AWD 두 대의 차이

| 실차·게임 공통 제원 | [SUBARU 4501121](https://ucar.subaru.jp/php/catalog/grade.php?cat_id=4501121) · 1999.09 일본 GF-GC8 WRX STi VI 4도어 | [GSR 4003219](https://toyota.jp/ucar/catalog/brand-MITSUBISHI/car-LANCER/199901/4003219/) · 1999.01 일본 GF-CP9A Evolution VI |
| --- | --- | --- |
| kg / 축거 / 앞·뒤 윤거 mm | 1270 / 2520 / 1470·1460 | 1360 / 2510 / 1510·1505 |
| 타이어와 터보 | 205/50R16, EJ20 수평대향 4기통 353 Nm @4000 rpm | [225/45ZR17](https://www.goo-net.com/catalog/MITSUBISHI/LANCER/4003219/), 4G63 직렬 4기통 373 Nm @3000 rpm |
| 5MT 전진 / 종감속 | 3.166·1.882·1.296·0.972·0.738 / 4.444 | 2.785·1.950·1.407·1.031·0.761 / 4.529 |
| 게임 추정값 | 앞 59%, CG 0.49 m, μ 1.09, 요 관성 2189.7 kg·m² | 앞 60%, CG 0.53 m, μ 1.12, 요 관성 2374.6 kg·m² |

- 양쪽 모두 206 kW @6500 rpm, 카탈로그 LSD 표준 표기만으로 장착 축이나 잠금 특성을 확정할 수 없다. [변속기 기술표 TY754VBAAA](https://wiki.24subaru.ru/images/8/87/SubaruTransmissionsSpecs.pdf#page=3)는 일반 V/VI의 5개 비·종감속과 일치하며 점성 센터·앞 오픈을 적는다. 2차 자료라 잠정으로 둔다. R/RA의 DCCD는 제외하고 뒤 LSD 형식은 미확인이다.
- [Lancer 1999.01 항목](https://toyota.jp/ucar/catalog/brand-MITSUBISHI/car-LANCER/)은 점성 커플링 센터와 GSR 기본 AYC를 설명한다. [Mitsubishi 개발사](https://www.mitsubishi-motors.com/jp/newsroom/stories/sawc_history1/index.html)는 좌우 구동력 차의 원리를 뒷받침한다. RS·TME·후대 ACD/Super AYC는 제외한다. 앞 LSD 옵션과 유압 응답 지도는 미확인이다.
- 1단 전체 감속은 약 14.07 대 12.61이다. 같은 속도에서 서로 다른 회전 영역을 쓰므로 정점 뒤 가속 시점과 변속 전후 조향 복귀를 함께 본다. 효율 0.86, 토크 보간과 스프링은 게임 근사다. 엔진 형식만으로 CG와 관성을 확정하지 않는다.

## 직접 계측한 최소 기준선

Apple M1 Max · Node 26.15.1 · 무음 헤드리스 120 Hz · 순정 Sport 기본 보조, 아스팔트, 별도 날씨 효과 없음. [bench](../dev/mountain/bench.ts)와 [기존 재생 루프](../dev/mountain/evo6.ts#L25)를 메모리에서 선택 실행했다. 파일 변경 없이 기어·직선 스윕은 빼고 sign=+1, metres=8만 사용했다. [hairpin](../dev/mountain/hairpin.ts) 반경 60/π m, seed 731, 점 110에서 34 km/h로 시작한다. [첫 게이트 보정](../src/shared/circuit/track.ts#L131) 때문에 점 120/150/180은 s=100/130/160 m다. GC8 CircuitDriver의 34 km/h 추종 입력을 저장하고 기준 s≥152 m인 i=772부터 가속 0.85, 제동 0, 조향 재생 후 표본이 끝나면 0으로 둔다. 아래 틱은 0부터 세고 step 후 읽었다.

| 관측 | gc8 | evo6 |
| --- | ---: | ---: |
| s≥150 m 첫 속도 km/h (출구 10 m 전) | 34.14 | 32.48 |
| i=772 위치 m / 1단 rpm / 왼앞 조향 rad | 152.129 / 4163 / .13765 | 151.707 / 3418 / .14371 |
| i=772 → 784 요레이트 rad/s | .5112 → .5279 | .5124 → .5141 |
| 같은 100 ms 앞축 타이어 하중 합 N | 7324 → 6272 | 8213 → 6855 |
| 가속 이후 후륜 우−좌 요구 토크 최대 절댓값 Nm / 역조향 최대 rad | 0 / 0 | 36.37 / 0 |
| 추종기가 요구한 최대 추가 조향 차 절댓값 (정규화) | .311 | .254 |
| 출구 직전 / 50 m 뒤 횡위치 m | +.084 / +1.384 | −1.260 / +.018 |
| 출구 20 m / 50 m 뒤 속도 km/h | 75.04 / 95.91 | 74.29 / 94.38 |
| 별도 직선 제동 거리 m / ABS 표시 틱 / 끝 m/s | 7.051 / 131 / .974 | 6.870 / 128 / .942 |

제동은 새 bench의 [평지](../dev/legends/straight.ts) 점 350에서 12 m/s로 바로 배치한 뒤 drive(0,0,1)로 처음 1 m/s 이하까지 매 틱 수평 이동 길이를 합했다. [handling](../dev/headless/handling.ts)의 종료 조건만 차용했다. 가속 접근·완전 정차·실차 제동거리는 측정하지 않았다. ABS 표시는 요구력 제한도 포함한다. 표의 하중은 바퀴별 N 반올림 후 합이다. 추종기 보정은 다음 입력과의 비교값으로 실제 가한 조향이 아니다. 역조향 0에서도 실조향 차이가 있다. 정점 속도·전달력·사람 체감은 비어 있다.

## 공통 모델에서 먼저 분리할 원인

1. [구동](../src/physics/drivetrain.ts#L184)과 [리그](../src/physics/vehicle-rig.ts#L986). 두 차는 awd_rally 기반 고정 50:50에 축내 균등 배분이다. Evo ID만 전진 4 m/s 초과, 조향 절댓값 ≥.005 rad, 양의 뒤 토크, 브레이크 해제 때 목표와 실제 요 차로 뒤를 35–65%로 나눈다. R32는 직전 뒤 양의 슬립과 가속으로 앞 0–50%, 틱당 +1.8/−0.9%p다. 센터 형식(고정·점성·클러치), 축별 차동(오픈·제한·능동), 잠금 한계 Nm와 응답 초를 독립 데이터로 둔다. 점성 결합은 축속 차의 부호와 손실이 필요하다. 미확인 지도는 생략하거나 추정 상하한에서 결론이 바뀌는지 본다.
2. [차체](../src/physics/vehicle-rig.ts#L2599)는 상자 요 관성 0.95m(W²+L²)/12, 피치·롤 보정 1.12·1.2다. 일반차 추가 선형 감쇠 .04, 스포츠·Legends 0이다. [하중](../src/physics/vehicle-rig.ts#L1097)은 스프링·안티롤에 가속 기반 이동을 더해 35–175%로 제한한다. 일반차 분석용 CG는 일괄 .56 m다. NSX 축별 반지름·윤거 헬퍼와 별개로 횡이동 계산은 평균 윤거다. 질량 조건, 정적 축중, CG, 3축 관성 kg·m²의 출처와 대체 계산을 분리한다. 실제 지지력과 타이어용 하중 합, 이중 반영과 클램프 영향을 확인한다.
3. [타이어](../src/physics/tire-model.ts#L46)는 하중 보정 .72–1.18, 종횡 결합 한계와 고원 구간이 있다. [슬립률](../src/physics/vehicle-rig.ts#L1269)은 요구력/가용력에서 역산해 ±1.2로 자른다. 휠속 실측처럼 점성 차동에 재입력하면 피드백이 생길 수 있다. 요구 Nm, 접지 후 종·횡 N, 유효 반지름, 실제/추정 각속도와 손실을 나누고 비접지 전달력 0과 좌우 반전을 본다. 현재 리프트 감속은 뒤에만 더한다. 구동축별 엔진 저항과 마찰·회생 분담을 분리한다.
4. [입력](../src/physics/input-assist.ts#L111)의 모드 보정·자동 역조향·드리프트 제한, TCS, Comfort 구동력 제한과 [안정화 요 감쇠](../src/physics/vehicle-rig.ts#L1448)가 겹친다. tractionThrottle은 왼쪽 요구값으로 축 예산을 추정한다. 비대칭 배분 시 양측을 대조한다. handling의 정적 frontTorqueSplit 기반 집계는 가변 앞 구동을 놓칠 수 있다. 실제 틱별 구동륜과 제한 전후를 기록한다.

## 전동화 별도 인수

[기록 당일과 기본차 출처](legends-reference.md) 기준이다. CG·충전 상한·배분은 게임 추정으로 취급한다.

| 기준 | 게임 kg / CG m / 초기 kWh / 충전 상한 kW | 확인할 운전 차이 |
| --- | --- | --- |
| idr · [2019 북쪽 VW ID.R](https://www.volkswagen-newsroom.com/en/press-releases/605336-minutes-volkswagen-idr-sets-new-electric-record-on-the-nuerburgring-5045) 운전자 포함 1100 kg 미만, 앞뒤 합 500 kW | 1090 / .210 / 165 / 320 | 앞 43% 단일 감속 근사. 양축 회생과 저속 토크→출력 제한 전환에서 조향 복귀를 본다 |
| one · 2024 북쪽 Race Plus, [AMG ONE](https://www.mercedes-amg.com/en/technical-briefing-hybrid-system) 기본 DIN 1695 kg, 뒤 V6 422+크랭크 120, 앞 2×120 kW | 1770 / .241 / 8.4 / 240 | 뒤 변속 중 앞 구동 유지와 재가속, 앞 회생 시 조향 여유. 터보 축을 바퀴 출력에 더하지 않는다 |
| evo · [2018 Porsche 919 Hybrid Evo](https://newsroom.porsche.com/en/motorsports/porsche-919-hybrid-evo-record-nuerburgring-nordschleife-5-minutes-19-seconds-55-timo-bernhard-15752.html) 건조 849 kg, 뒤 V4 720 PS·앞 440 PS | 949 / .181 / 6 / 360 | 앞 모터 보조와 배기 회수, 제동 뒤 재가속의 에너지 제약을 나눈다. evo6와 다른 ID다 |

[전기](../src/physics/electric-drive.ts#L74)·[하이브리드](../src/physics/hybrid-drive.ts)·[제동](../src/physics/vehicle-rig.ts#L1312)은 이미 에너지·출력 상한과 회수 처리가 있다. 접지 제동 후 2 m/s 초과, 모터 소비 0, 저장 여유가 있을 때 회생분을 계산하며 하이브리드는 앞바퀴만 허용한다. 현재 분담 계산만으로 회생이 제동 모멘트를 바꾼다고 주장할 수 없다. 가득 찬 상태와 소비 후를 비교해 회생+마찰, 배기 회수와 손실의 합을 확인한다. 165·6 kWh는 세션 허용량이다. 배터리 위치와 실제 관성은 미확인이다.

## 다음 작업과 중단 기준

- [#460 사양·계측](https://github.com/SaehwanPark/drive-lets-drive/issues/460) → [#461 공통 물리](https://github.com/SaehwanPark/drive-lets-drive/issues/461) → [#462 대표 7대](https://github.com/SaehwanPark/drive-lets-drive/issues/462) → [#463 전동 3대](https://github.com/SaehwanPark/drive-lets-drive/issues/463) → [#464 잔여·보존](https://github.com/SaehwanPark/drive-lets-drive/issues/464). 다음 세션은 #460부터다.
- 조정 전 기준은 위 헤어핀·직선과 같은 Sport 벤치다. 별도 원인 대조는 각 차 s=152에서 가속, Evo 벡터링만 끈 경우, 관련 보조 하나만 바꾼 경우로 제한한다. 진입 제동은 점 110부터 60틱 .19, 정점 s=130과 출구 s=160을 읽는다. S자는 직선 12 m/s에서 handling의 첫 두 단계(각 120틱 가속 .22, 조향 +.25→−.30), 직선 가속은 같은 시작에서 120틱 가속 1이다. 종횡 가속, 100 ms 요와 부호 반전 지연, 실조향 대비 곡률, 차체·휠 슬립, 축하중과 전달력, 개입량을 원시 입력과 함께 남긴다. 이번에 추가 대조는 실행하지 않았다.
- 정상 메뉴에서 하루나 다운힐 1889–2069, 낮·건조·순정 Sport·동일 입력 장치, 무음 1440×900 DPR1 WebGPU quality 하나로 제동점·라인·풀어 주는 조향과 재가속 시점을 차량별로 허용한다. 실제 플레이 근거가 가설과 어긋나면 사양과 모델로 돌아간다. 임의 μ·랩·AI 보정 금지. #459 이후 W 해제 1.909 km/h와 UV 경고는 각각 입력·감속 이력과 해당 메시지 맥락을 확인할 관찰 사항이다. 고장이나 물리 원인으로 판정하지 않았다.
- 첫 거동 변경 전에 [서킷 키](../src/shared/circuit/setup.ts#L94)·[산길 키](../src/shared/mountain.ts#L55)·[AI 참조](../src/shared/circuit/challenge.ts)·[안내 프로필](../src/data/guide-profile.ts)을 함께 검토한다. 일반 물리 3은 서킷 부품·보조·모드, 산길 순정 1을 구분한다. 스포츠 물리 5/차종 1과 Legends 공용 물리 4/사양 1은 Sport다. 공통 변경은 영향 그룹별 물리 판본, 개별 사양은 해당 키의 사양 판본을 분리한다. 독립 사양 필드가 없는 일반차와 공용 Legends의 영향 범위를 먼저 정한다. 구 기록은 기존 키에 두고 이전 판본으로 조회만 허용한다. 새 순위·개인/AI 고스트는 일치하는 판본만 허용하고 없으면 미제공으로 표시한다. 저장 사본에서 재시작 후 차량 ID·구매·튜닝·면허·진행·이전 기록과 무관한 키가 유지돼야 한다.
- 120 Hz·틱 무할당·모듈 격리와 Comfort/Sport/Drift 복구를 유지한다. 이번 감사에서는 런타임·애셋·기록·버전을 바꾸지 않았고 렌더링·전체 랩·전수 검증을 하지 않았다.
