# 단계별 개발 로드맵 및 실행 전략 (AI 협업 최적화)

본 로드맵은 프론티어 AI의 보조를 받는 1인 개발 환경의 특성을 고려하여 **고전적인 달력 기반 시간 예측을 배제**하고, 각 단계의 **명확한 산출물(Deliverables)과 다음 단계 진입을 위한 통과 기준(Pass Gate)** 중심으로 설계되었다.

---

<a id="handling-rebalance"></a>

## Phase 79 · 차종별 주행성 및 물리 리밸런싱 (79E 기구·기록 범위 인수 · 후속 체감 확인 이연)

**2027-01-02 01:45 EST 사용자 결정:** Phase 79의 잔여 과제는 나중으로 미루고 Phase 80부터 재개한다. 기존 차량·기록 판본은 그대로 보존한다.

2026-12-28 13:26 EST 사용자 승인. [Phase 78의 차량·코스 시청각 확대](#world-art) 이후에 별도의 주행 물리 단계로 진행한다. 동일 코스에서 FF/FR/MR/AWD/RR, GC8·Evo VI·R32의 실제 구동/차동 기구, 전기·하이브리드의 질량·CG·토크·회생 차이가 운전 방법과 체감으로 이어지는지를 검증한다. 차종별 실제 트림의 사양과 메커니즘, 원인 분리용 동일 입력 계측 및 차량별 최적 주행을 비교하고 기록/고스트 판본을 보존한다. [상세 계획 및 인수 기준](vehicle-handling-rebalance.md). [79A 감사와 기준선](phase79a-audit.md)에 후속 #460–464를 등록했다. [#460의 사양·계측 및 기록 경계](phase79a-contract.md)에 대조 결과와 남은 미확인 사항을 정리했다.

[79B 첫 단계 · #461](phase79b-foundation.md)에서 개인 기록·고스트의 판본 경계와 공용 구동·제동·하중 계산을 마련했다. [두 번째 단계](phase79b-history.md)는 이전 기록 조회, 산길 대전 재개와 트로피의 판본별 저장·백업을 다룬다. [Evo VI GSR](phase79b-contact.md)에 P6/V2와 새로 측정한 안내를 연결하고 [공통 물리 범위](https://github.com/SaehwanPark/drive-lets-drive/issues/461#issuecomment-8215156036)를 인수했다.

[79C 첫 세 차](phase79c-ff-fr-mr.md)는 EG6 → AE86 → NA1 순으로 P7/V2의 고정 입력과 정상 메뉴 주행을 비교해 [승인 범위](https://github.com/SaehwanPark/drive-lets-drive/issues/462#issuecomment-8216639261)를 기록했다. [R32·GC8·Evo VI의 P8](phase79c-awd.md)은 [구현과 대표 구간 관측 범위에서 인수](https://github.com/SaehwanPark/drive-lets-drive/issues/462#issuecomment-8217711148)했다. [마지막 964 Basic P9/V2](phase79c-rr.md) 검토 후 [#462를 문서와 대표 기구 검증 범위로 종결](https://github.com/SaehwanPark/drive-lets-drive/issues/462#issuecomment-8218412208)했다. [79D · ID.R P10/V2](phase79d-idr.md)의 양축 모터와 회생·마찰 제동을 [기구 범위에서 인수](https://github.com/SaehwanPark/drive-lets-drive/issues/463#issuecomment-8219324782)했다. 화면은 첫 틱 질량 수정 전이고, 수정 후에는 저장한 입력과 선별 표본·해시로 검증했다. [AMG ONE P11/V2](phase79d-one.md)의 정지 가속 과대로 [#474](https://github.com/SaehwanPark/drive-lets-drive/pull/474)를 보류했다. [P12/V3](phase79d-one-launch.md)는 발진 클러치와 바퀴별 견인, 변속 중 전륜 구동과 앞 회생을 확인했다. 독립 검수에서 P12/V3는 대표 기구와 물리적 개연성 범위로 인수했다. 평지 0→100 / 200 km/h의 약 8 / 10%와 100→200의 약 11% 시간 차이, 호엔라인 탈출 중 7틱의 무하중과 체감은 미해결로 남겼다. [919 Hybrid Evo P13/V2](phase79d-evo.md)는 [후보 #475](https://github.com/SaehwanPark/drive-lets-drive/pull/475)에서 뒤 V4 변속, 앞 모터 한 대의 구동·회생과 배기 회수를 나눴다. 오른쪽 뒤 레이 접촉이 27틱 끊겨 보류했다. [P14/V3](phase79d-evo-contact.md)는 타이어 변형과 복귀를 분리했다. 호엔라인에서 양축 구동 중단이 10회 46틱에서 5회 22틱으로 줄었다. [P15/V4](phase79d-evo-lock.md)는 뒷바퀴 관성과 기계식 차동 잠금을 반영했다. 같은 준비 구간 한 번에서 재가속 후 양축 중단은 0틱이었고 무하중 35틱과 재접지 때의 힘 변화, 저속의 횡력 교대가 남았다. [79D의 세 차는 기구와 해당 구간에 한해 인수했다](https://github.com/SaehwanPark/drive-lets-drive/issues/463#issuecomment-8223155204).

[#476 발진 횡임펄스](https://github.com/SaehwanPark/drive-lets-drive/issues/476)의 [P16 계측](phase79d-impulse.md)에서 919와 ONE 모두 평지 첫 90틱의 연속 부호 반전이 사라졌다. 919의 0→100 km/h가 1.950초에서 1.585초로 짧아졌다. [#477](https://github.com/SaehwanPark/drive-lets-drive/pull/477)에서 두 차의 지속 교대 해소만 인수했다. [79E 인수 결과](phase79e-plan.md)에 후속 판정을 기록했다. 919·ONE의 가속 차이, 무하중과 재접지 충격, 3차원 에너지 변화와 운전자 체감은 별도다. [최종 비교](vehicle-handling-rebalance.md)에 964와 NA1, Evo VI와 GC8의 실제 플레이 체감, 964 형상·물리 치수와 실차 간 차이를 남긴다. 실제 대회 재개 주행과 절대 품질 인수는 미확인이다.

**사용자 직접 플레이에서 확인할 사항** · GC8과 Evo VI의 주행 차이를 운전자가 구별하는지 확인한다. 두 차의 출구 차이 약 80 cm 중 약 73 cm는 가속 전부터 있었다. Evo VI의 뒤 재배분만 바꾼 차이는 0.42 mm였고 100 ms 요레이트 차이는 조건에 따라 부호가 바뀌었다. 정상 주행의 뒤 좌우 최대 요구 차 19.28 N·m도 체감 근거로 삼지 않는다. 실제 점성 결합·Sure-Trac·AYC 제어 지도와 FH6 동급은 미확인이다.

[79E 첫 두 차의 감속과 복귀](data/drive/79e-coast/README.md)에서 Center City Sedan과 Rittenhouse S의 P17/V2 감속 배분을 인수했다. [FR 두 차](data/drive/79e-fr/README.md)는 기존 판본을 유지한다. [일반 AWD 두 차의 고정 감속 배분](data/drive/79e-awd/README.md)은 P18/V2로 인수했다. [GT2·GT3](data/drive/79e-gt/README.md)는 전진 직선 비교에서 P4/V1을 유지한다. [여섯 조합의 격리 저장·재시작](data/drive/79e-restart/README.md)에서 17개 기존 항목을 보존하고 14개를 추가했다. [#464](https://github.com/SaehwanPark/drive-lets-drive/issues/464)는 이 기구·기록 범위로 종결했다. 세단·해치 메뉴, 호환 AI 재생과 GT3 후진비 차이는 남아 있다.

<a id="keyboard-drift"></a>

## Phase 80 · 키보드 관성 드리프트 보조 (v1.184.0 미기록 솔로 기능 부분 인수)

**2027-01-02:** [80L 첫 실험실 및 원인분리](data/drive/80l-lab/README.md). L0·L1 장치와 L2 초기 진단을 병합했다. [80L-2 실제 뒤축 슬립·회두 방향에 따른 보정 전이](data/drive/80l-gain/README.md)는 같은 NSX 입력에서 최대 7.11°/79틱·정상 탈출, 5종 52km/h 그립 및 AE86 30km/h 동등 관측을 확보했다. FR 지속 및 FF/AWD 차량별 제어·실제 코스는 미달. [80L-3 실제 하루나](data/drive/80l-haruna/README.md)가 완료되었다. 요청 시에만 corner support를 감쇠한 최소 후보를 제품 v2 미기록 솔로 조작 검증으로 전달한다. [80B v2](data/drive/80b-v2/README.md) 제품에 기본 OFF·하루나 미기록 구간 및 전 구간 자유주행을 탑재하였다. 실제 키보드 적용 5종 정상 탈출, FR/MR 최대 6.70°/6.64°의 실측 일시 슬립과 회복, OFF·기록·v1 재생 보호. 전 코스/직접 체감/경쟁 기록은 미인수. Phase 79 후속·다른 모드·공개 배포는 이연.

**2026-12-30 11:12 EST · 사용자 결정으로 보류.** [80A 입력과 기록 호환](https://github.com/SaehwanPark/drive-lets-drive/pull/487) 및 [#488 · 1.183.0](https://github.com/SaehwanPark/drive-lets-drive/pull/488)의 기본 OFF, 하루나 단독 미기록 연습의 실험적 조향·복귀와 고정 틱 재생 기반을 보존한다. 지속 관성 드리프트는 미달성이다. 80C와 경쟁 기록 적용은 진행하지 않는다. [Phase 78 두 지역 배경](roadmap.md#world-art) 분석으로 복귀한다.

[#489 외측 조향 확대](data/drive/80b-entry/README.md)는 회두를 지연시켰고 [#490 동시 가속 해제](data/drive/80b-entry/lift.md)에서도 차체 슬립은 1° 미만이었다. [#491 앞 정렬·뒤 복귀 개별 제외](data/drive/80b-entry/rolling.md)는 AE86 한 코너에서 세 조건 모두 최대 약 0.877°였다. 이때 원시 관측에 별도 경로인 `rollingCorrection.yaw`와 `rollingCorrection.side`를 직접 기록하지 않아 그 기여는 미확인이다. 다른 차와 사람의 체감으로 일반화하지 않는다.

[80L 차량 물리·관성 드리프트 실험실](drift-lab.md)을 선행한다. 실제 물리/차량 사양을 공유하는 짧은 격리 코스에서 보조 OFF 수동 진입·하중 이동·뒤 축 접지 한계와 개별 구속의 기여를 분리한다. 대표 차종과 대안을 단계별 비교한 뒤 실제 하루나 코스에 전달한다. 2027-01-02 02:30 EST 사용자 조건부 승인: 검증 후 실제 제품 지원 기능까지 연속 진행한다. 제품 OFF·기존 기록 보호. 80L 첫 결과는 [진단 보고서](data/drive/80l-lab/README.md)로 관리한다.

[세부 명세와 단계별 목표](keyboard-drift.md)

1. **80A 입력** · 재지정할 수 있는 전용 키를 누른 동안 방향 의도를 읽는다. 직접 조작과 중단 뒤 복귀를 우선한다.
2. **80L 실험실 → 80B 후속 조향** · 수동 물리의 원인 분리와 실험실 통과 후 실제 슬립에 반응하는 조향 보조를 개발한다. 차종별 구동·하중 차이를 보존한다.
3. **80C 인수** · 하루나에서 그립과 보조의 라인·속력·수정 난도를 대조하고 OFF 동작과 판본별 기록·고스트 보존을 확인한다.

<a id="av"></a>

## Phase 78 · 대표 한 대와 한 구간의 절대 시청각 품질

**2026-12-28 직접 플레이 후 최우선** · [1.127.0 감사](av-independent-audit-1270.md)의 내부 추천은 비교용으로 남긴다. [78P 조작표 → 78Q 전체 화면 HUD → 78R 추적 시점](av-reference-rebuild.md#play-feedback)을 순서대로 교정해 [1.130.0 대표 주행](data/av/78r/README.md)에서 함께 확인했다. 1.132.0(#410) 이후 사용자가 직접 플레이 결과에 만족하고 13:17 EST에 나머지 차량과 코스 제작을 승인했다. 순정 GT-32와 하루나 1889–2069번은 비교 기준으로 보존한다. FH6 동급·시장 선호는 미확인이고 공개 배포와 후보 ZIP 교체는 제외한다.

<a id="world-art"></a>

### 확대 제작 순서 · 하루나산과 필라델피아

**2027-01-02 · 현행 마무리 범위 종료 (v1.183.30).** [#493/#497/#500 검수 결과와 잔여 차이](data/av/phase78-finish/README.md)를 우선한다. 직전 승인 범위 안에서 동쪽 초지와 절개지, 3번가를 실제 표준 주행으로 검토했다. 합격한 국소 개선과 기각한 시도를 구분하고 미달 항목을 문서로 보존한다. 아래의 각 시점별 보류는 당시의 판단 이력이다. 추가 배경 제작을 자동으로 진행하지 않으며 전체 환경의 FH6 동등성은 미입증이다. 직후 01:45 EST 사용자 결정으로 Phase 79의 실제 차종별 체감 확인은 이연하고 Phase 80L의 개발 전용 진단을 재개했다. 공개 배포는 별도다.


**하루나 후타쓰다케 북서 사면 수관 · #565/#566 v1.183.29 국소 채택 (Dot 독립 검수).** [전후·영상·광선·독립 판정](data/av/futatsudake/README.md#dot-독립-판정). 기존 지형·산 높이와 공통 잎 감쇠를 유지하고 해당 사면 기존 군락을 원거리 표현으로 연결했다. 928번 상단 및 왼쪽의 각진 산 윤곽이 숲의 불규칙한 굴곡으로 개선되는 것을 확인했다. 10개 해시·96 원 JPEG, 연속 12100 입력틱 충돌/리셋0 확인. 원경 아래쪽 평활면·오른쪽 뭉침·기존 부유 잎·정상 잘림은 남고 931 기준 PNG·타 시점/시간 및 모든 순간의 전환은 미검증. 산 전체 피복이나 FH6 동등성은 미입증. 기존 32m 지형·전역 안개·남은 다른 구간 변경은 보류한다.

**하루나 928번 원경 추가 기각 · 2027-01-01 EST.** [현행 실주 PNG·광선·Dot 판정](data/av/haruna-928-audit/README.md). v1.183.28에서 상단 산체가 이미 잘 보여 단순 추가·안개 대비 상승은 기각한다. 다만 현행 큰 산의 각진 단색 상단·중경 피복과의 이질성은 독립적인 시각 잔여 문제다. 이 판정 당시 실제 지형과 합성 메시의 구분·수관 피복·가림 원인 확인까지 구현을 보류했다. 80L 및 #493/#497/#500 보류.

**원경·지형 구조 개선 · #563/#564 v1.183.28 국소 채택 (Dot 독립 검수).** [Wehrseifen 2232번 계곡 깊이·복원](data/av/wehrseifen/README.md#dot-독립-판정). 8m 기존 측량 기반 비탈과 산 능선이 평평했던 왼쪽 공백에 등장하고 916의 기존 수관·능선도 유지된 것을 확인했다. 33개 해시·547개 원본 JPEG, 35,216 연속 입력틱 충돌0, 9시점 122 GPU/CPU 가중치 기록 및 7396.05m 완전 이탈 확인. 2232 (160,198) 광선 r3924m/D3016.29m, 역변환 표고 639.98m 대 원 측량 격자 640.53m(−0.55m) 직접 재계산. 산세·계곡 구별에 한해 채택, 근경 차폐·평탄한 원경 피복/계단·진입 시야의 여전히 흰 부분과 450ms 기록 공백, 타 시점/시간/코스와 모든 순간의 연속성 미검증. 무조건 확대 및 추가 미세조정 없음. 80L 및 #493/#497/#500 보류.

**원경·지형 구조 개선 · #561/#562 v1.183.27 국소 채택 (Dot 독립 검수).** [916번~Aremberg 이탈 주행과 판정](data/av/ahr-weight/README.md#dot-독립-판정). #560에서는 별도 정적 수목의 안개 가중치 갱신이 누락되었으며, `renderGroup`을 사용한 후보는 근중원경 분리와 수관 명암을 연결한다. 916 및 953 부근의 흰 실루엣이 사라지고 실제 측량 능선이 남는 것을 직접 확인했다. 26개 해시와 926개 원본 JPEG 해시 일치, 18,893 연속 입력틱 충돌 0, 12개 관측 시점(69 개체명 기록/33 시점별 버퍼 라벨) float32 CPU·GPU 값 일치와 3910.506m 완전 이탈 이후 복원 기록. 한낮 추적 단일 경로만 채택; 경작지·수종, 원경 명암, 수목 반복, 타 시점/시간/코스, 모든 픽셀 가림 및 FH6 동등성은 미입증. 다른 국소 구역으로는 독립적인 원경 지형 이득을 먼저 입증하고 확장. 80L 및 #493/#497/#500 보류.

**원경·지형 구조 개선 · #559/#560 통합 기각 (Dot 독립 검수).** [보존 후보의 보고서·원기록·영상](https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/README.md). 실행판 22993679, main v1.183.26 유지. Dot은 48개 해시(모두 일치), 원기록 SHA-256 227fe74b… 및 1–17640 연속 주행틱(입력 연결 유지, 충돌 0), 8815개 렌더 기록 중 원경 패스 2084개, 실제 916·1131 PNG와 305번째 주행 프레임, 근중원경 코드 경로를 직접 확인했다. 916 왼쪽과 305 프레임 중앙 왼쪽의 새 원경 앞 수목이 하얗게 오려낸 듯 남는다. 1131의 지면과 수관 분리는 개선되나 통합 코드의 독립 채택 경계를 증명하지 못했고, 깊이 순서/복원 로그 및 계약은 실제 픽셀 검증을 대체하지 않는다. 전후 비교는 이전 보관판(동일 main 재주행 아님), 캡처 정확 틱 및 이탈 완료·다른 시점/코스 미검증. 원인은 미확정: 일반 수목과 Fuchsröhre 별도 인스턴스/기본 Lambert 경로의 차이는 단서일 뿐이며 동일 광선의 투과도·방향 가중치·실제 개체/가림 관계를 분리 확인해야 한다. #558 실측 데이터만 유지. 동일 미세 밝기 조정과 근거 없는 수관 제거를 피하고 정확한 원인 확정 전 차로·물리·카메라·전역 하늘/안개 변경 및 범위 확대 금지. 후보 브랜치 보존, 런타임/버전 변경 없음. 80L 및 #493/#497/#500 보류.

**원경·지형 구조 개선 · #556 자료 부분 채택.** 2026-12-31 22:45 EST 사용자 승인. [Schwedenkreuz / Aremberg 실측 40 m 격자](data/av/ahr-ridge/README.md)는 출처·라이선스·재생성 도구와 함께 인수한다. [#557 시각 통합 후보](https://github.com/SaehwanPark/drive-lets-drive/pull/557)는 새 능선이 보이나 앞쪽 수목의 흰 실루엣 및 경계명암 역전으로 미채택한다. 전역 안개 절단면, 차로·물리·카메라 보존; 근중원경 일관된 산란 및 이동 시 접합이 다음 과제다. 게임 런타임 v1.183.26 유지. 80L과 #493/#497/#500은 보류.

**AE86 심야 실내 감사 · 수정 보류.** [AE86 보관 115 km/h 추적 화면](data/av/cars-417/ae86/night-glass.png)과 [GC8 보관 화면](data/av/cars-417/gc8/night-glass.png)에서 좌석 대비는 낮으나 윤곽은 읽힌다. [실차 자료](data/av/cars-417/ae86/reference.md)는 어두운 적갈색 직물과 실내 구조의 기준을 제공한다. 에이전트는 GLB의 `Bolster`, `Felt`, `Backlight` 재질 분리 및 간접광 경로를 조사했으나 비정상적인 명암·차폐의 원인과 동일 심야 외부 시점의 실제 검증 자료를 확보하지 못했다. Dot의 화면 판정도 단순 밝기 상승을 정당화하지 않는다. 신규 주행·코드·버전 변경 없음. 차종·배경의 새로운 구조적 개선 범위는 별도 결정 후 착수한다.

**Broad × Chestnut 노면 마모 연결 기각 · #554/#555.** [보존 후보와 비교 자료](https://github.com/SaehwanPark/drive-lets-drive/blob/83f5597f9e221ca9711501968fb57256d23911f1/docs/data/av/broad-wear/README.md). Dot은 13개 증거·2개 원기록 해시와 기존 접근/통과·후보 4장을 직접 확인했다. 통과 시 일부 색조 차이는 보이나 실제 회전 경로와 이어지는 시각적 노면 연속성 및 주행 중 체감 이득이 판별되지 않는다. 접근·정차 차이는 미미하며 이탈 화면은 대상 구역 밖이다. 카메라/차량 차이도 있어 비교 한계가 있다. 경계 계약 1건은 통과했으나 품질 승인 근거가 아니다. 독립 채택 가능 부분 없음, 코드·버전 유지, 원본 브랜치 보존. 동일 미세 조정 반복 금지.

**1.183.26 국소 채택 · #552/#553.** [Dot 독립 판정](data/av/signal-sync/README.md#dot-독립-판정). Broad × Chestnut 북행의 심야 2125틱에 판정·렌즈·발광이 함께 녹색으로 바뀌고 지주 목록은 2129틱에 갱신됐다. 15개 증거 해시·원기록 및 실제 적색/녹색 화면 확인. 정확한 전환 틱 픽셀, 다른 교차로·파손 주행 및 과거 캡처 지연의 단독 원인은 미검증. 80L 보류.

**1.183.25 국소 채택 · #550/#551 코너 HUD.** [Dot 독립 판정](data/av/corner-now/README.md#dot-독립-판정). 13개 해시·기존 비교 2장과 실제 야간 촬영판 3장·표시/입력을 확인했다. 1968번 거리/지금 감속/목표 속도 문구·전환 채택, 촬영판 15px 숫자는 미달. 기존 산길 숫자 마크업 복원, 최종 후보에서 문구 계약 1건 재통과; 최종 카드 폭·화면·서킷/영어·사용자 오판 감소 미검증. 안내 계산·주행 계약은 유지. 80L 보류.

**Schwedenkreuz 원경 보류 · 2026-12-31 EST.** [보관 GT-32 2.94km 화면](data/av/courses-416/ahr/day-cross.png) 왼쪽 회색 공백과 먼 오르막의 약한 거리감은 남는다. 현 main의 `ahr-lands.ts` 코스 거리 671–733 m 지형 혼합과 `circuit-landscape.ts` 카메라 공간거리 680 m 수관 감쇠는 다른 기준이다. 에이전트의 읽기 전용 조사에서는 한낮 안개의 전방 깊이 종료 707 m, 저장 전후 카메라 x 화면 320–520의 51개 방향에 측량 지면을 대조했을 때 2 px 이상 새로 보이는 능선 없음, x320 기존 윤곽 약 923 m, Aremberg 진입 최대 약 0.86 px 차이를 보고했다. Dot은 소스/기존 사진은 확인했으나 이 광선 계산을 재실행하지 않았다. 기존 지형 레이어만 늘려서는 충분하지 않을 가능성이 높다. 추가 측량 자료 및 원경 전용 대기 원근·가시거리 변경은 별도 범위 결정 전 보류. 임의의 산이나 전역 안개 변경 없음, 런타임 버전 유지.

**#548/#549 전체 기각 · main v1.183.24 유지.** [원후보와 증거](https://github.com/SaehwanPark/drive-lets-drive/blob/68a81ba51fb3ad29d2d45a4b59da952847f3899e/docs/data/av/parkway-crowns/README.md). Dot은 45개 해시, Parkway/Logan 실제 PNG 4장, 현지 참조 및 코드/기록 대조. 680 m 수관 비대칭과 그늘 변화가 보이나 하늘로 뾰족한 잎 평면이 튀어나와 기존보다 부자연스럽고, 908 m 어두운 수관 천장·직선 줄기 반복은 해결되지 않았다. 현지 Logan의 하늘과 건물로 열린 구도 및 깊이 개선 불입증. 가지 형태만의 시도는 유의한 채택 범위 없음. 제출 단일 무음 경로 11,333 주행틱 무충돌·복구·입력소실 0, 원본 렌더 틱 미상; 새 주행 없음. 런타임/버전 변경 없이 원후보 보존. 같은 미세 조정 반복 금지, 수목 배치/수량 변경은 별도 결정. 80L 보류.

**1.183.24 부분 채택 · #546 전체 기각, #547 남측 상가 한 면.** [Dot 독립 판정](data/av/arch-south/README.md#dot-독립-판정). 혼합 776 m 공공·업무동 정보량 퇴행 부분 제외, 혼합 883 m의 오른쪽 b_5_3_0_0 북향 2번 상가 면에 한해 별도 문·벽돌 중간벽·창턱 구조를 분리 채택. 혼합 사진 4장과 44개 해시 검수, 분리 소스·단일 계약·정적 검사 기록 확인; 분리본 새 주행·렌더 없음. 질감·반복 창틀·실내·입구 전체와 분리 후 실기/FH6 수준 미검증. 80L 보류.

**1.183.23 국소 채택 · 5번가 남행 Independence Mall 동쪽 진입부 #543/#544.** [Dot 독립 판정](data/av/independence-walk/README.md#dot-독립-판정) 실제 PNG 3장·참조 3건·35개 증거 해시 직접 확인. 966.79 m의 낮은 식재와 벤치 옆 열린 벽돌길만 채택. 980.50 m 등주 차폐, 평평한 안쪽 포장·원경 공백, 순환 동선 전체·목적지·실제 배치·원본 정확 렌더 틱·FH6 수준 미해결/미검증. 제출 단일 12,745틱 무충돌·위치 복구·요구 입력 소실 0. 시각 경사와 기존 차량 높이 불일치 가능. 80L 보류.

**1.183.22 국소 채택 · 브라이트샤이트 동쪽 숲 가장자리 #541/#542.** [Dot 독립 판정](data/av/breidscheid-edge/README.md#dot-독립-판정)에서 운전석 원본/후보 4장과 현지 참조 3장, 40개 증거 해시를 확인. 2505번의 줄기·저층 관목·비탈 깊이만 채택한다. 2479번 상단 차폐와 급한 민사면, 표지 뒤 어두운 잎 뭉침·고립된 덤불은 남는다. 원본 타임 어택 vs 후보 S2 연습, 저장 종료 시 위치 차이 5.87 m. 제출된 단일 7,153틱 경로 무충돌·입력 중단 0; 연속 주행 체감·완주·현지 식생 일치·다른 시점 및 FH6 수준 미검증. 80L 보류.

**1.183.21 국소 채택 · 올드 시티 독립기념관 본관 지붕 #539/#540.** [5번가 남행 전후](data/av/state-house-roof/README.md#dot-독립-판정) 4장, NPS 및 게임 참조 3장, 32개 증거 해시를 Dot이 확인했다. 1166 m 오른쪽 둘러보기에서 지붕 속에 묻혔던 난간과 처마·갈라진 굴뚝의 윤곽을 복구한 부분만 채택. 966 m 기본 전방은 나무에 가려 개선 미입증. 온전한 난간 연속성·다른 방향/야간 및 실측 복원·FH6 동급은 미확인. 15401틱 단일 실제 무음 경로 무충돌, 입력 중단 0. 80L 보류.

**1.183.20 국소 채택 · 브로드가 서쪽 보행 공간 #537/#538.** [한낮 북행 전후](data/av/penn-walk/README.md#dot-독립-판정) 4장과 참조 2장, 31개 증거 해시를 Dot이 확인했다. 경로 201 m의 왼쪽 벤치 뒤 녹지와 포장 색/용도 구별만 채택한다. 153 m는 통로 방향 불명확, 평면 잔디·실제 출입구 연결·양끝의 보행 흐름·실제 필지 일치 및 FH6 동급은 미해결/미검증. 충돌체는 바꾸지 않아 잔디는 시각 표현일 뿐이다. 단일 3383틱 경로 무충돌·입력중단 0, 80L 보류.

**1.183.19 국소 채택 · 연습장 북쪽 교육동 #535/#536.** [S자 출구 한낮 추적](data/av/campus-entry/README.md#dot-독립-판정) 전후 두 장, 참조 세 장 및 29개 증거 해시를 Dot이 확인했다. 북쪽 계단실과 양옆 교실의 높이 차·차양 구별만 채택. 표식 하단과 처마의 겹침, 기둥 접지·반복 교실 창·연속 주행 체감 및 다른 과목/야간/FH6 동급은 미해결/미확인. 단일 S자 154.26 m·2895틱까지 충돌/콘 접촉/입력중단 0, 완주 아님. 80L 보류.

**1.183.18 국소 채택 · 브륀헨 관람 둑 #533/#534.** [북쪽 한낮 추적 두 쌍](data/av/brunnchen-bank/README.md#dot-독립-판정) 전후 4장, 현지·게임 참조 3장 및 35개 증거 해시를 Dot이 확인했다. 4435번의 트레일러와 낮은 차양의 앞뒤 관계만 국소 채택. 4463번 효과는 작고 관객 줄과 통로 연결, 아래 접지/현지 배치·FH6 수준은 미해결/미확인이다. 서로 다른 타임어택/섹터 연습 및 수관 이력, 정확한 렌더 틱 미확인. 3753틱 단일 표준 경로 충돌·리셋·입력 중단 0, 완주/저장/야간 미검증. 80L 보류.

**1.183.17 국소 채택 · 1968 복스베르크 초지 #531/#532.** [한낮 구간 연습 두 쌍](data/av/bocksberg-meadow/README.md#dot-독립-판정) 원본/후보 4장, 역사 자료·FH·GP 참조 5장과 43개 해시 확인. 1112번의 베어낸 초지·건초·골의 관목 분리만 채택한다. 1088번은 왼쪽 가장자리의 작은 차이에 그치며 건초·꽃대 반복과 뒷언덕의 평면감은 남았다. 1968 당시 필지·수확 상태·연속 주행·FH6 동급 미확인. GP 첫 코너 오른쪽 근거리 숲을 되살릴 근거는 부족해 유지하되 전체 지평선 정확도는 미확인. 2154틱 표준 구간 연습 무충돌/입력중단/리셋 없음. 80L 보류.

**1.183.16 국소 채택 · GP 첫 헤어핀 관람석 아래 비탈 #529/#530.** [낮 추적 3지점](data/av/gp-arena-bank/README.md#dot-독립-판정) 전후 여섯 장, 실제/게임 참조 세 장 및 33개 증거 해시 확인. 진입·정점에서 계단과 비탈/위 통로의 높이 구별만 채택한다. 50 보드에서는 주로 색 차이, 반복 얼룩·아래 포장 가림·끝단 연결·실제 시설 배치 및 FH6 동급은 미해결/미확인. 원경 등 과거 버전과의 차이는 제외. 651.273 m까지 3108틱 표준 주행 무충돌/입력중단/리셋 없음, 완주나 기록 저장 미검증. 80L 보류.

**1.183.15 국소 채택 · 브로드가 북행 시청 남면 #527/#528.** [한낮 추적과 원본 대조](data/av/city-hall-south/README.md#dot-독립-판정) 세 화면과 참조 두 장, 23개 증거 해시를 Dot이 확인했다. 중앙 반원창·발코니·3연 아치의 층 구분만 채택한다. 원본과 위치·교통·식재가 다르며 주변 풍경 변경은 이번 성과가 아니다. 가까이서는 어두운 문, 반복 창과 빈 광장이 두드러진다. 3383틱 짧은 접근에서 충돌·리셋·입력 중단은 없음. 신호등 시인성, 야간/다른 면·연속 주행 체감·FH6 동급은 미확인. 80L 보류.

**1.183.14 국소 채택 · 이카호 진입 전 오른쪽 옹벽 #525/#526.** [하산 2808–2833번](data/av/haruna-footwall/README.md#dot-독립-판정)에서 Dot이 원본 1·후보 3 화면, 참조 5장과 증거 42개 해시를 확인했다. 2828번(88 km/h)의 갈색 틈 감소·마감석과 기슭 구조 개선만 채택한다. 2816번의 과한 녹색 세로 얼룩·규칙 줄눈, 2832번 끝단의 뾰족한 선과 연속 접지 미확인. 2077번 시험 패드 종료 후 2240번 누적 충돌 21건, 2242번 입력만 복구, 촬영부 추가 충돌 없음. 전 구간 무충돌 검증 실패 및 야간·역방향·실제 물 흐름·FH6 동급 미확인. 시험 도구 재사용 시 장거리 제어 유지와 중단 감시 필요, 80L 보류.

**1.183.13 국소 채택 · 켈리 드라이브 #523/#524.** [보트하우스 로](data/av/kelly-clubhouses/README.md#dot-독립-판정)의 회랑·돌출창·목골로 기존 세 동의 상층 반복을 줄인 것을 Dot이 직접 전후·정면 세 화면과 참조 두 장, 증거 해시 23개로 확인했다. 왼쪽 보기 48 km/h, 촬영 요청 시 위치 차이 약 0.59 m. 정면은 시간대 전환 중이므로 조명 우열을 판정하지 않는다. 평평한 앞마당·반복 아치·검은 유리 및 원래 진행 시점의 연속 가시성·강 쪽 반사·야간·FH6 동급은 미해결/미확인. 세 동 도로면 국소 개선만 채택, 80L 보류.

**1.183.12 국소 채택 · 하루나 첫 숲길 #521/#522.** [내리막 477번·494번 세 판본](data/av/haruna-woodline/README.md#revision) 중 첫 시안은 빈 갈색 사면과 과한 단풍으로 보류했다. Dot이 직접 비교한 교정본은 저층 피복·흙·수관의 분리와 단풍 절제가 개선되었다. 원본 여섯 장과 38개 증거 해시 확인. 오른쪽 안쪽의 흙 띠와 반복 밑동 및 과밀 양치류는 남았다. GT-32 한낮 추적 표본에 한정하며 원경·끝단·원속도 체감·FH6 동급은 미확인이다. 추가 교정 없이 국소 채택, 80L 보류.

**1.183.11 국소 채택 · 브로드 북행 #519/#520.** [심야 시청 뒤 두 업무동](data/av/broad-depth/README.md)의 단색 외벽 해소는 전후 네 화면·현지/게임 참조 세 장·21개 해시를 Dot이 확인해 채택했다. 시청 시계·신호·차선이 먼저 읽히고 양쪽 층과 창 묶음이 구별된다. 전역 안개 설정은 유지하지만 국소적으로 안개 적용 후 입면 색을 섞는다. 여전히 격자 반복·단순한 지붕 및 거리별 전환/주간 설득력 미검증, FH6 동급 아님. 80L 보류.

**1.183.10 채택 · 78Q 후속 #517/#518.** [도심 Esc 전후 기록](data/av/city-esc/README.md)에서 1.183.9 즉시 닫힘을 재현했다. 첫 Esc로 283틱에 멈춰 배차 상세가 유지되고 다음 Esc로 운행이 재개됨을 Dot이 소스·전후 화면·기록·17개 해시 대조로 확인했다. 표준 WebGPU Chrome의 필라델피아 비포인터잠금 운전석 경로에 한정한 채택이며 실물 키보드·포인터 잠금·다른 시점과 모드는 미확인이다. 80L 보류.

**1.183.9 부분 달성 · 78Q 후속 #515/#516.** [도심 운전석 배차](data/av/city-mirror/README.md) Broad St 심야 F 수락 전후 룸미러·신호 가시성 및 일시정지 버튼의 상세 표시·틱 정지 확인. Esc는 동일 키 입력에서 네이티브 cancel이 발생해 즉시 닫혔으며 미해결이다. 입력 처리의 신규 회귀는 입증되지 않았다. 실제 확인된 HUD 개선만 병합, Esc 및 후방 차량 식별·미검증 입력 분기는 후속 과제로 기록한다. 사용자 지시에 따라 추가 슬라이스 및 80L 보류.

**1.183.8 유지 · 하루나 심야 난간 #513/#514 기각.** [보관 후보 및 원본](https://github.com/SaehwanPark/drive-lets-drive/blob/95385d4c6d8aa1eb90b92577d44cd54abecdb32e/docs/data/av/haruna-rail/README.md) 53km/h 표시, 실제 시점 차이 0.268m. Dot 원본 두 장과 근거 13개 해시를 확인했지만 오른쪽 하향등 중심의 난간은 여전히 밝은 띠; 반사판·차선과 기존 굽이 가독성은 보존됐으나 새 미감 개선 미입증. 0회 충돌과 종료 응답 timeout을 시각 합격으로 보지 않는다. 같은 재질 미세 변주 중지, 실제 차량 광원/도로/형상 변경은 별도 승인 전 보류.

**1.183.8 부분 병합 · Logan Circle 분수 입자만 분리.** [전체 후보 #511](https://github.com/SaehwanPark/drive-lets-drive/pull/511)의 낙수·보행 경계 연계 목표는 미달로 기각했다. Dot은 대표 측면 원본 2장 및 14개 증거 해시에서 물방울 덩어리 감소만 확인하여 [분리 PR #512](https://github.com/SaehwanPark/drive-lets-drive/pull/512)의 시각 입자 패치만 승인했다. 기존 바닥·보행로·잔디·분사 궤적은 유지하며 분리본 실제 주행/촬영은 하지 않았다. 같은 구간의 미세 반복은 중지, 80L 보류.

**1.183.7 부분 병합 · 심야 Market St #508/#509 Dot 국소 승인.** [원본과 비교](data/av/market-night/README.md)에서 왼쪽 업무동 현관과 오른쪽 터미널 상가 셔터가 구별된다. 진입 시 용도와 보도 문턱·실내 깊이는 여전히 불명확하다. 기존 두 정면만 변경했다. 80L 보류.

**1.183.6 유지 · 하루나 1368번 중경 #506/#507 기각.** [보관한 후보 및 원본](https://github.com/SaehwanPark/drive-lets-drive/blob/b075d0c83f02e1c7bc81d0f613eb44f23bf4f762/docs/data/av/haruna-flank/README.md)에서 기존 27m 이후 숲의 수형을 경사·집수 조건으로 조정했으나 Dot이 원본 6장 및 증거 23개 해시와 렌더러 소스를 확인한 결과 실질적 중경 개선 없음. 카메라 위치 0.818m 차이도 있어 먼 능선의 작은 변화는 효과로 인정할 수 없다. 충돌 0회는 시각 성공이 아니다. PR #507 미병합 종료, #506 기각; 같은 수고/수관 변주 반복 중지. 실제 지형·시야 변경은 별도 승인 전까지 보류.

**1.183.6 부분 병합 · [서쪽 원경 두 줄](data/av/west-station/README.md).** [#505](https://github.com/SaehwanPark/drive-lets-drive/pull/505) 교량 정면에서 조적동과 유리 업무동이 구분된다. 이후 교차로 충돌로 기존 주행 도구가 멈춰 북쪽 측면은 미확인이다. Dot 독립 검수에서 정면 개선만 부분 승인. 충돌 발생 위치는 새 원경 범위 밖이며 물리/충돌 변경 없음; 실제 상대와 원인은 미확정이다. Phase 80L은 보류한다.

**1.183.5 부분 병합 · [30번가역 북쪽 주행 비교](data/av/station-north/README.md).** [#503](https://github.com/SaehwanPark/drive-lets-drive/pull/503)에서 경계 밖 시라 센터의 접힌 유리면과 고가 화차 여섯 칸의 적재만 다듬었다. 교량 정면에서 지붕과 구름 반사가 보인다. 측면에서는 화물 틈으로 기단이 보이지만 북쪽 주차동의 수평 띠와 원경 격자창이 남았다. 계기판은 모두 48 km/h였다. 촬영 시점·회전수·교통이 달라 동일 프레임 비교는 어렵다. Dot은 원본 6장과 증거 해시를 대조하여 국소 개선만 승인했다. 반사 경계와 주차동·원경·빈 포장은 미해결이며 Phase 80L은 보류한다.

**1.183.4 · [누마노하라 서쪽 군락 부분 병합](data/av/numanohara/README.md).** [#501](https://github.com/SaehwanPark/drive-lets-drive/pull/501) 첫 후보의 동쪽 조릿대 띠는 기각하고 원복했다. 서쪽 이삭 사이와 숲 앞을 열었다. 보관본과 보완판은 159→158 km/h, 결승선까지 9150→9155 m다. 동쪽 단조로움과 이탈부 반복은 미해결이다. [Dot 독립 검수](https://github.com/SaehwanPark/drive-lets-drive/pull/501#issuecomment-8230127227) 후 서쪽 국소 개선만 병합했다. 원속도 이탈 연계와 동쪽 중경은 미해결. 추가 반복 및 Phase 80L은 보류한다.

**2026-12-30 · 3번가 북쪽 테라스 [#499 부분 병합](https://github.com/SaehwanPark/drive-lets-drive/pull/499).** 한 동과 그 바닥의 고정 충돌에 한정해 승인받았다. [필지와 보행로](data/av/third-hall/reference.md), [같은 경로의 세 장](data/av/third-hall/README.md)을 대조했다. 기준점 중경에는 전시관이 보이고 테라스 앞에서는 일부만 보인다. 기준점 속도와 호출 카드가 달라 체감은 미확인이다. Dot은 실제 전후 화면과 여섯 PNG 해시, 단일 footprint의 기존 물리 경로를 확인해 한 동의 중경만 부분 승인했다. 북측 공백·반복창·동속 체감은 미해결이다. 추가 필지·도로·차량 물리 변경은 범위 밖이다.

**2026-12-30 · 필라델피아 3번가 근거리 검토 당시.** [#497](https://github.com/SaehwanPark/drive-lets-drive/issues/497)과 [#498 부분 병합](https://github.com/SaehwanPark/drive-lets-drive/pull/498)에서 월넛가와 체스트넛가 사이 동쪽 보행로와 서쪽 두 건물의 상점만 다뤘다. [현지 자료와 가정](data/av/third-497/reference.md), [FF Compact 한낮 주행과 이전 화면](data/av/third-497/README.md)을 함께 기록했다. 앞차 때문에 기준점 속도가 HUD 42 km/h에서 26 km/h로 달라졌다. 화단 뒤 공백과 점포 반복이 남아 있다. Dot은 실제 화면과 해시 네 개를 비교해 근거리만 부분 승인했다. 동쪽 약 150 m의 주행 가능 빈 땅에 실제 규모·용도를 부여하려면 지도/충돌을 포함한 구조 검토가 필요하다. 동조건 속도 체감과 중경·입면 반복은 미해결이다. 물리 변경은 별도 승인 전 하지 않으며 도시 전체로 확대하지 않는다.

**2026-12-30 · 하루나 한 곳 부분 반영.** [#493](https://github.com/SaehwanPark/drive-lets-drive/issues/493)에서 내리막 1352–1408번 안의 왼쪽 절개면과 오른쪽 계곡만 다뤘다. [주행 전후와 세 화면](data/av/haruna-493/README.md)에서 흙과 암편의 접촉, 수관 사이의 깊이를 비교했다. 촬영 요청은 1368번이었고 저장된 화면은 1369번 초입과 일치했다. 이탈 때의 반복된 돌과 좁게 보이는 중경이 남아 있다. 독립 검수 후 #494를 부분 병합했다. 동일 위치 대조와 사람의 체감은 미확인이다. [Phase 80](#keyboard-drift)의 보류 결정은 그대로다.

[1396번 교정 전후 원본과 위치 차이](https://github.com/SaehwanPark/drive-lets-drive/blob/c828453d5e52f9270d61271eac8729f473ef9ff3/docs/data/av/haruna-493/exit.md)를 독립 검수한 뒤 #495를 병합 없이 닫았다. 반복과 검은 밑면은 줄었지만 쐐기처럼 솟은 돌과 매끈하게 빈 사면이 더 부자연스러웠다. 1.183.1을 유지한다. #493의 이탈부 암편 접지와 계곡 중경 보강은 미해결로 유보한다.

차량에 비해 배경이 투박하다는 실주행 의견을 반영한다. Phase 68·74의 기존 산길·도시 작업과 78J·M·N의 한 굽이 교정만으로 두 지역의 미술 목표가 충족되지는 않았다. **두 지역 모두 FH6급 환경 완성도**를 목표로 한다. 두 장소의 대표 장면을 먼저 완성하고 다음 차량으로 넘어간다.

1. **공간의 근거.** 실제 도로망·고도와 지형, 거리 사진과 주행 실경을 같은 방향에서 대조한다. 차선 폭과 차체를 기준으로 거리감·시설물 간격·건물 배치를 잡는다. 출처·권리·촬영 조건·실측과 추정을 구분한다. 장면의 연결과 운전자의 시야가 자연스러우면 거리 압축과 보이지 않는 부분의 합리적 창작을 허용한다. 변경한 비례와 이유를 기록한다.
2. **하루나산.** [기존 장소 자료](data/av/78a/README.md)와 대조해 굽이 전후 경사와 절개지, 측구·옹벽·가드레일의 연결, 포장 보수와 노견 재료를 맞춘다. 현지 수종·층별 수관·하층 식생·계곡과 먼 능선의 깊이를 살린다. 남은 먼 사면의 단순한 경계와 수관 반복, 정점에서 짧게 보이는 안쪽 측구부터 다시 본다.
3. **필라델피아.** [기존 네 구역](art-city.md)과 2×2km 압축 도로망을 바탕으로 교차로 간격·보도 폭·건물 후퇴선·층고와 스카이라인을 맞춘다. 브로드의 시청 조망, 올드 시티의 벽돌 입면과 상점, 강변의 시야 차이를 실경과 대조한다. 석재·유리·창 깊이·간판·가로수 수종·야간 창빛을 거리별로 구성한다.
4. **장소별 인수.** 같은 시점의 실경과 자체 주행 화면에서 근거리 접지와 재료, 중거리 거리감과 반복, 원경 윤곽과 조명을 비교한다. 주행 속도에서도 장소가 구별되고 차량과 배경의 디테일이 어울리며 길과 제동 지점이 읽혀야 한다. 최악의 장면과 남은 차이를 기록하고 실패한 구역부터 재작업한다. 한 지역의 결과로 다른 지역을 승인하지 않는다.

<a id="vegetation"></a>

#### 후속 배경 다듬기 · 식생과 대기 원근

[#417 차량 16대](data/av/cars-417/README.md) 이후, Phase 79 주행 특성에 앞서 두 지역과 코스를 순서대로 다듬는다. 배경이 인공적으로 보일 때는 나무 한 그루가 왜 그 자리에 자라는지 지형과 사람의 활동으로 설명할 수 있어야 한다. 수량을 목표로 삼지 않는다.

- **하루나산의 에코토프와 물길** · 기존 수치표고모형(DEM)의 고도·경사·사면 방향과 수분, 실제 토지피복을 바탕으로 능선·사면·계곡·도로 가장자리의 수종 조합과 군락 밀도를 정한다. DEM의 함몰부를 검토·처리하고 흐름 방향과 누적 유량을 계산해 계곡 후보를 찾는다. 현지 수계·산세·도로와 대조해 측구와 배수구 연결을 보완한다. 임의로 물길을 내거나 도로를 관통시키지 않는다.
- **통행과 답압** · 도로·갓길·산책로와의 거리, 통행량과 관리 흔적에 따라 풀의 높이와 밀도를 줄이며 맨흙·자갈로 이어지게 한다. 발길이 닿지 않는 곳의 자연 식생은 유지한다.
- **필라델피아의 토지 이용** · 지형과 도시 배수, 건물 그늘을 살피고 가로수 식재 공간·공원·주차장·보행로·관리 잔디밭의 조건을 구분한다. 산림 규칙을 도시 전역에 적용하지 않는다.
- **대기 원근** · 거리별 채도·대비·명암과 청색·회색 산란을 주야·날씨·조명에 맞춰 먼 능선이 점차 흐려지게 한다. 가까운 도로와 제동 지점의 가독성을 지키고 안개로 조형 결함을 가리지 않는다.

지역별 실거리 자료와 추정을 구분하고 입력과 시드를 기록해 같은 배치를 재현한다. FH6를 주 기준으로 [기존 단일 설정](av-direction.md#checks)의 1440×900 DPR 1 품질 대표 주행 화면에서 대조한다. 추가 해상도 시험과 반복 성능 측정은 하지 않는다.

<a id="environment-review"></a>

#### 여섯 환경의 시연 범위와 남은 차이

[#417 마지막 차량](data/av/cars-417/evo/README.md) 이후의 주행 기록이다. 아래 링크에서 기준 자료, 제작 도판, 주행 판본과 같은 위치의 화면을 확인할 수 있다. 한낮 전체와 수정판의 한낮 일부를 구분했다. 상세한 미해결 항목은 [결과 장부](av-phase78-ledger.md)에 남겼다.

| PR · 시연판 | 이번에 본 범위 | 다음에 확인할 차이 |
| --- | --- | --- |
| [#454](https://github.com/SaehwanPark/drive-lets-drive/pull/454) · [1.166.0 하루나산](data/av/haruna-ecotopes/README.md) | 낮 내리막 전체 뒤 골짜기와 초지를 교정했다. 수정판은 낮 3,946 m와 심야 오르막 전체를 달렸다. | 절개지의 재료, 오른쪽 능선의 깊이, 수관과 이삭의 반복, 심야 배수 덮개와 차체 |
| [#455](https://github.com/SaehwanPark/drive-lets-drive/pull/455) · [1.167.0 필라델피아](data/av/philly-ecotopes/README.md) | 도심 심야와 올드 시티 낮을 달리고 3번가를 교정했다. 수정판은 3번가까지와 역·강가, 공원을 낮에 달렸다. | 반복되는 건물과 점포, 격자창, 넓고 평평한 잔디, 강가의 빈 포장, 공원 수관과 강한 질감 대비 |
| [#456](https://github.com/SaehwanPark/drive-lets-drive/pull/456) · [1.168.0 연습장](data/av/courses-416/campus/README.md) | 낮 7과목 뒤 외곽 지형을 교정했다. 수정판은 낮 슬라럼과 심야 7과목에서 확인했다. | 먼 수관의 뭉침, 밝은 심야 담장, 실내에서 가려지는 정비고 |
| [#457](https://github.com/SaehwanPark/drive-lets-drive/pull/457) · [1.169.0 GP](data/av/courses-416/eifel/README.md) | 낮 전체 랩 뒤 관람석 뒤편을 고쳤다. 수정판은 낮 시케인 390 m와 심야 전체 랩에서 확인했다. | 관객과 통로 창의 반복, 비탈 경계, 희미한 먼 능선, 심야 실내 |
| [#458](https://github.com/SaehwanPark/drive-lets-drive/pull/458) · [1.170.0 북쪽](data/av/courses-416/ahr/README.md) | 낮 전체 랩 뒤 먼 가지와 경작지를 고쳤다. 수정판은 낮 직선 2,420 m와 심야 전체 랩에서 확인했다. | 관객·천막의 반복, 수관의 뭉침과 지붕 가림, 밝은 흰 벽과 어두운 심야 차체 |
| [#459](https://github.com/SaehwanPark/drive-lets-drive/pull/459) · [1.171.0 1968년 남쪽](data/av/courses-416/hohe/README.md) | 낮 전체 랩 뒤 복스베르크의 지형과 과수원을 교정했다. 수정판은 낮 390 m와 심야 전체 랩에서 확인했다. | 밭 너머 낮은 대비, 생울타리와 과수의 반복, 심야 철선 기둥의 밝기와 차체의 어두움 |

여섯 환경은 내부 시연 단계다. 사진과 지도에서 확인한 것, 가정한 형태, 어두워 가려지는 범위를 구역별로 구분한다. FH6 실기와의 동등성, 사용자 선호, 이번 변경 뒤의 청감은 미확인이다. 코스 배경 검토와 승인 뒤에 [Phase 79](#handling-rebalance)로 넘어간다. 지금은 주행 특성과 기록 판본을 보존했다.

#### 1.132.0 이후의 제작 순서와 기록

[차량 목록](drive-fleet.md)과 [GLB 등록표](../src/shared/car-models.json)는 일반 8·스포츠 5·Legends 5대다. 18개의 파일이 있어도 새 기준의 내부 추천은 GT-32 한 대와 한 굽이에 한정된다. 아래 순서대로 제작했다. #415–417은 추적 이슈다. 각 구간·차량의 제작과 주행 증거는 별도 PR에 연결했다.

| 선행 작업 인수 후 착수 | 제작 범위와 확인할 장면 |
| --- | --- |
| [#412](https://github.com/SaehwanPark/drive-lets-drive/issues/412) 하루나 1889–2069 · 사면과 도로 경계가 이어지는 한 굽이 | 순정 GT-32 유지. 78A S24·27·29와 FH-H, 78M/N 화면을 대조해 절개지 단면과 계곡 능선, 층별 수관, 노견에서 측구·옹벽으로 이어지는 단면과 포장 재질을 독립 제작한다. 한낮에 반복과 경계선이 튀지 않고 심야 정점에서 안쪽 경계와 탈출 방향이 읽혀야 한다. 인접 구간 접합도 확인한다. |
| [#413](https://github.com/SaehwanPark/drive-lets-drive/issues/413) [1.134.0 한 블록 인수](data/av/broad-413/README.md) · 필라델피아 · 브로드가에서 시청까지 한 교차로 | Civic Hatch로 남쪽에서 시청 방향 접근·정지·재출발. 실제 거리 사진과 지도를 먼저 대조하고 석재 탑 윤곽, 중경 입면 깊이와 보도 턱·상점 유리를 한 블록 안에서 연결한다. 심야 창빛과 신호가 구별되고 교통·정차·안내 시야를 유지한다. |
| [#414](https://github.com/SaehwanPark/drive-lets-drive/issues/414) [1.135.0 시빅 한 대 인수](data/av/civic-414/README.md) · Civic Hatch · EG6 참조 차체부터 도심 운전까지 | ff_compact 한 대. 실차 시트와 게임 차이표, 새 Blender 차체·해치·휠·실내와 재질, 독립 출력과 결합, 차고와 브로드가 주행·고회전음·복구 순으로 확인한다. 튜닝과 면허·저장을 유지한다. |
| [#415](https://github.com/SaehwanPark/drive-lets-drive/issues/415) 하루나와 필라델피아 · [산길 지도](data/av/haruna-415/README.md) | [1.136.0 E 숲과 사면 461 m](data/av/haruna-415/opening/README.md)를 내리막에서 확인했다. [1.137.0 A–H](data/av/haruna-415/route/README.md)에서 낮 내리막과 심야 오르막을 확인했다. [필라델피아 네 경로](data/av/philly-415/README.md) 중 [1.138.0 A 도심](data/av/philly-415/center/README.md)을 지나갔다. [1.139.0 B 올드 시티](data/av/philly-415/old/README.md)에서 5번가와 3번가의 경계와 돌길 소리를 확인했다. [1.140.0 C 강변](data/av/philly-415/river/README.md)에서 마켓가 교량부터 30번가 역과 I-676 동행까지 연결했다. [1.141.0 D 파크웨이](data/av/philly-415/park/README.md)에서 두 대각선과 로건 서클, 켈리 드라이브까지 17개 도로를 확인했다. 두 지역의 지정 경로를 마쳤다. 전체 도시의 모든 교차로와 사람의 선호는 미확인이다. |
| [#416](https://github.com/SaehwanPark/drive-lets-drive/issues/416) 운전 연습과 뉘르부르크링 세 코스 · 구간별 제작 추적 | 연습장 지정 제동, GP 피트 직선과 첫 제동, 북쪽 숲과 고저차, 1968 남쪽 복원 순으로 코스별 대표 주행 후 나머지 구간을 따로 인수한다. [1.142.0 지정 제동](data/av/courses-416/yard/README.md) · [1.143.0 GP 피트 직선과 첫 제동](data/av/courses-416/pitlane/README.md) · [1.144.0 북쪽 숲과 고저차](data/av/courses-416/foxhole/README.md) · [1.145.0 1968 남쪽 뮐렌바흐](data/av/courses-416/muellenbach/README.md) · [1.146.0 연습장 일곱 과목](data/av/courses-416/skills/README.md) · [1.147.0 GP 5.148 km](data/av/courses-416/grandprix/README.md) · [1.148.0 북쪽 20.832 km](data/av/courses-416/nordschleife/README.md) · [1.149.0 1968 남쪽 7.747 km](data/av/courses-416/sued/README.md) · 대표 구간 네 곳과 일곱 과목, 세 코스의 주야 전체 랩에서 시설물·노면·가림·소리와 기존 기록 동작을 확인했다. |
| [#417](https://github.com/SaehwanPark/drive-lets-drive/issues/417) 잔여 16대 · 차종별 조형과 실제 주행 인수 추적 | [개별 제작과 실제 주행](data/av/cars-417/README.md) 16/16. 일반 7·스포츠 4·Legends 5 각각 별도 제작 PR과 장부를 연결했다. 차량별 연식 자료와 독립 파츠·정적 통합·실내·접지·구동음·주행과 복구의 확인 범위를 기록했다. 이후 [식생과 대기 원근](#vegetation)을 보완했다. [여섯 환경의 확인 범위](#environment-review)에 남은 차이를 기록했다. |

#### 제작과 판정

- **근거를 고정한다.** [78A 출처표](data/av/78a/sources.csv)의 군마현도 33호 실경과 FH6 공식 홍보 스틸은 분리한다. [78M](data/av/78m/README.md)·[78N](data/av/78n/README.md)은 기존 게임 화면이다. 도시는 [압축 지도](../src/data/philly-city.ts)의 lm_city_hall과 [기존 화면](art-city.md)을 출발점으로 삼고, 구현 전 필라델피아시 공개 지도·건축물 윤곽과 South Broad 북향 거리 사진을 확보해 시청 탑의 가림과 교차로 폭을 대조한다. 게임 좌표는 실측값이 아니다. 실제 장소·실차와 FH6를 주 참조로, FH5·Motor Town은 보조로만 쓴다. 다른 장르와 우마무스메는 일절 배제한다.
- **한 장면씩 만든다.** 출처 URL·권리·시기·진행 방향·카메라 높이·각도·FOV·광원을 기록하고 공표 치수·실측·사진 비례 추정·창작을 구분한다. 모르는 각도는 미상으로 둔다. 진입·정점·탈출 또는 교차로 전·정지선·통과의 운전자 눈높이와 추적 구도를 고정한다. 평면·횡단면 → 큰 덩어리와 가림 → 독립 메시·표면 거칠기·접지 → 조명과 움직임 순으로 조립한다. 하루나는 haruna-ridge·valley·verge, 도시는 block-design·street-depth의 기존 경계를 확인한다. 배치 도구와 재질 제작법은 공유하되 식생 군락·창 모듈·원경은 장소별로 설계한다.
- **차량마다 새로 확인한다.** [기존 사양표](av-production.md)는 후보 식별용이다. 제조사 제원과 해당 연식 사진으로 정면·측면·후면·앞뒤 ¾·운전자 눈높이 시트를 새로 만든다. 축거·오버행·유리선과 게임 사양의 차이를 명시한다. 새 Blender 원본에서 차체 단면·개구부·등화·휠·운전석을 따로 출력하고 조립 후 도장·유리·고무·실내 반사와 손·계기 시야를 확인한다. 내보내기·권리 기록·로더 복구만 공통화한다. #417 순서는 ae86 → gc8 → evo6 → nsx → ff_exec → fr_coupe → fr_grand → awd_hatch → awd_rally → rr_targa → rr_classic → gt2 → gt3 → idr → one → evo다. 유사 차체도 휀더·냉각구·공력 장치와 구동음 차이를 따로 증명한다.
- **실제 메뉴에서 인수한다.** [단일 환경](av-direction.md#checks)에서 타이틀 → 해당 모드로 진입한다. 같은 입력·속도·주야·두 시점으로 전후 장면과 움직임을 확인하고 노면·구동·공간 전환을 실제로 듣는다. Esc 재개·R 복구 등 해당 모드 기능과 접촉·기록을 보존한다. 최악 프레임·청취 구간·잔여 차이와 근거를 [장부](av-phase78-ledger.md)에 연결한다. 필수 미달이나 미확인은 해당 시트·파츠·장면으로 되돌린다. 한 구간의 결과로 전체 코스를 통과시키지 않는다.

### 대표 구간 교정 이력

**78M–O** · [1.124.0 독립 감사](av-independent-audit-1240.md) 후 [#384 한낮 수관·노견](data/av/78m/README.md)과 [#385 심야 정점 안쪽 경계](data/av/78n/README.md)를 순서대로 교정했다. [1.126.0 독립 감사](av-independent-audit-1260.md) 후 [#389 왼손과 변속](data/av/78o/README.md)을 교정했다. GT-32 한 대와 하루나 1889–2069번에서 먼 사면의 단순한 경계와 짧게 보이는 안쪽 측구가 남는다. 당시 절대 품질 판정과 확대를 보류했다.

**이전 작업** · [1.120.0 독립 감사](av-independent-audit-1200.md) · [후속 #375–378](av-reference-rebuild.md). GT-32 재질 → 하루나 숲·노면 → 심야 조향 시야 → 음향과 통합 인수. 기존 기술적 성과·기록·후보 ZIP 보존. 절대 미감 미달/미확인은 원인으로 되돌린다. 전체 차량·장소 확장 금지. 우마무스메는 선택적 참조로도 쓰지 않는다. [드라이빙 참조 범위](av-direction.md#visual)를 따르고 자동 V/S, 자기 PR 홍보를 합격 기준으로 쓰지 않는다.

[78A–O 제작과 검수 장부](av-phase78-ledger.md) · [78H 당시 결과](data/av/78h/README.md#대표-구간-판정) · [78L 당시 재판정](data/av/78l/README.md). 1.120.0에서 반려한 소재·숲과 포장·야간 시야·소리를 수정했다. 녹음 전에도 나타난 실제 진행 지연을 고친 뒤 GT-32와 하루나 538.053 m만 자체 인수했다. 먼 수관의 반복과 반사 처리 중 짧은 입력 공백이 남는다. 경쟁작 동급 여부와 사람의 선호·구매 의사는 미확인이다. 당시 양산과 공개 배포는 별도 승인 대상이었다.

## Phase 63~77 · 이름 없이 알아보는 차와 주행 세계 (이력, 절대 미적 목표 실패)

**38개 슬라이스 완료** · [1.114.2 로컬 후보](av-candidate.md) · [독립 비교감사](av-candidate-audit.md) · [감사 후속 결과](av-audit-fixes.md) · [1.115.2 비교감사](av-audit-1152.md) · [1.116.0 타이어 피드백](av-audit-1152.md#result) · [1.116.0 비교감사](av-audit-1160.md) · [1.116.1 후진 제동](av-audit-1160.md#result) · [1.116.1 비교감사](av-audit-1161.md) · [1.116.2 후방 보기와 교통음](av-audit-1161.md#result) · [1.116.2 롤링 출발 감사](av-audit-1162.md) · [1.116.3 롤링 출발 인계](av-audit-1162.md#result) · [1.116.3 병주 무전 감사](av-audit-1163.md) · [1.116.4 병주 방향음](av-audit-1163.md#result) · [1.116.4 재개 감사](av-audit-1164.md) · [1.116.5 자유 주행 제동 유지](av-audit-1164.md#result) · [1.116.5 기능 시험 감사](av-audit-1165.md) · [1.116.6 첫 관문과 과속 감점](av-audit-1165.md#result) · [1.116.6 지정 제동 감사](av-audit-1166.md) · [1.116.7 지정 제동 첫 결과](av-audit-1166.md#result) · [주행 기록실](data/av/76b/index.html) · [1.84.1 감사](vehicle-av-audit.md) · [공통 Pass Gate](av-direction.md#criteria) · [차량과 Blender](av-production.md) · [38개 세부 계획](av-slices.md) · [판정 장부](av-results.md)

아래는 기존 기능·제작 및 과거 Pass Gate 결과의 역사적 장부다. [독립 감사](av-independent-audit-1167.md)에서 FH6 절대 미적 목표 실패를 판정했으며 신규 Phase 78의 조건만 현행이다. 표의 완료 표시는 당시 기술·제작 이슈의 종료이지 미감·시장 선호의 합격이 아니다. 기존 ZIP·버전·기능/회귀 근거는 그대로 보존한다. 아래의 우마무스메 비교 요구는 당시 장르 혼입의 역사 기록이며 현재 작업·재검수에 적용하지 않는다.

| Phase | 선행 순서와 이슈 | 종합 Pass Gate |
| --- | --- | --- |
| [63 · 기준 장면과 판정 도구](av-slices.md#phase-63) | [✓ 63A #249](https://github.com/SaehwanPark/drive-lets-drive/issues/249) → [✓ 63B #250](https://github.com/SaehwanPark/drive-lets-drive/issues/250) | 1.84.1의 같은 입력에서 장면·음원·차량 정답을 분리하고 가짜 개선을 검출한다. |
| [64 · Blender 원본과 게임 연결](av-slices.md#phase-64) | [✓ 64A #251](https://github.com/SaehwanPark/drive-lets-drive/issues/251) → [✓ 64B #252](https://github.com/SaehwanPark/drive-lets-drive/issues/252) | 깨끗한 환경에서 원본을 재출력하고 손상된 모델·재질·음원으로도 기존 차로 주행을 복구한다. |
| [65 · 차량을 크게 보여 주는 카메라](av-slices.md#phase-65) | [✓ 65A #253](https://github.com/SaehwanPark/drive-lets-drive/issues/253) → [✓ 65B #254](https://github.com/SaehwanPark/drive-lets-drive/issues/254) | 현행과 후보를 같은 차로 비교해 고속 차폭이 커지고 오르막 출구·앞차·신호·정차선이 더 늦게 보이지 않는다. |
| [66 · R32와 NSX의 독립 차체](av-slices.md#phase-66) | [✓ 66A #255](https://github.com/SaehwanPark/drive-lets-drive/issues/255) → [✓ 66B #256](https://github.com/SaehwanPark/drive-lets-drive/issues/256) → [✓ 66C #257](https://github.com/SaehwanPark/drive-lets-drive/issues/257) | 두 대 모두 차량 기준 V를 통과하고 Broad St Coupe와도 무채색·후면·측면에서 혼동되지 않는다. |
| [67 · 이름 없이 듣는 두 엔진](av-slices.md#phase-67) | [✓ 67A #258](https://github.com/SaehwanPark/drive-lets-drive/issues/258) → [✓ 67B #259](https://github.com/SaehwanPark/drive-lets-drive/issues/259) | R32·NSX가 각각 음향 기준 S를 통과하고 같은 4,000rpm에서도 가속·타력과 공간 위치가 구별된다. |
| [68 · 하루나산 대표 추격전](av-slices.md#phase-68) | [✓ 68A #260](https://github.com/SaehwanPark/drive-lets-drive/issues/260) → [✓ 68B #261](https://github.com/SaehwanPark/drive-lets-drive/issues/261) → [✓ 68C #262](https://github.com/SaehwanPark/drive-lets-drive/issues/262) | R32와 NSX의 양쪽 역할에서 옹벽·숲·계곡이 화면과 소리에 동시에 반응한다. 대표 장면이 두 작품의 기준을 모두 넘긴 뒤 확장한다. |
| [69 · 산길 일본차 5대](av-slices.md#phase-69) | [✓ 69A #263](https://github.com/SaehwanPark/drive-lets-drive/issues/263) → [✓ 69B #264](https://github.com/SaehwanPark/drive-lets-drive/issues/264) → [✓ 69C #265](https://github.com/SaehwanPark/drive-lets-drive/issues/265) | 각 차 V·S와 운전석을 통과한다. GC8·에보 VI의 상호 혼동과 AE86·NSX의 팝업 의존을 해소한다. |
| [70 · Legends 5대](av-slices.md#phase-70) | [✓ 70A #266](https://github.com/SaehwanPark/drive-lets-drive/issues/266) → [✓ 70B #267](https://github.com/SaehwanPark/drive-lets-drive/issues/267) → [✓ 70C #268](https://github.com/SaehwanPark/drive-lets-drive/issues/268) → [✓ 70D #269](https://github.com/SaehwanPark/drive-lets-drive/issues/269) | 차별 V·S와 기록 호환을 확인한다. 911 세대, 두 프로토타입 및 하이브리드의 에너지 단계가 섞이지 않는다. |
| [71 · 일반차 8대와 도심 차고](av-slices.md#phase-71) | [✓ 71A #270](https://github.com/SaehwanPark/drive-lets-drive/issues/270) → [✓ 71B #271](https://github.com/SaehwanPark/drive-lets-drive/issues/271) → [✓ 71C #272](https://github.com/SaehwanPark/drive-lets-drive/issues/272) → [✓ 71D #273](https://github.com/SaehwanPark/drive-lets-drive/issues/273) | 각 차의 시각·음향 참조와 게임 사양 차이를 명시한다. 8대 각각 V·S, 구매·부품·저장·선택 이미지를 통과한다. |
| [72 · 조명과 접촉음](av-slices.md#phase-72) | [✓ 72A #274](https://github.com/SaehwanPark/drive-lets-drive/issues/274) → [✓ 72B #275](https://github.com/SaehwanPark/drive-lets-drive/issues/275) | 한낮·노을·심야에서 차체·노면·공간을 구분한다. 소리와 빛이 물리 이벤트를 앞서거나 뒤늦게 남지 않는다. |
| [73 · 하루나산 전 구간과 뉘르부르크링](av-slices.md#phase-73) | [✓ 73A #276](https://github.com/SaehwanPark/drive-lets-drive/issues/276) → [✓ 73B #277](https://github.com/SaehwanPark/drive-lets-drive/issues/277) → [✓ 73C #278](https://github.com/SaehwanPark/drive-lets-drive/issues/278) | 다섯 경로마다 HUD 없이 장소가 구별된다. 기존 입력으로 출구·기준점과 판정 틱을 보존한다. |
| [74 · 필라델피아와 운전 연습](av-slices.md#phase-74) | [✓ 74A #279](https://github.com/SaehwanPark/drive-lets-drive/issues/279) → [✓ 74B #280](https://github.com/SaehwanPark/drive-lets-drive/issues/280) | 차에서 본 거리와 도보 높이의 근접부가 일관된다. 도심 영업과 연습에서 필요한 정보를 놓치지 않는다. |
| [75 · 첫 화면부터 경기 결과까지](av-slices.md#phase-75) | [✓ 75A #281](https://github.com/SaehwanPark/drive-lets-drive/issues/281) → [✓ 75B #282](https://github.com/SaehwanPark/drive-lets-drive/issues/282) | 이름 없이 차량을 고를 수 있고 주행 중 중복 계기와 전환 방해가 없다. 우마무스메와의 장면별 우위를 확인한다. |
| [76 · 최적화 전 품질 확정](av-slices.md#phase-76) | [✓ 76A #283](https://github.com/SaehwanPark/drive-lets-drive/issues/283) → [✓ 76B #284](https://github.com/SaehwanPark/drive-lets-drive/issues/284) | 차종별 V·S와 통합 주행에서 FH6 동급 이상, 우마무스메 비교 우위를 독립 판정한다. 미달 장면을 수정한 뒤 같은 빌드로 확정한다. |
| [77 · 품질 보존과 배포 후보](av-slices.md#phase-77) | [✓ 77A #285](https://github.com/SaehwanPark/drive-lets-drive/issues/285) → [✓ 77B #286](https://github.com/SaehwanPark/drive-lets-drive/issues/286) | 76B의 품질 원본을 지킨다. 표준 환경에서 정상 동작·복구와 시청각 완성도를 판정하고 공개 배포는 별도로 둔다. |

---

<a id="drive"></a>

## Phase 51~62 · 운전하자운전

**[1.84.1 통합 검증](drive-candidate.md)** · [단계별 검증 기록](drive-results.md) · [상세 계획과 공통 Pass Gate](drive.md#criteria) · [차량과 트로피 규칙](drive.md#rules) · [리브랜딩 전환표](drive.md#rename)

필라델피아 도심·뉘르부르크링 서킷·하루나산을 동등한 주행 모드로 제공하고 운전 연습을 분리한다. [1.67.1 후보](haruna-candidate.md)를 기준으로 아래 순서대로 검증한다. 각 행의 모든 슬라이스가 통과해야 다음 단계에 진입한다.

| Phase | 목표 | 구현 순서 |
| --- | --- | --- |
| [51](drive.md#phase-51) | 배틀 승패와 역할 교대 | [✓ 51A #203](https://github.com/SaehwanPark/drive-lets-drive/issues/203) · [✓ 51B #204](https://github.com/SaehwanPark/drive-lets-drive/issues/204) |
| [52](drive.md#phase-52) | 결승 뒤 대기 설정 | [✓ 52A #205](https://github.com/SaehwanPark/drive-lets-drive/issues/205) · [✓ 52B #206](https://github.com/SaehwanPark/drive-lets-drive/issues/206) |
| [53](drive.md#phase-53) | 전방 시야와 계기판 | [✓ 53A #207](https://github.com/SaehwanPark/drive-lets-drive/issues/207) · [✓ 53B #208](https://github.com/SaehwanPark/drive-lets-drive/issues/208) |
| [54](drive.md#phase-54) | 산길과 서킷 미니맵 | [✓ 54A #209](https://github.com/SaehwanPark/drive-lets-drive/issues/209) · [✓ 54B #210](https://github.com/SaehwanPark/drive-lets-drive/issues/210) |
| [55](drive.md#phase-55) | 세 주행과 운전 연습 | [✓ 55A #211](https://github.com/SaehwanPark/drive-lets-drive/issues/211) |
| [56](drive.md#phase-56) | 공용 차량 목록과 가명 | [✓ 56A #212](https://github.com/SaehwanPark/drive-lets-drive/issues/212) |
| [57](drive.md#phase-57) | 서킷·산길 차량 통합 | [✓ 57A #213](https://github.com/SaehwanPark/drive-lets-drive/issues/213) · [✓ 57B #214](https://github.com/SaehwanPark/drive-lets-drive/issues/214) · [✓ 57C #215](https://github.com/SaehwanPark/drive-lets-drive/issues/215) |
| [58](drive.md#phase-58) | 무충돌 완주 판정 | [✓ 58A #216](https://github.com/SaehwanPark/drive-lets-drive/issues/216) · [✓ 58B #217](https://github.com/SaehwanPark/drive-lets-drive/issues/217) |
| [59](drive.md#phase-59) | 트로피 진열장 | [✓ 59A #218](https://github.com/SaehwanPark/drive-lets-drive/issues/218) |
| [60](drive.md#phase-60) | 운전석 시점 | [✓ 60A #219](https://github.com/SaehwanPark/drive-lets-drive/issues/219) · [✓ 60B #220](https://github.com/SaehwanPark/drive-lets-drive/issues/220) |
| [61](drive.md#phase-61) | 운전하자운전 리브랜딩 | [✓ 61A #221](https://github.com/SaehwanPark/drive-lets-drive/issues/221) · [✓ 61B #222](https://github.com/SaehwanPark/drive-lets-drive/issues/222) · [✓ 61C #223](https://github.com/SaehwanPark/drive-lets-drive/issues/223) · [✓ 61D #224](https://github.com/SaehwanPark/drive-lets-drive/issues/224) |
| [62](drive.md#phase-62) | 통합 후보 판정 | [✓ 62A #225](https://github.com/SaehwanPark/drive-lets-drive/issues/225) |

<a id="mountain-pass"></a>

## Phase 41~50 · Mountain Pass — 하루나산 배틀

**50A 통과 · [검증 기록](mountain-results.md) · [1.67.1 통합 후보](haruna-candidate.md)** 1.55.0을 기준으로 하루나산 9.307km에서 양방향 배틀을 검증하고 순정 일반차 8대에 일본차 5대를 추가했다. [공통 기준](mountain-pass.md#criteria)에 따라 15개 이슈를 순서대로 처리했다. Phase 45~47에는 [차량별 기준](mountain-pass.md#cars)을 적용하고 [추가 검사](mountain-pass.md#expand)는 변경 범위와 실패에 따라 선택했다. 같은 ZIP으로 심야 다운힐 Classic과 주간 업힐 Breakaway에서 두 차량의 완주와 성능을 확인했다.

| 단계 | 산출물 | 통과 기준 요약 | 수직 슬라이스 |
| --- | --- | --- | --- |
| [41](mountain-pass.md#phase-41) | 비순환 시험로 | 양 끝의 연결 오류 없이 양방향으로 완주하고 기존 GP 입력 1개를 재현한다. | [#173](https://github.com/SaehwanPark/drive-lets-drive/issues/173) |
| [42](mountain-pass.md#phase-42) | 하루나산과 개인 기록 | 실제 선형과 충돌면을 대조하고 연습 2구간과 고스트 1개를 확인한다. | [#174](https://github.com/SaehwanPark/drive-lets-drive/issues/174) · [#175](https://github.com/SaehwanPark/drive-lets-drive/issues/175) |
| [43](mountain-pass.md#phase-43) | 경사별 AI와 코너 안내 | 일반차 2대의 양방향 Pro 4회에서 이탈과 벽 접촉이 없다. | [#176](https://github.com/SaehwanPark/drive-lets-drive/issues/176) |
| [44](mountain-pass.md#phase-44) | 1대1 추격전 | 기동 4건과 2라운드, Classic 교대와 Breakaway 3초 경계를 확인한다. | [#177](https://github.com/SaehwanPark/drive-lets-drive/issues/177) · [#178](https://github.com/SaehwanPark/drive-lets-drive/issues/178) |
| [45](mountain-pass.md#phase-45) | Subaru Impreza WRX STi GC8 | Schuylkill AWD와 방향 전환·재가속을 비교한다. | [#179](https://github.com/SaehwanPark/drive-lets-drive/issues/179) |
| [46](mountain-pass.md#phase-46) | Mitsubishi Lancer Evolution VI GSR | GC8과 헤어핀 탈출을 비교하고 좌우 구동력과 총 토크를 검증한다. | [#180](https://github.com/SaehwanPark/drive-lets-drive/issues/180) |
| [47](mountain-pass.md#phase-47) | Skyline GT-R R32 · AE86 · NSX NA1 | 세 차의 구동 배분·관성 주행·미드십 하중 이동과 차종별 공통 검사를 통과한다. | [#181](https://github.com/SaehwanPark/drive-lets-drive/issues/181) · [#182](https://github.com/SaehwanPark/drive-lets-drive/issues/182) · [#183](https://github.com/SaehwanPark/drive-lets-drive/issues/183) |
| [48](mountain-pass.md#phase-48) | 왕복과 라이벌 | 솔로 1회와 4구간 대회 1회, 승점 81조합과 재접속을 확인한다. | [#184](https://github.com/SaehwanPark/drive-lets-drive/issues/184) · [#185](https://github.com/SaehwanPark/drive-lets-drive/issues/185) |
| [49](mountain-pass.md#phase-49) | 산림과 심야 시야 | 주간·심야 2장면의 경계·등화·가림과 음향을 대조한다. | [#186](https://github.com/SaehwanPark/drive-lets-drive/issues/186) |
| [50](mountain-pass.md#phase-50) | 통합 후보 판정 | 같은 ZIP에서 두 렌더러 각 1경기의 결과·60초 표본과 기존 모드 회귀를 확인한다. | [#187](https://github.com/SaehwanPark/drive-lets-drive/issues/187) |

<a id="track-duel"></a>

## Phase 34~40 · 서킷 추격전과 주행 안내, 사운드

**Phase 40 통과.** [1.47.1 대회 후보](competition-release.md)를 기준으로 Phase 34~39의 변경을 순서대로 검증했다. [1.52.1 ZIP](track-duel-results.md#night)에서 S1 심야 추격전, GP 교대와 2대 레이스를 확인했다. [세부 판정과 촬영 조건](track-duel.md)에 따라 첫 주행을 녹화하고 배경음악 없이 원본과 45초 공유본, 모바일용 축소본을 만들었다. 외부 공개는 별도 결정이다.

| 단계 | 산출물 | 통과 기준 |
| --- | --- | --- |
| [34](track-duel-results.md#finish) | 1.48.0 완주 후 판정 | 추월·재추월 후 결승 순서와 Breakaway 3초 경계를 확인한다. |
| [35](track-duel-results.md#roster) | 1.49.0 상대 차량과 AI 난이도 | 같은 차와 다른 차의 선후행을 바꿔도 설정과 추월 여유가 맞는다. |
| [36](track-duel-results.md#limits) | 1.49.1 차량과 세팅별 한계 측정 | 같은 물리와 사양으로 횡가속·제동 측정을 재현한다. |
| [37](track-duel-results.md#guide) | 1.50.0 맞춤 코너 안내 | 별도 코너에서 안내 속도와 제동 시점을 대조하고 운전 입력과 기록을 보존한다. |
| [38](track-duel-results.md#effects) | 1.51.0 주행 효과음 | 화면과 소리의 시점, 반복 경계, 음량과 보이스 예산을 확인한다. |
| [39](track-duel-results.md#music) | 1.52.0 대회용 오리지널 유로비트 | 교대 중 연속 재생, 음소거와 복귀, 지연 로딩을 확인한다. |
| [40](track-duel-results.md#night) | 1.52.1 통합 확인과 심야 S1 영상 | [짧은 확인 세 건](track-duel.md#phase-40)과 원본·공유본·축소본의 화면, 주행음과 재생을 확인한다. |

<a id="competition"></a>

## Phase 26~33 · 뉘르부르크링 서킷 대회 계획

**Phase 33 통과.** 세 코스와 차량 13대로 [공통 기준](competition.md#criteria)과 각 단계를 검사하고 [1.47.1 ZIP](competition-release.md)을 대회 후보로 채택했다. [Phase 25 후보](legends-release.md)는 기존 기록과 고스트의 이전 기준이다. [실시간 성능표](competition-performance.md)와 [재현 절차](competition-release-replay.md)를 함께 확인한다. 외부 배포는 별도 결정이다. 피트스탑과 온라인 대전은 범위에서 제외한다.

| 단계 | 산출물 | Pass Gate 요약 | 이슈 |
| --- | --- | --- | --- |
| [Phase 26](competition.md#phase-26) · [1.41.0](competition-selection.md) | 13대 공통 메뉴 | 39조합에서 기존 사양과 기록 보존 | [#152](https://github.com/SaehwanPark/drive-lets-drive/issues/152) |
| [Phase 27](competition.md#phase-27) · [1.42.0](competition-ghosts.md) | 순정 기준 24개 추가 | 39개 재생 및 실패 복구 | [#153](https://github.com/SaehwanPark/drive-lets-drive/issues/153) |
| [Phase 28](competition.md#phase-28) · [1.43.0](competition-live.md) | 공유 물리와 경쟁 AI | 117회 대결 주행과 접촉·복구 검증 | [#154](https://github.com/SaehwanPark/drive-lets-drive/issues/154) |
| [Phase 29](competition.md#phase-29) · [1.44.0](competition-battle.md) | Classic과 선택형 Breakaway | 교대·유효 추월·무제한 반복 판정 | [#155](https://github.com/SaehwanPark/drive-lets-drive/issues/155) |
| [Phase 30](competition.md#phase-30) · [1.45.0](competition-race.md) | 정지 출발과 순위·완주 | 기본 대회 117회와 랩 경계 검증 | [#156](https://github.com/SaehwanPark/drive-lets-drive/issues/156) |
| [Phase 31](competition.md#phase-31) · [1.46.0](competition-grids.md) | 2·4·6·8대와 네 난이도 | 대수별 예산과 난이도 순서 검증 | [#157](https://github.com/SaehwanPark/drive-lets-drive/issues/157) |
| [Phase 32](competition.md#phase-32) · [1.47.0](competition-events.md) | 3전 종합 순위와 배틀 도전 | 득점·동률·저장 복구 검증 | [#158](https://github.com/SaehwanPark/drive-lets-drive/issues/158) |
| [Phase 33](competition.md#phase-33) · [1.47.1](competition-release.md) | 동일 ZIP의 회귀와 재현 자료 | 모든 필수 조건 통과 후 후보 채택 | [#159](https://github.com/SaehwanPark/drive-lets-drive/issues/159) |

<a id="legends"></a>

## Phase 18~25 · Nürburgring Legends 계획

서킷 전용 5대를 기록 주행 사양으로 제공한다. 세 코스에서 연습과 타임 어택을 지원하고, 북쪽 20.832km에서 역사적 기록에 도전한다. 기존 도심 8대와 서킷 물리 3의 기록은 보존한다.

**[Phase 18](legends-reference.md)·[19](legends-physics.md)·[20](legends-manthey.md)·[21](legends-electric.md)·[22](legends-hybrid.md)·[23](legends-sprint.md)·[24](legends-challenge.md)·[25](legends-release.md) 통과** · [공통 판정 기준](legends.md#criteria)에 따라 1.40.1 ZIP을 출시 후보로 채택했다. 북쪽 검증 15랩의 [차량별 중앙값](legends-sectors.md)은 실차 대비 오차가 최대 0.432%로 모두 ±3%와 ±1% 목표를 충족했다. [같은 ZIP의 재현 절차](legends-release-replay.md)와 [별도로 결정할 외부 배포 범위](legends-release.md#scope)를 확인한다.

| 단계 | 산출물 | 다음 단계 진입 또는 후보 채택 기준 | 이슈 |
| --- | --- | --- | --- |
| [Phase 18](legends.md#phase-18) | 실차 자료와 코스 기준선 | 5대 × 10지점의 자료와 결측, 독립 검증 구간·허용폭·권리 범위를 확정한다. | [#135](https://github.com/SaehwanPark/drive-lets-drive/issues/135) |
| [Phase 19](legends.md#phase-19) | 서킷 물리와 한계 주행 AI | 400km/h 시험과 물리 3의 기존 24개 입력 재생을 통과한다. | [#136](https://github.com/SaehwanPark/drive-lets-drive/issues/136) |
| [Phase 20](legends.md#phase-20) | 포르쉐 911 만타이 두 대 | GT2 RS와 GT3 RS의 공력과 구간 성능, 실차 2.089초 차이를 대조한다. | [#137](https://github.com/SaehwanPark/drive-lets-drive/issues/137) |
| [Phase 21](legends.md#phase-21) | Volkswagen ID.R | 모터 출력·회생 한계·가변 윙과 기준 랩을 검증한다. | [#138](https://github.com/SaehwanPark/drive-lets-drive/issues/138) |
| [Phase 22](legends.md#phase-22) | Mercedes-AMG ONE | Race Plus 차고·하이브리드 배분·공력 전환과 기준 랩을 검증한다. | [#139](https://github.com/SaehwanPark/drive-lets-drive/issues/139) |
| [Phase 23](legends.md#phase-23) | Porsche 919 Hybrid Evo | 369.4km/h 실측값과 최고속도·정상부 접지·기준 랩을 대조한다. | [#140](https://github.com/SaehwanPark/drive-lets-drive/issues/140) |
| [Phase 24](legends.md#phase-24) | Legends 선택과 기록 도전 | 메달 경계, 세 입력, 한영 화면과 개인·기준 고스트 격리를 확인한다. | [#141](https://github.com/SaehwanPark/drive-lets-drive/issues/141) |
| [Phase 25](legends.md#phase-25) | 통합 검증과 출시 후보 | 동일 후보의 신규 225랩, 기존 72조건, 도심 회귀와 성능·배포 예산을 확인한다. | [#142](https://github.com/SaehwanPark/drive-lets-drive/issues/142) |

<a id="post-launch"></a>

## Phase 12~17 · 도심과 서킷 주행 품질 개선 완료

[1.39.0 최종 판정](art-release.md)에서 [20개 작업의 근거와 직접 선행관계 24개](art-release.md#issues)를 대조했다. 다음 비교는 [공개 사이트](https://saehwanpark.github.io/drive-lets-drive/)와 내용이 일치한 **1.39.0 ZIP**을 기준으로 삼는다. [게임 소스와 SHA-256](art-release.md#baseline)으로 판본을 확인한다.

[Phase 12 기준선](art-baseline.md)을 1.26.0에서 확정했다. [고정 장면 10곳과 공통 판정 기준](artwork.md#criteria)을 사용한다. 시각 변경마다 실제 주행 스크린샷을 비교하고 영상은 Phase 17의 최종 검토에만 사용한다. 충돌·접지·시야·성능 기준을 모두 지켜야 한다.

[Phase 13 차량과 바퀴](art-vehicles.md)에서 1.27.0의 FF 시안 세 가지와 8차종의 제동·연석·뱅크·이륙을 대조했다. 같은 물리 버전에서 차종별 기록과 고스트를 유지한다.

방호벽을 스칠 때 급정지하는 현상을 [1.27.1 별도 물리 변경](art-rails.md)에서 수정했다. Phase 14부터 서킷 접촉과 고스트에 물리 3을 적용했다.

[Phase 14 노면·시설·숲](art-circuits.md)에서 1.28.0의 경계 접지, 전체 방호벽 이음매와 원경 전환, 144조건 완주와 192쌍의 연습을 검증했다.

[Phase 15 필라델피아 거리](art-city.md)에서 1.29.0의 구역별 상점과 가시성, 3,897개 소품, 대기열 재출발과 44개 앵커, 두 언어의 면허 발급부터 정산·복원을 대조했다.

[Phase 16 조명과 카메라](art-light.md)에서 1.30.0의 야간 승차와 제동판·코너 출구를 비교했다. 카메라와 조명을 나눠 바꾼 후 합쳐서 주야간, 동작 줄이기, 동적 해상도와 HUD를 검증했다.

[1.31.0 강변과 교량](art-waterfront.md)에서 1.30.1 검사 중 발견한 수면 주행과 도심 재시작 문제를 수정했다. 새 도심 접촉 기록과 기존 서킷 물리 3을 함께 사용한다.

[1.32.0 노면과 안내](art-streets.md)는 차로가 이어지는 135곳의 도색, 실제 교차로의 정지선, 전차 선로와 포트홀 위치, 서킷의 원거리 안내를 다룬다. 도심과 서킷의 물리·기록은 그대로다.

[1.33.0 승하차 제동](art-braking.md)은 자동 정차 때의 급가속과 멈춰 있던 타이어를 고쳤다. 정렬이 길어진 두 장면의 기존 입력과 새 비교 입력을 따로 보관한다. 서킷 기록은 계속 물리 3을 사용한다.

[1.34.0의 시계탑과 광장](art-depth.md)에서 네 시간대의 시계 바늘, 상층 창에 비치는 맞은편 지붕, 현관과 광장의 마감을 확인했다. 승하차 제동과 고스트 기록 조건은 유지한다.

[1.35.0의 출발선과 갓길](art-track-wear.md)은 72랩의 바퀴 경로, 출발 칸과 계측선의 높이, 풀 구역 전환과 카루셀의 명암을 확인했다. 1.27.1부터 쓰는 서킷 물리와 시간 기록은 그대로다.

[1.36.0의 차체와 뒷유리](art-coat.md)에는 실제 도시의 하늘과 가까운 외벽·등화를 반영했다. 8차종에서 입력·교통·가림이 같은 64쌍으로 검사했다.

[1.36.1의 도심 접지](art-stance.md)는 첫 틱 전 바퀴가 도로에 잠기던 현상과 그늘이 노면 아래로 가려지던 현상을 고쳤다. 여덟 차종의 처음 두 자세와 노면별 표시 순서를 검증했다.

[1.37.0의 원경과 창 조명](art-skyline.md)에서 WebGL2에 빠진 강변 철교와 건물을 복원하고, 올드 시티에서 같은 방과 그 반사에 불이 들어오는지 확인했다. 1.36.2 후보를 철회하고 #114에서 새 배포본을 검증했다.

[1.38.0 후보 검증](art-candidate.md)에서 세 가지 조작과 고스트, 도심·북쪽의 장거리 주행, 두 렌더러의 10장면과 실시간 예산을 대조했다. [재현 절차](art-candidate-replay.md)에는 철회한 후보와 실패 입력을 분리해 뒀다.

[1.39.0 주행 영상](art-motion.md)에서 1.38.0의 구역 경계와 남쪽 오르막에서 드러난 등화와 그림자 문제를 수정했다. [촬영 절차](art-motion-replay.md)에 따라 각 프레임을 조작, 접지와 게임 음향에 맞췄다. [열 장면 비교](art-release.md#views)와 [일곱 영상의 확인 시점](art-release.md#clips)을 함께 기록했다.

| 단계 | 범위 | 단계 통과 조건 | 통과한 검증 이슈 |
| --- | --- | --- | --- |
| [Phase 12](artwork.md#phase-12) | 비교 도구와 충돌 기준선 | 10장면 반복 촬영과 접촉 감사에서 정상 사례와 실패 사례를 구별한다. | [#100](https://github.com/SaehwanPark/drive-lets-drive/issues/100) |
| [Phase 13](artwork.md#phase-13) | 차량과 바퀴의 움직임 | 8차종의 외관과 접지 표현을 개선하고 동일 입력의 차체 반응을 유지한다. | [#103](https://github.com/SaehwanPark/drive-lets-drive/issues/103) |
| [Phase 14](artwork.md#phase-14) | 세 서킷의 노면과 주변 환경 | 6장면, 144조건 완주, 192건 연습 재시작과 고스트 검증을 통과한다. | [#107](https://github.com/SaehwanPark/drive-lets-drive/issues/107) |
| [Phase 15](artwork.md#phase-15) | 필라델피아 거리와 교통 | 4장면과 기둥 파손·교통·면허·정산을 확인한다. | [#110](https://github.com/SaehwanPark/drive-lets-drive/issues/110) |
| [Phase 16](artwork.md#phase-16) | 빛과 카메라 | 주야간 가독성과 HUD를 보존하고 양쪽 렌더러에서 프레임 예산을 지킨다. | [#113](https://github.com/SaehwanPark/drive-lets-drive/issues/113) |
| [Phase 17](artwork.md#phase-17) | 최종 후보와 검증 보고서 | 동일 후보의 화면·장거리 회귀·음향 포함 영상과 배포 자료를 대조한다. | [#116](https://github.com/SaehwanPark/drive-lets-drive/issues/116) |

## 1. 마일스톤 기반 6단계 로드맵

**v1.0.0 · 데스크톱 Chrome** — [Phase 4](phase-4.md)와 [Phase 5](phase-5.md)를 마쳤다. [GitHub Pages](https://saehwanpark.github.io/drive-lets-drive/)에서 실행할 수 있다. [출시 검증](validation-1.0.0.md)은 WebGPU·WebGL2의 주행과 정산, [릴리스](https://github.com/SaehwanPark/drive-lets-drive/releases/tag/v1.0.0)는 배포 파일과 공개 주소의 대조 결과를 담는다.

**출시 이후 변경 사항**은 [주행·설정·언어 개선 검증](quality.md)과 [차체·거리·야간 조명 전후 비교](visual-comparison.md)에 기록했다. [1.9.1 통합 검증](validation-1.9.1.md)에서 기존 저장 파일과 전체 경로, 실제 시간 주행 결과를 확인할 수 있다. [1.10.0~1.13.0 도심 주행 검증](road-tests.md)에 #40~#43의 키보드 회전, 위험 접근 대응, 화면 내 교통 유지와 기둥 파손 결과를 정리했다.

**1.14.1~1.18.1**에서 [접지와 드라이빙 센터](driving-center.md)를 추가했다. 신규 운전자는 기능 시험과 필라델피아 도로주행을 통과하면 영업을 시작한다. 기존 정상 저장과 백업은 면허를 인정한다. 휠스핀 개선과 연습·시험, 진행 저장을 검증하고 같은 코스에서 8차종의 72개 조건을 비교했다.

**1.19.0**에서 [저속 접지와 키보드 가속](driving-center.md)을 조정했다. 드라이빙 센터와 시내에서 계기판 65km/h까지 네 바퀴가 구르도록 하고 W·↑를 계속 누르면 코너 진입과 탈출에 맞춰 가속량을 조절한다. 순정과 전 부품 2단계의 576조건, 순정 코스 72조건과 Chrome 두 렌더링 경로에서 검증했다.

**1.19.1**에서 [직선 가속과 접지 회복](driving-center.md)을 보완했다. W·↑를 유지한 채 변속하거나 자갈과 선로를 통과할 때 바퀴별 접지 여유에 맞춰 페달을 조절한다. 탄성 범위 안에서 작동하는 구동륜은 접지 이용률이 높아도 마찰 경고를 내지 않는다.

**1.20.0**에서 [코너 재가속과 마우스 복귀](driving-center.md)를 조정했다. 주행 중 다시 가속할 때 가볍게 밟고, 앞이 밀리거나 뒤가 돌아가는 움직임을 줄였다. 마우스를 멈추면 중립으로 돌아오고 반대 방향으로 살짝 움직이면 더 빨리 풀린다. 연습과 두 시험에서도 시내와 같은 마우스·앞바퀴 눈금을 보여 준다.

[솔로 서킷 초기 계획](circuit-roadmap.md)에서 Phase 6~11의 통과 기준과 구현 이슈 19건을 확인할 수 있다. 아래는 단계별 실제 결과다.

**Phase 11 · 1.25.0 완료** · [144회 완주와 720회 기동 기준선, 조정 전후](circuit-tuning.md)에 따라 급제동과 코너 탈출 시 접지를 개선했다. [통합 검증](circuit-release.md)에서 세 종류 입력의 조정 전후 432쌍, 별도 시드의 연속 720랩, 두 Chrome 경로의 기록과 고스트, 주야간 성능, 면허와 영업 저장을 확인했다.

**Phase 10** · [세 코스의 코너와 섹터 연습, 고스트, 코너 안내와 보닛 시점](circuit-driving.md)을 추가하고 [재시작·기록 격리 및 주야간 성능](circuit-validation.md)을 확인했다.

**Phase 9** · [1968년 남쪽 코스](circuit-sources.md)를 복원하고 [급경사 복구](circuit-validation.md)를 확인했다.

**Phase 8** · [북쪽 코스의 T13 계측과 구간별 하중](circuit-validation.md)을 확인했다.

**Phase 7** · [GP 자유 주행과 타임 어택](circuit-validation.md)을 첫 화면에 연결했다.

**Phase 6** · [3D 시험장과 AI 실입력 검증](circuit-validation.md)을 통과했다.

**v0.4.1 당시 판정** — Phase 3에서 게임 시스템을 동결했다. 미니 시티 27건, 필라델피아 256조건과 전체 1,892쌍의 순정 FF·혼합 조건 주행, 자연 배차 24회에서 684건 정산, 실제 정산 기반 최종 차량 구매와 재접속을 확인했다. [검증 기록](validation-0.4.1.md)에 조건·수치·반례·재현 명령을 남겼다. 아래 버전별 수치는 각 버전 당시의 기록이다.

**Chrome v1.0 범위** — [개발 기록과 PR](https://github.com/SaehwanPark/drive-lets-drive/issues/6)을 공개했다. 데스크톱 Google Chrome의 WebGPU 기본 경로와 WebGL2 폴백, GitHub Pages 및 동일한 정적 ZIP을 대상으로 한다. Safari·Firefox는 별도 호환성 작업이다. itch.io 배포·스토어 자료·플랫폼 QA는 제품이 충분히 성숙한 뒤 별도로 검토한다.

**사람 주행 평가는 비동기·선택 사항이다.** 직접 주행, 외부 참가자 평가, 차종·영상 비교와 주관적 손맛·재미·멀미는 [선택 기록지](human-playtest.md)에 따로 남긴다. 미실시 상태로도 다음 Phase 진입·병합·v1.0 배포가 가능하다. 자동 검사를 사람 평가로 집계하지 않는다. 과거 버전의 `Human Check`는 당시 기록이다.

**Phase 4 진입 근거** — 위 범위에서 Phase 0~3의 자동 검증과 배포 기준을 충족했다. 이후에는 시청각 개선, 첫 진입·설정·복구, 패키징과 검증에 집중했다.

### Phase 0: 엔진 스캐폴딩 및 자동 배포 환경
> **목표:** 프로젝트의 뼈대, 성능 원칙, 헤드리스 실행 경계, 오픈소스 관리 및 자동 배포 파이프라인을 최초에 확립한다.

* **핵심 산출물:**
  * Vite + TypeScript + Three.js(`WebGPURenderer` + WebGL2 폴백) + Rapier 싱글스레드 WASM 초기화.
  * 120Hz 고정 타임스텝 루프, 제로 할당 유틸리티, 분리형 DOM HUD 레이어.
  * DOM·렌더러·오디오 없이 Node.js에서 동일 120Hz 루프를 구동할 수 있는 **헤드리스 시뮬레이션 코어 경계** 및 결정론적 시드/입력 로그 기반 최소 스모크 러너(개발 전용, 프로덕션 번들 제외).
  * `LICENSE`(MIT), `assets-manifest.json`, GitHub Actions 기반 GitHub Pages 자동 배포 파이프라인.
* **Pass Gate (통과 기준):** 빈 3D 씬에서 물리 박스가 120Hz로 안정 작동하고, 동일 시뮬레이션 코어가 헤드리스 스모크 러너에서도 브라우저 없이 안정 스텝을 완료하며, `main` 푸시 시 GitHub Pages에 1분 내 자동 배포되고 FPS/메모리 디버그 오버레이가 정상 출력됨.
  * *당시 상태 (`v0.2.0`):* 로컬 코드·120Hz 물리 박스/헤드리스 스모크·실브라우저(`WebGPU→WebGL2`) FPS/드로우 콜/메모리 오버레이·배포 워크플로(`.github/workflows/deploy-pages.yml`) 구현 완료. 원격 `main` 푸시 및 GitHub Pages 활성화(Actions 소스) 후 실배포 시간 확인 필요.

**v0.4.1 확인 결과** — Phase 0 배포 기준을 충족했다. [PR #4](https://github.com/SaehwanPark/drive-lets-drive/pull/4)의 `main` 반영 후 [Pages 공개 주소](https://saehwanpark.github.io/drive-lets-drive/)에서 Chrome으로 42.8초에 호출 수락, 46.6초에 21km/h 주행을 확인했다. [배포 작업](https://github.com/SaehwanPark/drive-lets-drive/actions/runs/50581419635)은 48초에 끝났다. [배포 기록](validation-0.4.1.md#공개-배포와-chrome-주행)에 빌드와 시각, 전송량을 남겼다.

---

### Phase 1: 화이트박스 '손맛' 프로토타입
> **목표:** 도시 그래픽 없이 회색 테스트 트랙 위에서 **포르자–포르셰 언리시드급 주행감**만 집요하게 완성하고, AI 자동 검증 하네스를 연결한다.

* **핵심 산출물:**
  * 4륜 레이캐스트 서스펜션, 가감속 하중 이동(피치/롤 1.3~1.5배 시각 과장), Wide Slip Plateau 타이어 그립 곡선, 충돌 전복 방지 댐핑.
  * 키보드 속도 감응형 조향, 자동 카운터스티어, 마우스 스티어링/프리룩, Gamepad API 기본 입력.
  * 2단계 타이어 마찰음(Scrubbing → Skid) 및 다중 레이어 RPM 엔진음 프로토타입.
  * 노면 마찰계수 테스트 패드(아스팔트 / 자갈길 / 트롤리 선로).
  * **최소 헤드리스 MCP 서버(개발 전용 `stdio`) 및 리플레이 로그:** `reset`, `step`, `get_snapshot`, `get_events`, `load_preset`, `capture_replay`를 노출해 AI 테스트 플레이어가 가감속·정속 코너링·풀브레이킹·노면 전환·연석 충돌 시나리오를 자동 주행하고 이상치(NaN·전복·비정상 스핀/속도 폭주)를 사전 검출.
* **Pass Gate (통과 기준):** AI 테스트 플레이어(`.agents/skills/ai-playtest`)의 회색 트랙 자동 시나리오(3종 노면·구동계 프리셋 스위프 포함)에서 치명적 물리 이상 0건.
  * 선택 평가에서 한 차량으로 10분 이상 주행해 키보드와 마우스의 제동·하중 이동·코너 탈출 감각을 기록할 수 있다.
  * *당시 상태 (`v0.2.0`):* 헤드리스/MCP 도구 6종 및 AI 자동 시나리오 18/18 통과(치명적 물리 이상 0건). 주관적 '손맛'·10분 연속 주행(키보드/마우스) 판정은 `Human Check`로 대기.

---

### Phase 2: 코어 루프 버티컬 슬라이스
> **목표:** 4×4 블록 규모의 임시 미니 시티에서 게임의 처음부터 끝까지 한 사이클이 돌아가는 상태를 자동 주행으로 검증한다.

* **핵심 산출물:**
  * 방향성 도로 그래프(Road Graph) + 유턴 페널티가 적용된 동적 A* 내비게이션 + 이탈 재탐색 + 3D 바닥 가이드 라인.
  * 간소화 IDM 기반 5종 NPC 아키타입(방향지시등 예고 포함), 시분할 AI(10Hz), 하이브리드 물리 전환, 교착 방지 타이머.
  * 자동 커브 정차 시퀀스(Kinematic 보간 + 비상등 점멸 + 진입 방식 판정 + 가속 키 딜레이 캔슬).
  * 승객 티어 3종(일반/VIP, 지각 임박, 스릴 선호)의 호출 수락 → 운송 → G-force/위험 배율 정산 루프.
  * **MCP 코어 루프 시나리오 확장:** `list_scenarios`, `spawn_call`, `trigger_trouble`, 내비 경로/정산 이벤트 스냅샷을 추가해 AI 테스트 플레이어가 승객 티어별 연속 운송, 이탈 재탐색(유턴 강요 방지), 자동 정차(`Smooth`/`Skid`/`Stylish` 및 `W` 캔슬), 정차 중 추돌 면제, 교착 해제 타이머를 헤드리스로 자동 검증.
* **Pass Gate (통과 기준):** AI 헤드리스/MCP 테스트에서 3종 승객 티어 각 3회 이상 연속 호출 완주·교착/재탐색 회귀 0건.
  * 선택 평가에서 첫 방문자가 도움 없이 3건을 완주하는지와 재미에 관한 의견을 기록할 수 있다.
  * *당시 상태 (`v0.3.0`):* 4×4 미니 시티·공유 도로 그래프·동적 A*·IDM 5종 NPC·자동 커브 정차·승객 티어 3종·3계층 내비게이션 HUD/오디오 및 MCP 9종 도구 구현 완료. 멀티 시드(`20261219`, `1337`, `99999`) AI 헤드리스 스위트에서 3종 티어 각 3회 정산(위치 보정 허용) 및 교착/재탐색/정차 면제/스마트 우회 8/8 통과(Phase 1 18/18 포함, 치명적 물리 이상 0건). 외부 공유 플레이테스트("별도 설명 없이 3회 이상 연속 호출 완주 + 재미 피드백") 및 Phase 1 주관적 손맛·Phase 0 원격 배포 확인은 `Human Check`로 대기.

---

### Phase 3: 필라델피아 압축 맵 및 콘텐츠 확장 (Feature Freeze)
> **목표:** 임시 맵을 실제 필라델피아 2×2km 무대로 교체하고 차량 성장·동적 도시 시스템을 완성한 뒤 **기능 추가를 동결(Feature Freeze)**한다.

* **핵심 산출물:**
  * 직접 설계한 OSM 태그 GeoJSON 기반 필라델피아 4대 구역(센터 시티/브로드 St, 파크웨이/켈리 드라이브, 올드 시티/사우스 필리, I-676 일부) 및 핵심 랜드마크 5~6종 배치.
  * 200m×200m 공간 청크 분할 및 도시 데이터 팩(City Data Pack) 구조 분리.
  * FF / FR / AWD / RR 개성이 뚜렷한 차량 8종 및 성능 대 승차감 트레이드오프 튜닝 시스템.
  * 4단계 시간대(출근·주간·퇴근·심야) 순환, 시간대별 교통 밀도, 랜덤 트러블(사고·공사·정체) 및 스마트 우회 보상.
  * **헤드리스 전 구역 소크(Soak) & 밸런스 스위프:** MCP/CLI 러너로 4대 구역×4시간대×차종/튜닝 조합에 걸쳐 대량 호출·랜덤 트러블·청크(3×3) 경계 통과를 자동 실행해 도달 불가 호출, 끼임/맵 이탈, 영구 교착, 비정상 경제·ETA 편차를 조기 검출.
* **Pass Gate (통과 기준):** AI 헤드리스 소크 스위프에서 4개 구역 전 범위의 도달 불가 호출·끼임/낙하·NaN·영구 교착 0건을 통과하고, 스타터 차량에서 엔드게임 차량까지의 경제·성장 루프가 끊김 없이 작동함. **이 시점 이후 신규 기능 추가 금지.**
  * *당시 상태 (`v0.4.0`, Feature Freeze):* `uv` 기반 오프라인 OSM 파이프라인(`tools/osm-pipeline/`)으로 2×2km 압축 필라델피아 City Data Pack(234노드·552방향성 엣지·44커브 앵커·199건물·6랜드마크·28포트홀·10×10 200m 청크)을 생성하고, 3×3 정적 콜라이더 청크 활성화·8차종(`FF/FR/AWD/RR` 각 2종)·성능 대 승차감 튜닝 트레이드오프·스타터→엔드게임 경제/세이브·4단계 시간대 순환·랜덤 트러블·Garage UI·MCP `scene: "philly"` 확장을 구현 완료. `npm run soak` 7/7 통과(1,892/1,892 앵커 쌍 도달 가능, 3×3 활성 콜라이더 7~40/243, 4구역×4시간대 16개 표본 통과(표본 전체에 8차종 분산), 치명적 이상 0건), Phase 1 30/30 및 Phase 2 8/8 회귀 통과, 실브라우저(`WebGPU→WebGL2`) 71~73 드로우 콜/20,717 삼각형 확인. **이 시점 이후 v1.0까지 신규 기능 추가 동결(Feature Freeze).** 주관적 손맛·실기기 GPU 60fps·외부 공유 플레이테스트·원격 GitHub Pages 배포 확인은 `Human Check`로 대기.

#### Phase 2~3 검증 보완 결과

| v0.4.0에서 확인한 한계 | v0.4.1 확인 결과 | 재현 경로 |
|---|---|---|
| 미니 시티와 필라델피아에서 위치 보정 뒤에도 정산 가능 | 기존 검사에서 보정한 정산을 별도 집계한다. 연속 운송은 최초 배치 뒤 차량 이동 API 호출, 리셋, 시간 초과, 끼임, 물리 이상과 정산 불일치를 실패로 기록한다. 미니 시티는 3시드×3티어×연속 3건을 통과했다. | [공통 판정](../dev/headless/continuous.ts) · [보정 후 정산 반례](../tests/continuous.test.ts) |
| 1,892쌍은 그래프만 검사하고 16개 표본은 자동 트러블을 끔 | 서로 다른 44개 앵커의 1,892개 순서쌍을 주간 순정 FF로 모두 완주했다. 같은 경로에 차종·시간대·모드·승객·부품 864조건을 분산해 다시 1,892건을 정산했다. 구역 간 4경로×4시간대×8차종×2세팅 256회도 자동 트러블을 켜고 완주했다. 세 검사 모두 미해결 교착은 0건이었다. | [전체 경로](../dev/headless/anchors.ts) · [세팅 비교](../dev/headless/matrix.ts) |
| 모의 수입만으로 성장 검사 | 잔액 $0에서 20건 정산으로 $2,017을 벌어 터보와 최종 RR을 구매했다. 저장 후 잔액 $27에서 다음 호출까지 마쳐 $136을 확인했다. [Chrome 기본 배차](validation-0.4.1.md#chrome에서-빈-지갑으로-시작해-최종-차량-구매하기)는 FF 9건으로 $2,018을 벌고 같은 두 구매 뒤 재접속해 RR로 1건을 더 정산했다. | [성장·복원](../dev/headless/journeys.ts) · [브라우저 차고](../dev/browser/smoke.ts) |

[장거리 검사](../dev/headless/long-journeys.ts)는 자동 시간대 순환과 자연 배차를 함께 켰다. 기본 시작 위치에서 각 2시간 이상 달린 24회에서 승객 684명을 운송했다. 585건이 ETA 안에 도착했다. 위치 보정·리셋은 없었고 한 번은 운전 입력으로 후진해 빠져나왔다.

[별도 승객 비교](validation-0.4.1.md#같은-경로에서-승객과-가감속을-바꾼-경우)에서는 동일한 조건에서 운전 방식과 승객만 바꿔 768건을 주행했다. 이 중 765건이 수락 후 240초 안에 정산됐다. 같은 FF 한 경로에서 세 승객이 시간 초과했으며, 최초 입력을 대조한 연장 관찰에서 265.12초에 정산했다. 가감속을 제한한 같은 경로에서는 충돌 없이 136.45초에 정산했다.

실패 시 커밋·시드·호출 ID·출발/도착 앵커·최초 실패 틱·입력 로그를 보관한다. [독립 표본 검사](../dev/headless/soak.ts)의 보정 정산과 모의 수입은 연속 운송·실제 구매 통계에서 제외한다.

**기존 렌더링 예산 점검** — 21대9 화면에서 기존 100회 한도를 초과한 사례를 수정했다. 6건 운송 중 41,405프레임의 최고치는 WebGPU에서 112회에서 76회로 줄었고 WebGL2도 76회였다. [로컬 계측 기록](validation-0.4.1.md#드로우-콜과-프레임-간격)은 기준 기기에서의 Phase 4 성능 판정과 구분한다.

#### 차량 선택·업그레이드 체감 검증

[8차종 × 3모드 검사](../dev/headless/scenarios.ts)와 [부품 계약 테스트](../tests/upgrades-progression.test.ts)에 [동일 입력 측정](../dev/headless/handling.ts) 및 [승객 감점 대조](../dev/headless/comfort.ts)를 추가했다. 아래 1~3의 자동 검사 결과와 4의 선택적 사람 판정을 구분한다.

1. **차종 비교** — [제안서 §7.1](project-proposal.md#71-같은-조작에서-달라지는-차량-반응)의 순정 8대를 같은 모드·노면·진입 속도에서 동일한 120Hz 입력으로 비교한다. 일정 조향, 좌우 전환, 코너 탈출 가속, 선회 중 가속 해제 순으로 앞바퀴 조향각과 차체 반응(회전 반경·요 각속도·슬립각·탈출 속도)을 함께 기록한다.
2. **부품별 비교** — 각 차에서 순정과 한 부품만 1단계·2단계로 바꾼 설정을 비교한다(차당 9개, 총 72개). [제안서 §7.2](project-proposal.md#72-부품-하나를-바꿨을-때)의 항목을 측정하고, 차고 설명과 실제 효과가 일치하는지 확인한다. 특히 선로 보정값과 최종 접지력, 스프링과 안티롤 강성 수치를 구분한다.
3. **차고·저장 회귀** — A차 강화 → B차 선택 → A차 재선택 → 저장 후 재접속 순으로 진행한다. B차의 기존 설정이 유지되고 A차의 강화 효과가 중복 없이 복원되는지 같은 입력으로 대조한다.
4. **사람 판정(비동기·선택)** — 차명과 점수를 가리고 같은 구동 방식 두 차의 순서를 바꿔 반복 주행한다. 운전자가 어느 구간에서 조향·제동·가속을 어떻게 바꿨는지 설명하고 관측값과 일치하면 해당 차이의 체감을 확인한 것으로 기록한다. 구분하기 어려운 차종 쌍이나 부품은 따로 남겨 기존 프리셋 조정과 차고 설명 수정을 검토한다.

---

### Phase 4: AA급 체감 시청각 폴리싱 및 최적화

**v0.8.1 · Chrome 통과** — [시청각·프레임·전송량과 할당 기록](phase-4.md). M3 Max의 통합 GPU에서 WebGPU·WebGL2 기본 주행과 DRS 조절 주행 총 43,204프레임의 p95·p99가 모두 16.8ms 이내였다. 최대 73콜, 첫 전송량 약 2.09MB, 동시 음원 최대 16개, HUD 48쌍 일치. 주관적 체감은 미판정이며 힙 할당은 남아 있다.

> **목표:** 완성된 기능을 '오픈소스 데모'에서 **상업 인디 게임 수준의 시청각적 퀄리티와 60fps 안정성**으로 끌어올린다.

* **핵심 산출물:**
  * **실경과 주행 영상 비교:** [제안서 §5.3](project-proposal.md#53-실제-필라델피아-거리에서-살릴-단서)의 사진을 네 장면의 비교표에 붙이고 구역마다 닮은 점과 어색한 점을 하나씩 기록한다. 브로드 스트리트와 파크웨이에서 같은 차량으로 60km/h를 유지한 영상을 먼저 비교해 풍경이 주는 속도감 차이를 확인한다. 물리와 카메라를 고정해 주변 배치를 비교한 뒤, 같은 입력으로 시야각과 추적 거리를 각각 조정해 제동 지점·코너 출구의 가림을 확인한다. 체감과 멀미는 선택 평가로 둔다.
  * **스크린샷 비교표:** [제안서 §8.1](project-proposal.md#81-주행-스크린샷으로-비교하는-시각적-완성도)의 네 장면을 폴리싱 전에 캡처한다. *Forza Horizon 5*와 나란히 보고 장면별로 재질 반사·접지 그림자·노을의 거리감·야간 명암을 점검한다. *Motor Town*과는 주행 가독성과 매력을 비교한다. 같은 조건에서 다시 촬영해 전후 화면과 판정 근거를 함께 남긴다.
  * NPC 블롭 섀도우, 야간 가로등 라이트 풀 데칼, 건물 창문 인테리어 매핑 쉐이더, 젖은/마모된 아스팔트 거칠기 대비, 시간대별 HDRI 및 거리 안개 컬러 그레이딩.
  * 오디오 보이스 가상화, 턴바이턴 오디오 큐, 라디오 채널 스트리밍 BGM, 승객 탑승/정산 사운드 폴리싱.
  * `gltfpack`(Meshopt) + KTX2 텍스처 일괄 압축, `BatchedMesh`/`InstancedMesh` 정리, 기존 [DRS](../src/renderer/create-renderer.ts)의 부하 대응과 복귀 검증.
  * **개발용 실브라우저 어댑터 연계 점검(선택):** 헤드리스가 검증할 수 없는 렌더링·UX 항목(드로우 콜, DRS 동작, 시간대별 명도 대비, DOM HUD 가독성, 3D 쉐브론/커브 존 시인성)을 Playwright/CDP 등 개발 전용 브라우저 브리지로 자동 캡처·계측해 실기기 프로파일링과 병행.
* **Pass Gate (통과 기준):** 내장 GPU 노트북에서 혼잡 시간대 60fps 목표, 프레임당 드로우 콜 최대 100회, 첫 진입 전송량 20MB 이하. DRS 작동 중에도 같은 기준을 적용한다.
  * **측정안:** 기기·브라우저·해상도·DPR·시드를 고정하고 WebGPU와 WebGL2 각각에서 예열 후 퇴근길 도심→청크 경계→승하차를 3분씩 주행한다. 60Hz 화면 기준 프레임 간격 p95 ≤17ms, p99 ≤33.4ms를 제안한다. [HUD 평균](../src/renderer/perf-stats.ts#L35)은 500ms 초과 프레임을 제외하므로 원본 프레임 간격에서 최댓값과 끊김 위치도 기록한다. 콜드 로드 전송량과 [dist 전체 20MiB 검사](../scripts/check-boundaries.mjs)는 따로 보고한다.
  * **할당 점검** — v0.4.1에서 [매 틱 시간대 갱신](../src/core/city-simulation.ts#L275)에 [출력 버퍼](../src/shared/time-cycle.ts#L173)를 쓰고 [매 프레임 렌더 입력](https://github.com/SaehwanPark/drive-lets-drive/blob/652c882/src/main.ts#L662)을 재사용한다. 강체 물리와 교통 처리를 수정한 뒤 [동일 입력 36,000틱의 Node 측정](validation-0.4.1.md#물리와-교통의-할당-비용)에서 틱당 할당량 중앙값은 190,841바이트에서 16,144바이트로 줄었다. 차량 상태와 거리 계산을 추가로 정리한 [별도 비교](validation-0.4.1.md#차량-상태-재사용과-교통-거리-계산)에서 15,921바이트에서 13,905바이트로 줄었다. [브라우저 표본](validation-0.4.1.md#브라우저에서-발생한-할당)에서 렌더링·HUD·오디오를 포함한 할당이 여전히 관측된다.
  * **시각적 비교:** 네 장면의 가독성과 매력을 제안서 §8.1 제안 기준으로 각각 판정한다. 포르자에서 참고한 표현이 개선됐는지 전후 화면으로 확인한다. 사람의 선호도와 조건이 다른 비교는 미판정으로 두고 가독성 결함은 우선 수정한다. 개선 컷을 얻은 설정에서 프레임·드로우 콜 예산도 다시 확인한다.
  * **속도감 비교:** [제안서 §3.4](project-proposal.md#34-풍경과-시야로-전달하는-속도감)의 기준으로 같은 구간의 40·80·120km/h 영상을 같은 시점·배속으로 녹화한다. 선택 평가에서는 속도계를 가리고 무음으로 순서를 섞어 체감 속도 순위와 근거를 묻는다. 음향을 켠 10분 이상 직접 주행에서 가속·제동·코너 탈출·저속 정차를 반복한다. 변경 전보다 제동 지점을 더 자주 놓치거나 조향 보정·시야 가림·멀미가 늘면 해당 연출을 재조정한다.
  * **시청각 판정:** 자동 주행에서 같은 시점의 주간·노을·심야 화면을 남긴다. DRS 최저 배율에서도 HUD가 선명하고, 혼잡 시 공간 음원은 최대 16개 이내이며 타이어 한계·회전 안내가 각각 동작하고 엔진·교통음에 묻히지 않도록 믹스를 점검한다. [제안서 §9.1](project-proposal.md#91-사람-주행에서-확인할-품질-기준)의 체감 판정은 선택 사항이다.

---

### Phase 5: Chrome v1.0 패키징 및 GitHub Pages 공개

**v1.0.0 · Chrome 통과** — [출시 검증](validation-1.0.0.md) · [PR #19](https://github.com/SaehwanPark/drive-lets-drive/pull/19). 회귀 검사 113개, 기본·혼합 전체 경로 각각 1,892건, 장기 주행 24회와 MCP 9개 도구가 통과했다. 출시 ZIP 4,080,834바이트에서 WebGPU 34분 33.698초, WebGL2 34분 33.424초 동안 실제 시간으로 주행했다. 각각 6건의 정산·저장과 새로고침 후 상태가 일치했다. [측정 기기에서 43,204프레임](validation-1.0.0.md#퇴근길-실시간-성능)의 p99는 16.8ms였다. 힙 할당과 보급형 기기 성능은 별도로 추적한다.

> **목표:** 첫인상, 편의성, Chrome 호환성과 출처 표시를 마무리하고 재현 가능한 정적 패키지를 공개한다.

* **핵심 산출물:**
  * 브로드 스트리트를 실시간으로 비추는 라이브 타이틀 화면 + 설명창 없이 자연스럽게 조작을 익히는 첫 인트로 콜.
  * 그래픽 프리셋·조작 감도·오디오 믹서 설정 메뉴, 리스폰(끼임 탈출) 버튼, 세이브 백업, `assets-manifest.json` 연동 자동 크레딧/라이선스 모달.
  * **릴리즈 전 AI 회귀 스위트 및 프로덕션 격리 확인:** 헤드리스/MCP 시나리오 회귀 테스트와 실브라우저 스모크(인트로 콜, 리스폰, 세이브 내보내기/불러오기, 크레딧 모달)를 실행하고, 최종 빌드/ZIP에 MCP·테스트 브리지 코드가 포함되지 않았음을 확인.
  * Chrome 두 렌더링 경로에서 타이틀·주행·복구를 검사하고, 공개 주소 및 압축 해제본으로 배포 누락을 확인한다. 조작 가이드와 검증 기록을 저장소에 남긴다.
* **Pass Gate (통과 기준):** AI 회귀 스위트 통과, 최종 ZIP 50MB 이하, 라이선스 대조와 프로덕션 격리 확인. 배포용 빌드를 데스크톱 Chrome에서 실제 시간으로 30분 이상 연속 재생해 치명적 오류 없이 정산·저장·재접속을 확인한다. 가속 재생은 이 시간을 대체하지 않는다.
  * v0.4.1에서 [디버그 튜닝 패널](https://github.com/SaehwanPark/drive-lets-drive/blob/652c882/src/main.ts#L437)과 단축키를 개발 환경으로 한정했다. [브라우저 검사](../dev/browser/smoke.ts)에서 프로덕션의 패널 부재와 정상적인 차고 구매·튜닝 경로를 계속 확인한다.
  * Chrome에서 잠금 해제 즉시 일시정지, 클릭 복귀 후 입력·음향 재개, 리스폰과 저장 복구를 확인한다. 손상된 백업을 불러와도 기존 진행 상태가 유지되어야 한다.

---

## 2. 프론티어 AI 보조 개발 최적화 전략

AI의 빠른 코드 생성 속도가 오히려 아키텍처 오염이나 스코프 폭발로 이어지지 않도록 다음 5가지 규칙을 적용한다.

1. **문서 기반 컨텍스트 고정(Docs-as-Context):** 본 `docs/` 폴더의 3개 문서를 단일 진실 공급원(SSOT)으로 유지하고, AI에게 구현을 요청할 때 항상 관련 문서 섹션과 TypeScript 인터페이스 계약을 먼저 제시한다.
2. **물리 튜닝은 인터랙티브 디버그 UI로:** AI가 코드로 작성한 물리 수식(그립 곡선, 서스펜션 댐핑, 어시스트 곡선)은 숫자만 봐서는 손맛을 알 수 없다. Phase 1 시작과 동시에 **Tweakpane / lil-gui 디버그 패널**을 붙이고 JSON 프리셋 내보내기 기능을 만들어, AI 헤드리스 스위프와 별도로 원하는 시점에 운전자가 손맛을 기록할 수 있다.
3. **자동화 스크립트 적극 위임:** OSM GeoJSON → 도로 그래프 변환기, `gltfpack`/KTX2 일괄 압축 스크립트, `assets-manifest.json` → `ASSETS_LICENSE.md` 생성기 같은 파이프라인 도구는 AI에게 위임해 제작 시간을 극단적으로 단축한다.
4. **엄격한 모듈 경계 유지:** `Physics`, `Traffic`, `Navigation`, `Audio`, `Renderer`, `HUD` 모듈 간 직접 참조를 금지하고 경량 이벤트 버스 또는 읽기 전용 상태 스냅샷으로 통신하게 강제하여 AI가 수정할 때 사이드 이펙트를 최소화한다.
5. **헤드리스/MCP 기반 AI 테스트 플레이 적극 도입:** Phase 1부터 개발 전용 헤드리스 시뮬레이션·MCP 인터페이스([`docs/technological-considerations.md`](technological-considerations.md) §1.2)와 [`.agents/skills/ai-playtest/SKILL.md`](../.agents/skills/ai-playtest/SKILL.md) 스킬을 사용해 **물리 이상치·교착·이탈 재탐색·자동 정차·맵 도달성·밸런스**를 결정론적 시드·리플레이로 반복 검증한다. 실브라우저 QA는 자동 회귀를 보완한다. 손맛과 재미는 선택적 사람 평가에서만 기록한다.

---

## 3. 핵심 리스크 및 대응 매트릭스

**Minor · 유지보수:** [차량 물리 단계](../src/physics/vehicle-rig.ts#L595)가 약 450줄에 걸쳐 여러 계산을 수행한다. 해당 구간을 수정할 때만 계산 단위로 분리하고, 동일 입력 리플레이로 결과와 연산 순서를 대조한다. 이 과정에서 틱마다 임시 객체가 생기지 않도록 한다.

| 리스크 항목 | 발생 가능성 | 영향도 | 사전 대응 전략 |
|---|---|---|---|
| **스코프 크립 (기능 무한 확장)** | 높음 | 치명적 | Phase 3 종료 시점 **Feature Freeze** 강제. 타 도시 추가나 멀티플레이는 v1.0 이후로 완전 격리. |
| **심케이드 물리 튜닝 지옥** | 높음 | 높음 | Phase 1 Pass Gate에서 타 시스템과 분리해 단독 검증. *DrivePhysicsLab* 구조 참고, AI 이상치 스위프 + 실시간 튜닝 UI 활용. |
| **에셋 플립(이질감) 발생** | 중간 | 높음 | 모든 외부 에셋에 Blender 10분 정규화 규칙 적용 + 통일된 시간대별 HDRI·포스트프로세싱·안개로 색감 통합. |
| **교통 AI 교착 및 억울한 사고** | 중간 | 높음 | 모든 NPC 행동에 1.5~2초 사전 예고 의무화 + 8~10초 교착 해제 타이머 + 정차 중 추돌 페널티 면제 + 헤드리스 소크 스위프로 조기 검출. |
| **AI 테스트 플레이 맹신 / 헤드리스–브라우저 괴리** | 중간 | 높음 | 수치 통과와 선택적 사람 평가를 따로 기록. 렌더링·오디오·iframe 동작은 실브라우저 점검으로 보완하고 MCP 코드는 개발 전용으로 격리. |
| **브라우저 입력·저장 제한** | 중간 | 중간 | 싱글스레드 Rapier WASM 고정, Pointer Lock 해제 시 자동 일시정지, Chrome에서 잠금 거부·저장 실패와 복귀 확인. |
