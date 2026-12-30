# 79E · 여덟 대의 기구와 격리 재시작 인수 결과

[#464](https://github.com/SaehwanPark/drive-lets-drive/issues/464)는 1.182.0에서 여덟 대의 기구별 판단과 [#485](https://github.com/SaehwanPark/drive-lets-drive/pull/485)의 기록 모듈 인수로 종결했다. 비교 기준은 1.180.0 · 9f34d6de다.

[격리 Chrome 재시작](data/drive/79e-restart/README.md)에서 GP와 하루나의 일반·스포츠·Legends 각 한 사례를 확인했다. 61A 네 건과 합성 두 건을 조회하고 새 합성 기록을 썼다. 기존 17개 항목은 유지됐고 개인 기록과 고스트 각 6개, 대전과 트로피 각 1개를 더한 31개가 재시작 후 일치했다. 실제 사용자 저장은 열지 않았다.

세단·해치 메뉴 주행, 실제 대회 재개와 순위·델타·메달 화면, 호환 AI 재생, 운전자 체감은 미확인이다. 옛 안내는 원자료만 읽었다. GT3 후진비는 게임 3.30과 기본차 3.42의 차이를 남겼다. 919·ONE의 한계는 아래에 기록했다. [Phase 80](keyboard-drift.md)은 80A 입력과 하루나 구간 연습용 80B 조향 기반까지 인수했다. 진입 보조는 실험 중이다.

[1.181.0 후보의 세단·타르가 관측](data/drive/79e-coast/README.md)에서 아래 1·2번의 감속 축과 조향 복귀를 비교했다. 표의 현행 값은 1.180.0 기준이다. [#481](https://github.com/SaehwanPark/drive-lets-drive/issues/464#issuecomment-8224644291)에서 두 차의 P17/V2 감속 기구만 인수했다. 세단 구판 연장 입력 충돌과 두 차의 작은 변화량을 고려해 산길 탈출과 체감은 보류한다. [3번 FR 두 차 비교](data/drive/79e-fr/README.md)는 [기존 P3/V1 유지](https://github.com/SaehwanPark/drive-lets-drive/issues/464#issuecomment-8224753584)로 인수했다. [4번 일반 AWD 두 차의 P18/V2 감속](data/drive/79e-awd/README.md)은 [고정 비율의 감속 배분만 인수](https://github.com/SaehwanPark/drive-lets-drive/issues/464#issuecomment-8224977769)했다. [5번 GT2·GT3](data/drive/79e-gt/README.md)는 [전진 직선에 한해 P4/V1 유지](https://github.com/SaehwanPark/drive-lets-drive/issues/464#issuecomment-8225140967)로 인수했다.

## 확정한 범위와 보류한 판단

[#476 결론](https://github.com/SaehwanPark/drive-lets-drive/issues/476#issuecomment-8224129294) · [#477의 원자료와 판단](phase79d-impulse.md). 919 P16/V5와 ONE P16/V4에서 평지 첫 90틱의 연속 교대가 사라진 범위만 인수했다. 기존 구간의 요율/뒤 횡력 반전은 각각 54/54→2/4, 28/28→1/2다. 중고속 비활성 6쌍은 같았다. 다른 차에는 아직 일반화하지 않는다.

919는 40틱 왼쪽 뒤 종력 여유가 523→6,514 N으로 회복되며 0→100 km/h가 1.950→1.585초가 됐다. [당일 제작사 자료](https://newsroom.porsche.com/dam/jcr%3A4fcb3263-b9ae-45fb-a6d1-1cd8997646cc/M18_2693_en.pdf)와 [사양 대조](phase79a-specs.md)로 같은 하중·노면의 발진 제어와 목표 시간을 확정할 수 없다. 구판 시간에 맞추지 않는다. 기존 기록에서 무하중 구동, 접지 한도나 축 동력·팩 예산 위반을 특정하거나 같은 사양의 제어 근거를 얻으면 해당 경로만 다시 연다. 큰 재접지 종력 변화, ONE 기존 가속 차이와 평면 감쇠 중 두 틱의 3차원 운동에너지 증가(최대 .092 J), 사람 체감은 잔여다.

## 순서와 판정

[일반차 P3/V1](../src/shared/presets.ts) 여섯 대는 게임 순정이다. [외형 참조](av-production.md)와 [음향 배치](../src/shared/street-engines.ts)는 물리 트림을 확정하지 않는다. 특히 4S 외형의 rr_targa는 후륜구동이다. 표의 kg·Nm·앞 구동 비율은 게임 값이다. [구동 계산](../src/physics/drivetrain.ts)의 기존 감속 요구는 이 여섯 대에서 뒤축에만 간다. 먼저 감속 총량을 고정하고 배분 효과를 분리한다.

| 순서 · ID | 현행과 위험 | 적용 후보와 최소 반례 |
| --- | --- | --- |
| 1 · ff_exec | FF 1480 · 325 · 앞 100%. 뒷바퀴로 엔진 제동 | 순정 완만한 선회에서 페달을 놓는다. 구동계 감속 요구는 앞에만 남고 앞 타이어 종횡 여유가 함께 줄어야 한다. 서비스 제동 배분과 분리한다. |
| 2 · rr_targa | RR 1300 · 380 · 앞 0%. [조향 부호로 요 충격 추가](../src/physics/vehicle-rig.ts#L1628) | 뒤 감속은 유지하고 직접 요 충격을 분리한다. 같은 리프트에서 뒤 하중·슬립과 접점 모멘트로 회전과 핸들 복귀 뒤 감쇠를 설명한다. 964의 축중을 복제하지 않는다. |
| 3 · fr_coupe | FR 1360 · 365 · 축거 2.70 m | 뒤 감속과 복합 슬립을 연결한다. 출구에서 안쪽 뒤 하중 감소 시 바퀴별 남은 구동 여유와 요 응답을 확인한다. |
| 3 · fr_grand | FR 1490 · 445 · 축거 2.80 m | 같은 진입 속력·기어에서 감속 뒤 재가속한다. 기어비를 거친 뒤축 요구와 실제 종력, 질량 대비 가속을 나눠 비교한다. 토크만으로 슬립 순서를 강제하지 않는다. |
| 4 · awd_hatch | AWD 1410 · 390 · 앞 42% 고정 | 고정 분배를 기준으로 앞뒤 감속을 나눈다. 한 축의 여유가 작을 때 미전달 요구가 다른 축에 저절로 더해지지 않아야 한다. |
| 4 · awd_rally | AWD 1380 · 470 · 앞 38% 고정 | 같은 저하중 출구에서 뒤축 요구 증가와 포화 전후 실제 배분을 비교한다. 센터 잠금·좌우 제어는 근거 없이 추가하지 않는다. |
| 5 · gt2 | 991.2 GT2 RS Manthey · 1550 · 750 · 515 kW | 과급차 저속 출구에서 뒤 접지 한도와 변속 전후 동력 한도를 분리한다. 200 km/h 공력 계산은 앞/뒤 70/200 kgf를 보존한다. |
| 5 · gt3 | 992.1 GT3 RS Manthey · 1530 · 465 · 386 kW | 고회전 후 감속 시 속력에 따른 축별 공력 감소와 제동 여유를 확인한다. 285 km/h 합계와 앞뒤 배분의 근거를 분리한다. |

[Legends P4/V1](../src/shared/circuit/legends.ts)의 두 차는 [기록차 식별](legends-reference.md)이 가능하다. [GT2 제작사](https://newsroom.porsche.com/en_US/2021/products/porsche-911-gt2-rs-manthey-performance-kit-lap-record-nuerburgring-nordschleife-24889.html)는 두 축 값을 공개했다. [GT3 키트 제작사](https://newsroom.porsche.com/en/2024/products/porsche-911-gt3-rs-with-manthey-kit-37927.html)는 285 km/h에서 1톤 초과를 제시한다. 게임의 390/640 kgf, 일정 공력계수와 두 차 공통 항력면적 0.92 m²는 근사다. 실차 작동 지도·댐퍼·차동 잠금률·과급 지연을 추정으로 추가하지 않는다.

## 공통 선행 조건과 종료 조건

1. 변경 전 [판본 계약](phase79a-records.md)과 [이전 기록 조회](phase79b-history.md)의 사본을 고정한다. [공여 프리셋](../src/shared/presets.ts#L912)은 일부 필드만 지운다. [산길](../src/shared/mountain-cars.ts)의 fr_coupe→r32/nsx, fr_grand→ae86, awd_rally→gc8/evo6 및 Legends의 awd_hatch→idr, awd_rally→one/evo에서 최종 사양 해시와 판본 불변을 확인한다. 누출 시 먼저 분리한다. [일반차 가져오기](../src/shared/presets.ts#L1052)는 coastBraking 하나만 있어도 질량 배분·복합 요구·토크 곡선 등 전체 묶음을 검사한다. 단독 변경 시 구형과 새 JSON의 내보내기·재독출을 먼저 보장하고 빈 제원은 임의로 채우지 않는다.
2. 각 묶음에서 기존 자료로 반례를 찾고 부족한 원인만 짧은 동일 입력으로 분리한다. 신설 계수는 가정·범위·민감도를 명시한다. 무하중 전달·마찰원 초과·지속 교대·조작 복귀 실패가 있으면 해당 경로를 보류한다. 기존 동작이 타당하면 유지 이유를 남긴다. 필요할 때만 바뀐 기구별 대표 한 대로 정상 메뉴→제동→재가속→복구를 한 번 확인한다. Chrome WebGPU quality 1440×900 DPR1 무음. 랩 맞춤과 통과 차량 재주행은 생략한다.
3. 거동 변경분만 P/V와 해당 모드의 키를 분리하고 안내표의 사양·입력·판본 일치를 확인한다. 호환 AI 부재는 따로 표시한다. 차별 최대 잔여 차이와 사람 평가 여부를 기록한다.
4. 마지막에 격리된 61A·합성 사본으로 [기존 검사](../tests/record-revisions.test.ts)를 보완한다. 산길과 서킷 각각 일반·스포츠·Legends 한 사례씩 묶어 구 기록 읽기 전용 조회→새 주소에 개인 기록과 고스트 쓰기→브라우저 종료·같은 사본 재시작→양쪽 재조회까지 확인한다. 구 기록은 새 순위·델타·메달에 들어가지 않고 타 판본 개인·AI 고스트는 차단하며 호환 표본만 재생한다. 산길 대전 재개와 트로피도 구분한다.
5. 전후 저장 키와 본문을 대조한다. 의도한 새 쓰기 외 구 기록·고스트·차량 ID·구매·튜닝·면허·진행·입력·무관 키는 그대로여야 한다. 실제 사용자 저장은 열거나 초기화하지 않는다. 불일치·미확인은 #464에 남긴다.

## 당시 1.180.1 후보 · 6단 가져오기 선행 조건

[#479](https://github.com/SaehwanPark/drive-lets-drive/pull/479) · 기준 467ab197. [디버그 패널](../src/debug/tuning-panel.ts)과 [개발 도구](../dev/mcp/tools.ts)가 공유하는 [JSON 판독기](../src/shared/presets.ts#L1052)를 분리했다. 기존에는 구동축 감속만 선택해도 5단 기어와 엔진 제동량·토크 곡선·질량 배분을 모두 요구했다. [구동 계산](../src/physics/drivetrain.ts#L244)은 배기량이 없어도 기존 속력 기반 감속량을 앞뒤로 나눌 수 있다. [차체](../src/physics/vehicle-rig.ts#L1628)는 같은 옵션으로 직접 리프트 요 충격을 끈다.

| [재현 입력](../tests/presets.test.ts) | 467ab197 | 후보 |
| --- | --- | --- |
| ff_exec와 rr_targa의 기존 6단 JSON | 둘 다 허용 | 둘 다 원래 의미 유지 |
| 같은 파일에 drivetrain.coastBraking = 'driven'만 추가 | 둘 다 null | 둘 다 재독출 일치. 순정 P3/V1 안내 재사용 차단 |

당시 단독 옵션은 두 ID의 순정 구동 형식과 앞 분배에서만 허용했다. 이후 [#483](https://github.com/SaehwanPark/drive-lets-drive/pull/483)에서 6단 순정 구동 형식과 분배 검사로 일반화했다. 5단의 일부 필드를 섞으면 여전히 전체 검사를 요구한다. 구판에서 새 옵션 파일을 열 수는 없다. 후보에서 순정값은 바꾸지 않았다. [공용 목록](../src/shared/fleet.ts) 순서로 각 [ID, recordRevision(ID), 순정 프리셋]을 배열에 모아 JSON.stringify한 UTF-8의 SHA-256은 전후 모두 `a5548d32e3a09653cfca90073b23176215ad50d81246b92e7cb153ef4074c83d`다. 일반은 VEHICLE_PRESETS, 스포츠는 mountainPreset, Legends는 legendPreset을 사용했다.

당시 실험용 가져오기와 이후 순정 전환의 인수 범위를 구분한다. [안내 판독기](../src/data/guide-profile.ts)는 새 측정 없이 바뀐 요구를 거절한다. 이 선행 작업에서는 실제 저장을 열거나 주행하지 않았다. 이후 감속과 재시작 결과는 위 인수 범위를 따른다.
