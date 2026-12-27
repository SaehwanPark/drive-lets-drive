# 일반차의 외형과 동력원 · Phase 71

> **역사 기록 전용:** 당시의 참조·판정·재현 절차이며 [현행 드라이빙 참조 범위](av-direction.md#visual)의 입력·기준이 아니다. 우마무스메와 비운전 게임 인용 및 옛 `dev/av/references.json`은 현행의 필수·선택·간접 참조에서 전면 배제한다.

[참조와 제작 원칙](av-production.md) · [63B의 고정 정답](../dev/av/blind/key.json) · [게임 사양](../src/shared/presets.ts) · [검증](av-direction.md#identity)

## 기준 차와 게임의 차이

[1.101.0](av-919.md) `3fdb2906`에서 시작한다. 참조차의 세대·트림은 디자인과 소리를 결정한다. 게임은 기존 이름과 저장 ID, 차대·질량·휠·구동 배분·엔진 곡선과 전진 6단을 유지한다. 참조차의 사진·영상·로고·음원은 열람에만 쓴다. 도심 일반차의 운전석은 모두 왼쪽이다.

| ID와 기준차 | 실차 축거 mm · 최고 출력 · 전진 | 게임 축거 mm · Nm · 레드라인 kW @ rpm | 형상과 동력원 |
| --- | --- | --- | --- |
| ff_compact · [1991 Civic SiR EG6](https://www.tc-v.com/specifications/honda/civic/sir_mt_1.6/15944/) | 2570 · 170PS · 5MT | 2560 · 260 · 167.8 @ 6600 | 3도어의 짧은 해치, 앞쪽 직렬 4기통 고회전 흡기 |
| ff_exec · [2002 Accord 24S CL9](https://gazoo.com/catalog/maker/HONDA/ACCORD/200210/2003731/) | 2670 · 200PS · 5AT | 2820 · 325 · 199.1 @ 6300 | 긴 뒷문과 별도 데크, 앞 2.4L 직렬 4기통의 중역과 실내 차음 |
| fr_coupe · [1999 Silvia Spec-R b S15](https://gazoo.com/catalog/maker/NISSAN/SILVIA/199901/1501995/) | 2525 · 250PS · 6MT | 2700 · 365 · 256.1 @ 7200 | 가는 전후 렌즈와 2도어, 앞 직렬 4기통 터빈 |
| fr_grand · [1993 Supra RZ JZA80](https://www.toyota-global.com/company/history_of_toyota/75years/vehicle_lineage/car/id60006850/index.html) | 2550 · 280PS · 6MT | 2800 · 445 · 305.7 @ 7100 | 긴 코와 뒤 어깨, 앞 직렬 6기통 순차 과급 |
| awd_hatch · [2014 Golf R Mk7 5도어](https://www.auto-data.net/en/volkswagen-golf-vii-5-door-r-2.0-tsi-300hp-4motion-dsg-52617) | 2630 · [300PS · 6DSG](https://www.volkswagen-newsroom.com/en/the-new-golf-r-2432) | 2620 · 390 · 262.7 @ 6900 | 굵은 C필러와 짧은 뒤, 앞 직렬 4기통 과급과 변속 |
| awd_rally · [2014 WRX STI VAB](https://toyota.jp/ucar/catalog/brand-SUBARU/car-WRX_STI/201408/10092472/) | 2650 · 308PS · 6MT | 2640 · 470 · 329.8 @ 7200 | 넓은 4도어와 스쿠프, 앞 수평대향 4기통 터보 |
| rr_targa · [2014 Targa 4S 991.1](https://newsroom.porsche.com/dam/jcr%3A77b0aa7b-528a-44a0-9ee9-ea21d8fdf206/2014_Tech_Specs_Porsche_911_Targa_Models.pdf#page=1) | 약 2450 · 400hp · 7MT | 2570 · 380 · 270.1 @ 7300 | 바·뒤 유리와 후방 수평대향 6기통의 개방감. 실차 AWD와 달리 게임은 RR |
| rr_classic · [1992 Carrera RS 3.6 964](https://www.elferspot.com/en/magazine/porsche-964-portrait-facts-specifications/) | 2272 · 260PS · [5MT](https://www.elferspot.com/en/car/porsche-964-carrera-rs-1992-3197042/) | 2540 · 405 · 295.5 @ 7500 | 원형등을 감싼 돌출 펜더와 낮아지는 지붕, 뒤 공랭 수평대향 6기통 |

게임 kW는 [토크 곡선](../src/physics/drivetrain.ts)의 순정 계수 × 최대 토크 × 레드라인 rpm × π / 30000으로 구했다. 변속·주행 손실 전 단일 회전수의 이론값이다. 실차 열은 제조사·카탈로그의 최고 출력 기준이다. Targa의 미국 제원표는 축거를 96.4인치로 표시한다. 번호와 차명은 게임에 추가하지 않는다.

## 71A · Civic Hatch와 911 Heritage

- [Honda의 출시 자료](https://global.honda/jp/news/1991/4910910.html)와 [B16A 동작](https://global.honda/en/tech/engine/car/B16A_integra_vtec/), [EG6 전후·측면·실내](https://jdm-expo.com/vehicle-inventory/779-honda-civic-sir-sale.html)와 [특별 사양의 후면 개구](https://jota-garage.com/normale/stock2/EG6SIRS.html)를 대조한다. 중고차의 차고·휠·부착물은 따라가지 않는다. 왜건처럼 뻗은 뒤 지붕과 직립 유리를 피한다.
- [964 RS의 전후·측면·실내와 엔진실](https://www.canepa.com/photo-gallery/1992-porsche-911-carrera-rs6256/)에서 앞 펜더보다 낮은 보닛, 뒤 유리와 그릴의 연결, 좁은 전폭 렌즈와 단일 배기구, 깊은 원형 계기를 구분한다. 앞등과 펜더가 나란히 낮은 기존 쿠페를 대조군으로 쓴다.
- 설계 A는 차축과 창 비율, B는 등화와 엔진 위치에서 시작한다. 구현과 수정도 두 안을 각각 익명·역순으로 비교한다. 순정·튜닝의 물리 입력과 상태를 고정하고 8대의 기통·배치·과급을 음향에서 명시한다. 미디어가 없으면 기존 주행이 계속되어야 한다.
- Chrome 기본 WebGPU 1440×900, DPR 1, quality, 48kHz 스테레오. 새 두 차의 V·S와 변경된 기능·복구만 확인한다.

### 71A · 1.102.0에서 채택한 차체

[제작표](av-production.md)와 [공식 화면 번호](../dev/av/references.json)를 사용했다. 표는 첫 배열의 순서다. 반대 순서에서도 선택은 같았다. 차축과 지붕을 먼저 볼 때는 길이 착시, 등화와 엔진 위치를 먼저 볼 때는 방향 전환 중 판독이 반례다. 눈금과 부품 가림은 운전자 시점으로 따로 봤다. 미공개 V·S는 마지막까지 분리했다.

| 단계 | Civic · [원본](../assets/source/cars/ff_compact) · [제작](../tools/av/ff_compact) | 911 · [원본](../assets/source/cars/rr_classic) · [제작](../tools/av/rr_classic) |
| --- | --- | --- |
| 설계 | YYXXX. quarter는 1.508m 지붕과 긴 뒤 창이 기존 왜건 인상과 가깝다. brow의 낮은 보닛과 좁아지는 뒤 창을 채택했다. | XXXXX. bow의 1.228m 지붕은 지나치게 납작하다. torches의 높은 앞등과 1.291m 천장이 둥근 측면을 살린다. |
| 구현 | XYXYYX. satin의 긴 투명 면보다 crystal의 분리 반사경과 주황 모서리, 해치 하단과 둥근 계기가 분명했다. 양쪽 모두 휠 안쪽이 비어 보이고 A필러가 꺾였다. | XXYYYX. tubes의 평평한 등보다 clasp의 기울인 반사경과 도장된 포드가 맞다. 연결된 뒤 렌즈와 중앙 회전계를 채택했다. 두 안 모두 보닛의 골이 너무 깊었다. |
| 전후면 수정 | YYYYXX. pearl의 얇은 한 줄보다 prism의 분할 렌즈가 입체적이다. 휠 안감·필러·소음기를 연결했다. 지붕 끝의 뒤틀린 기둥과 5.51mm 돌출부는 재작업했다. | XXYXXY. ramp의 어두운 테두리보다 saddle의 도장 링과 독립 흡입구가 읽힌다. 보닛 위 격벽, 스포크 모따기와 뒤 모서리의 줄무늬를 재작업했다. |
| 이음새 | XXXYXY. crease의 수직 살보다 lip의 가로 살과 유리 끝이 자연스럽다. 세 스포크를 내려 조향 중 중앙 표시를 확보했다. | YYXXXX. slope보다 peaks의 넓고 얕은 보닛, 세운 눈과 측면으로 감싼 렌즈가 이어진다. 스포크를 낮췄다. 조향·압축 때 앞 아치 아래 네 곳에 간섭이 남았다. |
| 모서리·아치 | YXXY. inlay의 붉은 단색보다 corner의 주황·적색 꺾임이 측면으로 이어진다. | XYY. short의 일정한 절개보다 bias의 아래로 넓어지는 절개가 펜더 상단의 두께를 보존한다. |
| 게임 전후 | XYYYXY. 기존 장방형 4도어에서 짧은 3도어와 두 단의 해치로 바뀐다. 길이 4.300m, 높이 1.423m, 눈 X −0.352m. | XXYYXX. 기존 완만한 쿠페와 달리 양쪽 펜더가 보닛 위로 솟고 뒤 유리 아래에 그릴이 보인다. 길이 4.320m, 높이 1.291m, 눈 X −0.338m. |

- [Civic 기록](data/av/71a/ff_compact) · [911 기록](data/av/71a/rr_classic). 각 경로의 `model.json`, `hashes.json`에 Blender 원본과 GLB, 선택 화면, 비교 자료 식별값을 보관했다. 원본을 바꿀 때만 [제작 도구](../tools/av)에서 다시 내보낸다. 선택 화면은 일반차도 플레이 모델을 읽고 특수차가 공여 차체를 잘못 불러오지 않게 했다.
- 네 휠의 중심과 조향·회전, 좌우 17.5°·35°와 40mm 압축을 포함한 여덟 자세에서 아치 간섭을 해소했다. 눈과 구조물의 가장 가까운 간격은 각각 149.5mm다. 경사 3075 지점의 접지 오차는 0.22mm 이내다. 376틱의 전후 궤적과 342틱의 속도 45.77·74.82km/h를 대조했다. 손상된 셸에서는 기존 차체로 주행했고 같은 운전석에서 정상 GLB로 돌아왔다. 완전 조향 중 바깥 아날로그 눈금 일부는 스포크 뒤에 있다.
- 같은 장면에서 U0·U1·U7의 주체 외곽과 정보 순서, F2·F3·F6의 심야 등화·숲길 차체 분리·후면 깊이를 단계마다 맞대어 봤다. 선택본은 외곽·시선·피드백·마감에서 U 대비 열세를 찾지 못했고, 차축 회전과 다층 렌즈의 시차가 더 뚜렷했다. FH6의 차체와 배경 분리, 등화로 방향을 읽는 수준을 해당 구도로 한정해 판단했다. 직선 시험장의 수목·도로 밀도나 전체 게임의 동급 여부는 이 판정에서 알 수 없다.

### 71A · 소리와 동작

[8대의 음향 사양](../src/shared/street-engines.ts)을 플레이어와 대회 상대가 같이 읽는다. 3600rpm에서 직렬·수평대향 4기통은 120Hz, 6기통은 180Hz다. 산길과 Legends 사양이 우선한다. 다른 여섯 일반차에는 해당 계열의 기본 합성을 붙이고 개별 조정은 71B~D에서 한다. 게임의 터보 부품은 토크와 변속점에 이미 반영된 효과를 보존한다. 자연흡기 참조에 임의의 블로오프 소리를 더하지 않는다.

- Honda의 [두 가지 리프트와 음색 전환](https://global.honda/en/tech/engine/car/B16A_integra_vtec/)에 맞춰 가속 시 흡기 통로와 밸브 타격을 열고 되돌림에 차이를 줬다. 5190·4890rpm은 게임용 전환 설정이다. [공랭식의 기계음](https://www.excellence-mag.com/issues/265/articles/porsche-engine-sounds)과 [964의 팬과 구동비 자료](https://www.scuderiablackhorse.ch/www/files/Porsche-911-History.pdf#page=43)에서 12개 날과 1.6배 구동을 참조했다. 회전수에 따른 날 통과음과 공기 소리는 페달을 놓아도 남는다. 두 차 모두 외부 녹음을 사용하지 않았다.
- [익명 비교](data/av/71a/audio)에서 `design`은 첫 변속, `build`와 `texture`는 638틱 타력과 738틱 재가속, `final`은 실제 게임 그래프의 전후다. 같은 3초의 X·Y를 Y·X로도 들었다. 각 `pair.json`에 원본 SHA-256, −23 LUFS 정규화와 50ms RMS·피크가 있다. 시드 71 직선 Sport, 음악·안내·타이어를 뺀 동력원 스테레오다.
- Civic은 설계 Y Runners의 흡기 압력파가 X Orders의 매끈한 음보다 변속 전후에 잘 들렸다. 구현 Y Crossflow는 X Reed보다 고회전 흡기와 짧은 금속음을 살렸다. 911은 설계 Y Orders가 X Runners보다 팬과 좌우 맥동을 살렸다. 구현 X Impeller의 분리 배기와 회전 팬이 Y Shroud의 가는 공명보다 타력 중에도 차체 뒤에 남았다.
- 타력에서 길게 남는 고정음은 두 차 모두 배기통을 따로 울리는 X Steel·Nickel로 다듬었다. Y Ram·Stack은 급히 닫힌 흡기에서 바람 소리가 앞섰다. 각각 [HatchFour와 AirSix](../src/audio/motor/tailpipe.ts)로 연결했다. 최종 비교는 두 차 모두 Y다. [Civic 전](data/av/71a/audio/ff_compact/stock-before.ogg) · [후](data/av/71a/audio/ff_compact/stock-after.ogg) · [911 전](data/av/71a/audio/rr_classic/stock-before.ogg) · [후](data/av/71a/audio/rr_classic/stock-after.ogg).
- 비교에 공통으로 쓴 [Civic](data/av/71a/audio/ff_compact/cue)과 [911](data/av/71a/audio/rr_classic/cue)의 1→2단 전후 화면은 각각 424→430·302→308틱이다. U1과 F3 옆에서 기어와 회전계 하강, U0과 F6 옆에서 738→770틱의 복귀와 차체 위치를 비교했다. 타력에서 바뀐 음색과 회전수 하강이 맞고 중앙 차체와 계기 정보가 겹치지 않았다.
- [순정·전 부품 2단계](../dev/av/street/take.ts) 각 960틱에서 이전 사양과 위치·속도·회전수·기어·제동·부하·접지·변속이 그대로였고 PCM은 모두 바뀌었다. Civic 순정 427·872틱, 튜닝 387·783틱, 911 순정 305·541틱, 튜닝 253·419·913틱에 변속했다. [404와 연산 오류](data/av/71a/audio/recovery.json) 때 두 채널의 대체음과 재시도, 종료 시 무음을 확인했다. [차고](data/av/71a/audio/garage.json)에서 로딩 중 교체한 차의 소리는 남지 않았고 부품 변경은 새 음원을 끊지 않았다.

### 71A · 익명 판정

| 차량 | V와 추적 | S와 동계열 | 같은 피치의 공통음 | 오답 |
| --- | --- | --- | --- | --- |
| Civic | [10/10 · 4/4](data/av/71a/ff_compact/blind/verdict.json) | [9/10 · 4/4](data/av/71a/audio/ff_compact/ear/results.json) | 0/10 · 0/4 | 저속 추적에서 Accord |
| 911 | [10/10 · 4/4](data/av/71a/rr_classic/blind/verdict.json) | [10/10 · 3/4](data/av/71a/audio/rr_classic/ear/results.json) | 0/10 · 0/4 | 동계열의 낮은 회전수에서 WRX |

- Civic 첫 V는 0/10이었다. [투영 비율과 지붕](data/av/71a/ff_compact/contrast)에서 밤의 번호판과 범퍼 반사를 분리했다. [측면](data/av/71a/ff_compact/pillars)에서 차체를 따라 차축까지 늘리면 Golf에 가깝다. 원래 축거를 유지한 `mounts`를 채택했다. 911 첫 V는 4/10이었다. [두 방법](data/av/71a/rr_classic/contrast) 모두 사선에서 Targa를 구분했지만 낮의 Silvia 혼동은 유리와 등화 사이의 그릴까지 본 `louver`가 해소했다. 두 방법 모두 별도 GT2 한 컷을 NSX로 읽었다. 실루엣과 부품 가림은 최종본 각 2/2다. Civic은 짧은 해치와 차축, 911은 양끝으로 내려가는 지붕과 차폭 대비 높이가 차이를 남겼다.
- Civic 첫 S는 3/10·2/4였다. 저속은 AE86, 가속은 Silvia와 혼동했다. [고역 에너지와 터빈선 비교](data/av/71a/audio/ff_compact/breath.json)에서 실패한 다섯 구간 중 흡기 에너지 방식이 다섯 개, 회전선 방식이 0개를 회복했다. 별도 AE86를 Silvia로 읽은 한계도 있다. 911은 점화 차수와 별개로 크랭크 19.2차에 좁게 남는 성분을 봤다. [검색기](../dev/av/timbre/road.py)는 섞은 18개 사양과 공통 회전 구간, 익명 PCM만 읽는다. 판정에 쓴 옵션은 Civic `--breath`, 911 `--velocity`다.
- 실패 표본은 개발용으로 전환해 새 표본에서 제외했다. 채널별 통과, 전동·연소 혼동 0건이다. 독립 자동 검색 결과로 자유 응답과 사람 체감은 미측정이다. [검증 도구](../dev/av/street)와 [저장한 자료](data/av/71a/audio/hashes.json)를 유지한다. 다음 71B에서는 Accord와 Golf의 고유 단서, 도심 도어·연석과 차량 교체를 확인한다.

## 71B · Center City Sedan과 Schuylkill AWD

1.102.0 `5fbabd94`의 도심 일반차가 기준이다. [도심 차량명](drive-fleet.md)과 저장 ID, 승객·배차 규칙, 주행 사양을 유지한다. 앞의 8대 표와 다음 자료를 참조한다.

- [Honda 2002년형 Accord 24S 자료](https://global.honda/jp/news/2002/4021010-accord/image_download.html)의 전후·도어·계기판과 [24S 카탈로그](https://toyota.jp/ucar/catalog/brand-HONDA/car-ACCORD/200210/2003731/)에서 세단을 분리한다. 긴 뒤 문, 뒷좌석 머리받침과 분리된 트렁크, 가로로 당긴 앞등과 바깥으로 올라가는 뒤 어깨가 단서다.
- [Golf R Mk7](https://www.volkswagen-newsroom.com/en/the-new-golf-r-2432)의 [실내](https://www.volkswagen-newsroom.com/en/the-new-golf-r-2432/interior-of-the-golf-r-2464)와 [TSI](https://www.volkswagen-newsroom.com/en/the-new-golf-r-2432/tsi-engine-of-the-golf-r-2447)를 참고한다. 두꺼운 뒤 기둥과 짧게 닫힌 해치, 네 개의 배기구와 어두운 센터 패널을 71A의 3도어와 구분한다.
- 설계 A는 도어 경계·루프와 유리 면적으로, B는 앞뒤 차축 밖 길이와 실내 공간으로 차종을 구분한다. 같은 시점에서 익명으로 순서를 바꿔 낮은 어깨와 눈높이, 앞뒤 표정, 승객·연석과의 여유를 본다. 소리는 긴 중역과 차음, 과급·변속 복귀의 차이를 순정·튜닝 전후로 대조한다. V·S의 미공개 장면과 음원은 제작에서 제외한다.
- Chrome 기본 WebGPU 1440×900 DPR 1, quality, 48kHz 스테레오에서 변경한 기능과 복구, 시각·음향만 확인한다. 기준선과 새 차 두 대의 증거를 재사용한다.

### 71B · 1.103.0의 차체와 승차

[Accord Euro CL9의 2003년형 사진](https://www.australiancar.reviews/images-honda-cl9-accord-euro-2003-08/)과 [당시 자료 3쪽](https://autocatalogarchive.com/wp-content/uploads/2023/07/Honda-Accord-Euro-2004-AU.pdf#page=3)에서 뒤 조명 안의 원형 반사경, 뒤 문 끝의 작은 유리, 중앙 콘솔을 봤다. 호주 사양의 방면과 내장은 일본 24S와 다를 수 있다. [Golf R 5도어의 측후면](https://www.australiancar.reviews/images-volkswagen-mk-7-golf-r-2014-17/)에서 짧은 지붕 끝과 양쪽 두 개씩의 배기구를 확인했다. 사진·로고를 모델에 쓰지 않았다.

아래 순서는 각 행의 첫 후보가 처음 보인 위치다. 같은 장면을 좌우로 바꿔도 선택이 같았다.

| 단계 | [Accord 원본](../assets/source/cars/ff_exec) · [장면](data/av/71b/ff_exec) | [Golf 원본](../assets/source/cars/awd_hatch) · [장면](data/av/71b/awd_hatch) |
| --- | --- | --- |
| 설계 | XYYXX. salon의 뒤 문과 세 번째 유리, 머리받침 뒤의 트렁크가 남는다. wedge의 1.479m 지붕은 뒤 창 끝이 바로 데크로 꺾였다. | XXYXX. vault의 1.537m 지붕에서 뒤 창이 너무 길어졌다. stump의 굵은 뒤 기둥과 넓은 아치에 짧은 해치가 맞았다. |
| 구현 | XYYYXY. insignia의 원형 반사경·독립 안개등과 밝은 V자 콘솔을 채택했다. facet의 네 스포크와 연속 가로등은 일반차와 비슷했다. 두 안 모두 전타에서 회전계 첫 자리를 가렸다. | YYYYYX. prongs의 이중 U자 주간등과 푸른 선, 검은 중앙 패널이 rail의 직선등보다 뚜렷하다. 뒤 번호판과 왼쪽 등화의 법선, 앞 흡입구 돌출을 수정 대상으로 남겼다. |
| 수정 | XXXXX. sweep의 모서리 램프는 뒤에서 옆으로 이어지고 cells의 세 줄은 끊어져 보였다. 스포크를 낮췄다. 두 안에서 동일한 정면 운전석 사진은 한 장만 보고 조향 중인 장면으로 비교했다. | YXXX. 번호판 홈과 안쪽으로 옮긴 흡입구는 맞았다. braid는 등화가 돌아 나오는 곳에서 법선이 뒤집혔다. rays도 번호판 때문에 전체 길이가 2.2mm 짧았다. YXYY에서 범퍼 가운데를 펴고 끝에서 되돌아오지 않는 curve를 채택했다. prism의 낱개 빛은 바깥쪽이 계단처럼 갈렸다. |
| 주행 전후 | 기존 YXYYXY. 긴 뒤 문·올라오는 어깨와 두 쌍의 원형등이 1.102.0의 가로 띠를 대체한다. 길이 4.760m, 높이 1.507m, 눈 X −0.374m. | 기존 YYYYYX. 높은 왜건형 지붕과 뒷문 없는 측면에서 짧은 5도어와 휠 아치로 바뀐다. 길이 4.360m, 높이 1.487m, 눈 X −0.370m. |

- U0·U1·U7과 F2·F3·F6의 [공식 장면](../dev/av/references.json)을 각 단계에 붙여 외곽, 창 안팎의 깊이, 등화와 계기를 읽는 순서, 움직일 때의 이음새를 대조했다. 채택본에서 U 대비 열세를 발견하지 못했다. 휠·아치 안쪽과 램프 면 사이의 시차는 더 분명했다. FH6에 견준 판단은 해당 구도에서 차종·진행 방향이 읽히는 정도에 한정한다. 배경의 밀도와 전체 작품에 대한 평가는 남아 있다.
- [세단](data/av/71b/ff_exec/fascia/sweep/fit.json)과 [해치](data/av/71b/awd_hatch/sill/curve/fit.json) 각 8개 조향·압축 자세의 간섭은 0건, 눈과 내장재의 최소 거리는 149.5mm다. 전후 각 376틱에서 네 바퀴 접지, 모델 로드 실패와 재시도 후 복구를 확인했다. [일반차 선택 화면](../public/circuits/cars.webp)에도 같은 모델을 사용했다.
- [시청 남쪽 승차](data/av/71b/curb/results.json)에서 Civic → 세단 → 세단 전 부품 2단계 → 해치 → 해치 전 부품 2단계로 바꿨다. [검사](../dev/av/street/pickup.ts)는 주행 모델 ID와 장착 차체 한 개, 손잡이 네 개, 실제 스킨과 보도 위 동작 반경 0.792m를 확인한다. 도로 경계까지 차체 여유 0.748m 이상, 고정된 문과 승객 동작 범위의 횡간격 1.933m 이상, 충돌 0건이다. [정차 장면](data/av/71b/curb/comparison.json) XY에서 머리 위 표식의 일부 가림이 있지만 보도 경계와 손이 분리된다. 게임은 문을 열지 않고 인물이 사라지는 방식이다. 마지막 해치로 417틱에 목적지 단계로 넘어갔다.


### 71B · 흡배기와 변속

[보관 음원](data/av/71b/audio)과 [제작 도구](../dev/av/street)를 함께 본다. 출력마다 48kHz 두 채널을 보관했다. 비교 파일은 −23 LUFS, X→Y와 Y→X다. 구간별 50ms RMS·피크와 원래 음량은 각 `pair.json`에 있다. PCM은 새로 합성했다.

- 설계는 첫 변속 전후다. 세단은 [Y의 반사 경로](data/av/71b/audio/ff_exec/design/Y.wav)가 중역을 유지했다. X의 배음은 가속이 한 음색으로 길게 이어졌다. 해치는 [X의 독립된 터빈](data/av/71b/audio/awd_hatch/design/X.wav)이 Y보다 과급이 붙고 빠지는 구간을 명확히 나눴다.
- 구현은 638틱 페달 해제와 738틱 복귀다. 세단은 [X](data/av/71b/audio/ff_exec/build/X.wav)의 두 쌍 러너와 공통 배기통을 골랐다. Y의 급한 압력 변화가 약한 부하에서도 튀었다. [합류부](../src/audio/motor/collector.ts)의 잔압과 차실 안 격벽을 함께 썼다. 해치는 [X](data/av/71b/audio/awd_hatch/build/X.wav)의 짧은 변속음과 압력 해제가 분명했다. Y에서는 흡·배기 맥동이 서로 묻혔다.
- 해치의 첫 구현은 직렬 4기통의 번갈아 나는 소리가 너무 강해서 Evo VI와 혼동했다. [수정 X](data/av/71b/audio/awd_hatch/correction/X.wav)는 뒤 소음기 양쪽을 다른 배음으로 보강한다. 공통 감쇠만 바꾼 Y보다 재가속 때 고역과 짧은 배기음이 분리됐다. [최종본](../src/audio/motor/spool.ts)은 가상 동력 곡선에 손대지 않는다. [버린 맥동](../dev/av/street/pulse.ts)은 개발 경로에 둔다.
- 마지막 비교에서 [세단 X](data/av/71b/audio/ff_exec/final/X.wav)는 이전 Y의 높은 흡기음보다 낮은 중역, [해치 X](data/av/71b/audio/awd_hatch/final/X.wav)는 이전 Y보다 짧은 압력 복귀가 선명하다. [세단 YY](data/av/71b/audio/ff_exec/cue)와 [해치 YX](data/av/71b/audio/awd_hatch/cue)의 변속·복귀 화면을 설계부터 수정까지 공통 사용했다. U1·F3 옆에서 기어와 회전 하강, U0·F6 옆에서 가속 재개와 바퀴 위치가 맞았다.
- 각각 960틱에서 이전과 위치·입력에 따른 부하·속도·회전수·변속·제동·접지 기록이 같았다. 세단은 순정 466틱, 튜닝 423·848틱, 해치는 순정 242·477틱, 튜닝 195·362·894틱에 변속했다. [모듈 실패, 재시도와 연산 오류 대체음](data/av/71b/audio/recovery.json)을 확인했다. 해치의 배음만 다시 바꾼 뒤에는 같은 복구 증거를 사용했다.

### 71B · 익명 판정

| 대상 | V · 추적 | S · 동계열 | 높낮이 기준 | 남은 오답 |
| --- | --- | --- | --- | --- |
| Accord | [10/10 · 4/4](data/av/71b/ff_exec/blind/verdict.json) | [10/10 · 3/4](data/av/71b/audio/ff_exec/ear/results.json) | 2/10 · 2/4 | 동계열 변속 모름 |
| Golf | [10/10 · 4/4](data/av/71b/awd_hatch/blind/verdict.json) | [8/10 · 3/4](data/av/71b/audio/awd_hatch/ear/results.json) | 0/10 · 0/4 | 저속 Accord, 부분 부하 Silvia, 동계열 변속 모름 |

- 첫 V는 세단 0/10, 해치 6/10이었다. [축거와 길이](data/av/71b/ff_exec/contrast)만으로는 세단의 차축 연장을 잘못 읽었다. [램프 외곽과 중앙등](data/av/71b/ff_exec/pillars)은 해치를 찾았지만 Civic도 Golf로 분류했다. [실차 WRX STI의 높은 날개와 꺾인 렌즈](https://www.carsguide.com.au/car-reviews/2014-subaru-wrx-sti-review-28605), Accord의 원형 반사경, 두 해치의 바깥 등 위치를 구분했다. [날개 틈과 발광부 비교](data/av/71b/awd_hatch/contrast)는 두 안 모두 일곱 오류와 Civic을 구분하고 GC8 측면을 모름으로 남겼다. 트림별 날개 유무에 덜 민감한 `--bulbs`로 고정했다. 추가 [참조](../dev/av/identity/details.json)는 사진 속 돌출 날개와 원형 등화 가설이며 불확실한 항목은 비웠다. 양쪽 실루엣·부품 가림 각 2/2다.
- 첫 S는 세단 4/10·2/4, 해치 0/10·0/4였다. [흡기](data/av/71b/audio/ff_exec/intake.json)에서 터빈선과 상단 배음만으로는 부족했다. [실린더 부피와 차수 균형](data/av/71b/audio/ff_exec/pressure.json)은 틀린 세단 여덟 구간과 Civic 두 구간을 구분했다. 에너지 방식과 달리 기존 해치 저속을 세단으로 혼동하지 않은 `--valves`를 택했다. 수정한 해치를 같은 방법으로 읽으면 1/10·0/4로 Silvia와 섞였다. [과급 시작과 배기 맥동](data/av/71b/audio/awd_hatch/manifold.json)에서 실패 열세 구간 중 여덟 개와 열한 개를 각각 구분했다. 저속과 같은 회전수의 차이를 추가로 잡은 `--ports`를 해치에 썼다. 별도 Civic 가속 한 구간을 Silvia로 판단한 한계가 있다.
- 두 채널 모두 실패한 자료를 개발용으로 전환하고 다음 판정에서 제외했다. 새 표본에 전동·연소 혼동은 없다. 사진과 차량 제원에 기반한 자동 검색은 모델별로 고정한 판독법의 결과다. 일반 인식률과 자유 응답, 실제 구매층 선호는 미측정이다. 다음 71C는 Silvia와 Supra의 측면·후면·배기, R32와의 식별을 다룬다.

## 71C · Broad St Coupe와 Parkway GT

1.103.0 `35700468`의 일반차 두 대가 출발점이다. 쿠페의 이전 시범 차체와 흡기 응답, GT의 이전 절차형 차체를 구분한다. R32와 NSX가 쓰는 같은 차대는 공여 관계다. 71B와 동일한 하나의 표준 환경에서 변경한 부분만 확인한다.

- [1999년 Nissan 발표](https://global.nissannews.com/ja-JP/releases/release-9cd833c24c8642e8989dd682777da687-19990119-e_presskit?lang=en)와 [S15 Spec-R 사진](https://bringatrailer.com/listing/1999-nissan-silvia-spec-r-15/)에서 낮은 앞끝과 옆 유리, 안쪽으로 내려가는 뒤 조명, 둥근 송풍구와 작은 필러 계기를 대조한다. [b 패키지](https://gazoo.com/catalog/maker/NISSAN/SILVIA/199901/1501995/)의 뒤 스포일러는 선택품이다. 고정된 뒤 유리 와이퍼와 안개등을 살린다.
- [Toyota의 1993년형 Supra RZ](https://global.toyota/en/download/41120952)와 [일본 출고 RZ 사진](https://toprankglobal.jp/stockdetail/117049/1993%20Toyota%20SUPRA)에서 옆 공기 통로와 도어, 감싸는 계기, 둥근 지붕에서 내려오는 뒤 유리, 아치형 윙과 좌우 네 등씩의 배열을 본다. 사진 속 교체된 소음기를 순정 음향 자료로 쓰지 않는다.
- A는 렌즈 끝과 데크 높이에서, B는 캐빈 위치와 측면 굴곡에서 시작한다. 순서를 뒤집어 좁은 창의 판독, R32 원형 두 등·NSX 가로 띠와의 혼동, 운전자 시야를 본다. 소리는 같은 입력으로 앞쪽 단일 터보 직렬 4기통과 순차 과급 직렬 6기통의 응답·배기 공명을 비교한다. 차고·도심에서 모델과 음향의 소유권을 확인한다.

### 71C · 1.104.0의 유리와 뒤 조명

첫 표는 익명 비교판에서 채택한 칸을 위에서부터 적었다. 역순에서 같은 차를 다시 골랐다. 오른쪽 운전대인 일본 시장 참조와 게임의 왼쪽 운전석, 표에 명시한 축거 차이를 유지했다.

| 장면 | Broad St Coupe | Parkway GT |
| --- | --- | --- |
| 설계 | [YYXYY](data/av/71c/fr_coupe/design) · sickle의 낮은 앞끝과 뒤로 짧아지는 옆창. ledge는 뒷좌석 위가 높아 세단처럼 보였다. | [XYXYY](data/av/71c/fr_grand/design) · bridge의 긴 유리와 뒤 어깨에서 이어지는 아치. hip은 뒤 유리가 짧고 윙이 지붕 아래로 묻혔다. |
| 구현 | [YYYYYX](data/av/71c/fr_coupe/build) · knife는 아래로 꺾이는 붉은 렌즈와 호박색 윗줄, 둥근 안개등·세 송풍구를 살렸다. oval은 가는 한 줄과 넓은 흡기구로 앞끝이 무거웠다. | [YYXXYX](data/av/71c/fr_grand/build) · islands의 어두운 테두리에 방향·제동 두 개·후진등을 넣었다. tray의 흰 분리판과 직선형 대시보드는 실차의 깊이와 감싸는 느낌이 약했다. |
| 수정 | [운전석](data/av/71c/fr_coupe/final/live/driver.jpg)의 작은 필러 바늘은 엔진 부하에 반응한다. 실차 과급 압력 계측은 모사하지 않는다. | [YYY](data/av/71c/fr_grand/arch) · 앞 방향지시등 가장자리가 안으로 뒤집혀 보였다. flute의 직선 마감보다 oval의 둥근 가장자리와 옆 흡기구 가로 살이 명확했다. |
| 전후 | [XXYYYY](data/av/71c/fr_coupe/final) · 시범 모델의 짙은 뒤 띠와 큰 윙을 없앴다. 불러오는 동안에도 두 줄로 나뉜 방향·제동등을 쓴다. | [YYXYXX](data/av/71c/fr_grand/final) · 평평한 뒤판에서 볼록한 펜더로, 직사각형에서 각기 다른 반사판을 가진 둥근 등으로 바꿨다. |

- [뒤 3/4 네 쌍](data/av/71c/angles.json)에서 새 차는 YYXX다. R32의 낮은 옆 받침과 큰 두 원, NSX의 가로 띠와 작은 지붕, 쿠페의 짧은 트렁크와 안쪽으로 내리는 등, GT의 윙 아래로 보이는 유리와 네 구획이 양 순서에서 구별된다. GT는 추적 제동 때 네 구획 중 가운데 두 개만 밝다.
- [도심 전환](data/av/71c/garage/trip.json)은 별도 프로필에서 시작했다. [쿠페](data/av/71c/garage/start.jpg)로 첫 운행 후 G로 [GT](data/av/71c/garage/switch.jpg)를 선택하고 탭을 새로 불러 [같은 GT로 운행](data/av/71c/garage/resume.jpg)했다. 요청 목록이 비는 경우가 있어 실제 장착 직후의 차체, 음향 처리기의 차량 인자와 저장 ID를 읽었다. 세 번 모두 일치했다. [장착 관찰 코드](../dev/av/street/reentry.ts)는 개발 서버에만 들어간다.
- 각 차의 조향·압축 8자세에서 교차 0, 경사면 네 바퀴 접지, 데이터 손상 시 기본 차체로 운전 후 재시도로 운전석과 등화 복구를 확인했다. [쿠페](data/av/71c/fr_coupe/wheels)와 [GT](data/av/71c/fr_grand/wheels)의 376틱 전후 속도는 각각 60.138·62.611km/h다. 차체 판정에서는 1440×900, DPR 1, Chrome 기본 WebGPU, `quality`를 썼다.
- 매 단계에 붙인 [공식 화면](../dev/av/references.json) U0·U1·U7과 F2·F3·F6에서 중심의 외곽, 시선 흐름, 동작의 피드백과 표면 마감을 대조했다. 채택본은 뒤 유리 가장자리와 어두운 렌즈 안쪽, 차축·아치 사이 시차가 U보다 잘 분리됐고 나머지 축에서 열세를 찾지 못했다. F의 저녁 도로와 숲길에서는 조명 부호와 차 방향이 비슷한 정도로 읽혔다. 먼 배경의 세밀함과 전체 게임의 동등성은 판정 범위 밖이다.


### 71C · 흡기·배기와 익명 판정

[1993년 Toyota 발표](https://global.toyota/en/detail/7868203)의 순차 과급은 게임에서 3520~4298rpm 사이 부하에 따라 두 번째 터빈을 열고 닫는 음향으로 표현했다. 이 범위와 잔압의 감쇠는 연출값이다. 순정 녹음이나 원차 동력 곡선을 이식하지 않았다. 쿠페에는 [기존 흡기 응답](../src/shared/pilot-media.json)을 남겼다.

- 48kHz 스테레오의 같은 주행에 두 가설을 맞춰 X·Y와 Y·X로 들었다. 두 차 모두 설계 X Scavenge가 Y Overlap의 고른 배음보다 페달을 놓을 때의 압력 변화가 또렷했다. 구현은 쿠페 X·GT Y의 Blowdown을 골랐다. 다른 안 Reflection은 통로 두 개에서 돌아오는 음이 주로 낮게 남아 두 차의 재가속이 비슷했다.
- 첫 S에서 두 터보 4기통과 두 직렬 6기통이 각각 섞였다. 두 차 모두 수정 Y를 골랐다. X Midpipe의 지연 반사보다 [합류부](../src/audio/motor/blowdown.ts)의 배기 맥동을 바꾼 Y에서 4기통의 짧은 고역과 6기통의 낮은 회전음 위로 올라오는 두 터빈이 잘 갈렸다. [쿠페 YY](data/av/71c/audio/fr_coupe/cue)·[GT XY](data/av/71c/audio/fr_grand/cue)의 기어·회전수 하강과 738틱 이후의 복귀를 U1·F3, U0·F6 옆에서 확인했다.
- [쿠페 전](data/av/71c/audio/fr_coupe/stock-before.ogg)과 [후 Y](data/av/71c/audio/fr_coupe/stock-after.ogg), [GT 전](data/av/71c/audio/fr_grand/stock-before.ogg)과 [후 X](data/av/71c/audio/fr_grand/stock-after.ogg)의 원래 음량은 주행 믹스다. 익명 비교에는 −23 LUFS에 맞춘 별도 WAV를 썼다. [R32·NSX와의 음원 단독 비교](data/av/71c/quartet.json)는 기존 S의 부분 부하 추적 3초씩을 재사용했다. 순서 XYYX에 각각 쿠페·쿠페·GT·GT가 있었다. 쿠페는 두 비교차보다 낮은 주기로 잘게 끊겼다. GT는 R32보다 낮은 울림이 넓고 NSX의 코맹맹한 중역보다 흡기 소리가 뒤로 물러났다. 순서를 바꿔도 같은 단서가 들렸다.
- 순정·전 부품 2단계에서 각각 960틱의 물리 기록이 변경 전후 동일했다. [쿠페](data/av/71c/audio/fr_coupe/comparison.json)는 369·633과 306·497틱, [GT](data/av/71c/audio/fr_grand/comparison.json)는 383·800과 318·514틱에 변속했다. [처리기 404와 재시도, 오류 후 대체 출력](data/av/71c/audio/recovery.json)에서도 양 채널이 유지됐다.

| 차량 | V · 추적 | S · 같은 동력원 | 오답 및 반례 |
| --- | --- | --- | --- |
| Broad St Coupe | [10/10 · 4/4](data/av/71c/fr_coupe/blind/verdict.json) | [9/10 · 3/4](data/av/71c/audio/fr_coupe/ear/results.json) | 측면·등화 가림에서 R32보다 짧고 낮은 뒤 데크. 저속은 Evo VI, 맞춘 부분 부하는 AE86으로 읽었다. 피치 대조 0·1. |
| Parkway GT | [10/10 · 4/4](data/av/71c/fr_grand/blind/verdict.json) | [9/10 · 4/4](data/av/71c/audio/fr_grand/ear/results.json) | 측면·등화 가림에서 GT3와 달리 뒤로 긴 지붕에 윙이 따로 솟는다. 실내 부분 부하에서 R32로 읽었다. 피치 대조 0·0. |

- V 첫 표본은 2·0개 정답이었다. [등화와 윤곽](data/av/71c/fr_coupe/contrast/pair.json)에서 유리 면적과 폭만 쓰는 안은 높은 윙을 해치백으로 혼동했다. [낮은 윙](data/av/71c/fr_grand/contrast/pair.json)의 그림자를 독립된 판으로 판독하고 [높이만 보는 안](data/av/71c/fr_grand/pillars/pair.json)보다 촬영각에 덜 의존하는 데크의 평평한 부분과 등화 경사·직경·간격을 택했다. `--pedestal`로 두 차 모두 새 표본에서 실루엣·가림 각 2/2다.
- S 첫 표본은 5/10·1/4와 6/10·3/4였다. GT의 피치 대조가 9·3으로 더 높거나 같았다. [쿠페](data/av/71c/audio/fr_coupe)·[GT](data/av/71c/audio/fr_grand)의 rotor·stereo·azimuth·orbit 비교에서 흡기 에너지보다 차수 사이의 맥동과 좌우 음량의 변화가 유용했다. 방향의 부호를 빼면 실내에서 돌아보는 소리가 통과음으로 들려 두 번째 표본은 각각 7/10·3/4, 8/10·1/4였다. 머리 회전과 통과음을 구분해 `--orbit`으로 잠갔다.
- GT의 [일반 10개](data/av/71c/audio/fr_grand/orbit/results.json)는 9개를 맞혔다. 이 결과와 오답은 그대로 보존했다. 2/4에 그친 동력원 비교에는 [기존 실패 자료와 독립 대조군](data/av/71c/audio/fr_grand/matched.json)으로 두 안을 비교했다. 동력원별 흡배기 차수는 유지하고 지정된 네 입력에서만 회전수를 추정했다. 고역 감쇠로 GT3를 다른 차로 단정한 안보다 모름을 택한 안을 사용했다. `render.ts --close-only`로 새 네 쌍만 생성하고 `lock.py --groups --keep-sound=orbit`으로 선행 답안과 잠금 해시를 연결했다. 두 방식 모두 18종, 모름 허용, 역순 판정과 대조음을 유지한다. 실패 자료는 판정에서 제외했다. 전동·연소 혼동은 없었다. 검색 결과가 실제 청취자의 인식률을 뜻하지 않는다.

## 71D · Fairmount Turbo와 Rittenhouse S

1.104.0 `c846e7bd`의 차고·튜닝과 위 제원표를 유지한다. 71C의 표준 환경 한 곳에서 새 두 차의 정상 동작·복구와 시청각 차이를 살핀다. 앞선 여섯 대의 통과한 V·S 자료는 그대로 집계한다.

- [스바루의 일본 출시 자료](https://www.subaru.co.jp/news/archives/14_07_09/14_08_25_102443.html)와 [2014년 8월 실차 사진·사양](https://car.watch.impress.co.jp/docs/news/663292.html)에서 VAB의 긴 캐빈과 각진 전후 펜더, 위로 열린 흡기구, 검은 격자와 양쪽 두 개씩의 배기구, 붉은 실내 마감을 확인했다. 큰 윙과 받침은 Type S 사진을 참고한다. 게임의 타이어 폭·윤거를 유지하고 2.0L 수평대향 4기통에 트윈스크롤 과급의 음향을 구현한다.
- [Porsche의 991 세대 사진과 설명](https://newsroom.porsche.com/en_US/products/porsche-911-targa-generations-history-21037.html)에서 세 홈이 있는 은색 바, 뒤를 감싸는 유리, 측면에서 보이는 지붕 개구부를 확인했다. [미국 판매 991.1 4S](https://bringatrailer.com/listing/2015-porsche-911-targa-4s-30/)의 20인치 휠, 밝은 시트와 대시보드, 3.8L 후방 엔진을 맞대어 본다. 지붕을 연 상태로 제작하고 실차의 지붕 개폐 기능은 추가하지 않는다.
- 외곽 구조로 차종을 구별하는 안과 유리·실내 깊이에서 시작하는 안을 앞뒤 순서를 바꿔 대조한다. 음원은 회전 차수와 방출 위치, 페달을 놓고 다시 밟을 때 남는 울림을 분리한다. GC8·Evo VI·964의 보존 자료를 혼동 대조군으로 삼는다.

### 71D · 차체와 시점

개발용 [대조판](../dev/av/boards.ts)의 [U0·1·7과 F2·3·6](../dev/av/references.json)을 각 행에 두고 앞뒤 순서를 바꿨다. 아래 순서는 첫 배열의 선택이다. 화면과 주행은 Chrome 기본 WebGPU, 1440×900, DPR 1, `quality` 한 조건이다. 참조 화면은 저장소에 넣지 않았다.

| 단계 | [WRX](data/av/71d/awd_rally) · [제작](../tools/av/awd_rally) | [타르가](data/av/71d/rr_targa) · [제작](../tools/av/rr_targa) |
| --- | --- | --- |
| 설계 | XXYXX. sweep에서 낮은 날개가 뒤 유리와 합쳐졌다. rampart의 각진 펜더와 양끝 받침, 긴 측창을 살렸다. | XXYYX. bay의 유리 면적을 늘리면 옆에서 은색 띠가 좁아졌다. arch의 높고 넓은 바와 세 홈을 택했다. |
| 구현 | YYXXYX. 스쿠프 안쪽을 보이게 고치고 blade와 spire를 대조했다. 높은 입구의 두 칸막이, 격자 옆 C형 렌즈와 안개등, 뒤 제동 윤곽이 선명한 spire를 택했다. | YYXXYY. shadow의 어두운 실내는 뒤 유리와 겹쳤다. linen의 밝은 시트와 얇은 뒤 띠, 운전자 쪽 다섯 계기, 큰 앞 램프를 택했다. |
| 수정 | YYX. 유리 밖으로 나온 머리받침을 안쪽으로 옮겼다. cross의 긴 수평선보다 net의 낮은 뒷좌석과 검은 망이 범퍼 이음부를 잘 가렸다. | XX. 앞 기둥이 중간에서 끊긴 문제를 고쳤다. frame은 화면 위쪽을 크게 가렸다. lift에서 기둥을 위로 잇고 실내가 노출되는 외부 시점에도 대시보드 윗면을 남겼다. 두 외부 화면이 같아 차이가 있는 실내 두 컷만 비교했다. |
| 치수 | YYY. 전장 4.444m와 높이 1.516m를 4.400m·1.522m로 맞췄다. | YXY. 전장 4.373m와 높이 1.273m를 4.360m·1.254m로 맞췄다. |
| 게임 | [전](data/av/71d/awd_rally/final/legacy/stop.jpg) · [후](data/av/71d/awd_rally/final/live/stop.jpg) YXXYXX. 후미 한 줄을 두 모서리로 나누고 양쪽 두 개씩 배기구를 냈다. | [전](data/av/71d/rr_targa/final/legacy/stop.jpg) · [후](data/av/71d/rr_targa/final/live/stop.jpg) YYYXXY. 뒤 유리와 엔진 덮개, 후미등과 열린 좌석이 따로 보인다. |

- 두 차 모두 fold의 끝 176mm에 변화를 몰면 앞뒤 모서리의 반사가 압축됐다. ramp의 414mm 구간에 나누고 차축·운전석·카메라는 그대로 뒀다. [WRX](data/av/71d/awd_rally/mould/ramp/fit.json)와 [타르가](data/av/71d/rr_targa/mould/ramp/fit.json)에서 전륜 40mm 압축과 양쪽 조향 8자세 간섭 0건, 눈과 가장 가까운 면까지 각각 149.5·233.8mm다.
- WRX의 펜더 테두리와 스쿠프 안쪽에 반대로 보간된 법선이 남았다. [XY](data/av/71d/awd_rally/bead/comparison.json)에서 모든 면을 평평하게 한 flat보다 꺾인 부분만 분리한 split의 윤곽이 연속적이었다. [네 부품의 수정](data/av/71d/awd_rally/shading.json) 전후 인덱스를 펼쳐 삼각형 좌표·순서·UV·재질·변환과 나머지 법선이 모두 같음을 해시로 확인했다. [패킹 후 전면과 사선](data/av/71d/awd_rally/surface/comparison.json)에서 새 음영을 대조하고 앞선 차체의 접지·V·메뉴 자료를 재사용했다. [원본 검사](../tools/av/glb.py)는 최종 GLB에 그대로 적용했다.
- 앞뒤 주행 376틱의 접지와 조향, 실내·보닛·추적 전환, 경사 네 바퀴와 모델 손상 대체·같은 틱 재진입은 [WRX](data/av/71d/awd_rally/wheels)와 [타르가](data/av/71d/rr_targa/wheels)에 보관했다. 실차와 다른 차대 치수와 구동계는 위 표에 있다. WRX는 직렬화되는 과거 사양 설명에 hatchback이 남아 있다. 저장·재생용 프리셋을 유지하며 게임 모델은 4도어 세단이다. 타르가 뒤 유리는 반사 위주의 유색 표면이라 뒤에서 실내가 그대로 투과되지는 않는다.
- [차체 맞대기](data/av/71d/bodies.json) XXYX에서 GC8의 짧은 뒤 창과 한쪽 배기, Evo VI의 낮은 캐빈과 각진 덮개, 964의 막힌 지붕과 두꺼운 가로 띠를 구분했다. 공식 U 장면의 외곽 대비·초점·움직임 전달에서 열세를 찾지 못했고, 날개 밑과 지붕 너머로 겹친 면의 시차는 앞섰다. F 장면과 비교하면 근거리 유리·제동등·바퀴 경계는 분명하다. 원경과 길가의 빛이 차체에 이어지는 정도는 72에서 다룬다. 이 평가는 해당 화면의 AI 대조에 한정된다.

### 71D · 엔진과 검증

[스바루의 길이가 같은 배기 매니폴드 사양](https://sp.subaru.jp/wrx/sti_ej20finaledition/content/spec/pdf/sti_ej20finaledition.pdf#page=1)은 후기 EJ20의 구조 참고다. [2014 Targa 시승기](https://www.motortrend.com/reviews/2014-porsche-911-targa-4s-first-drive)는 개방 시 운전석에 섞이는 바람과 뒤쪽 엔진의 기준이다. 실차 녹음에 대한 일치도는 측정하지 않았다. 아래 비교는 직접 합성한 소리만 48kHz 스테레오, 3초, −23 LUFS로 맞췄다.

- 설계 X·X. Scatter의 두 반사 경로가 변속 사이의 저음을 덮었다. Opposed로 좌우 뱅크의 위상과 회전 차수를 분리했다. 구현 Y·Y. Volute의 일정한 반사보다 Banks의 흡기 열림과 과급 변화가 선명했다. 타력·재가속 Y·Y. Pressure의 반사음은 페달을 뗄 때 빨리 사라졌다. Opposing으로 앞쪽 과급기의 방출과 뒤쪽 짧은 소음기의 여운을 달리했다.
- 첫 S는 양쪽 모두 일반 4/10, 유사 1/4였다. WRX의 전부하에서 직렬 4기통과, 타르가의 저속에서 과급 6기통과 섞였다. [WRX](data/av/71d/audio/awd_rally/ports)·[타르가](data/av/71d/audio/rr_targa/ports) X·X에서 양쪽 공명통을 교대로 치는 Flap보다 좌우 흡기차와 가속 중 높은 차수를 살린 [Opposing](../src/audio/motor/opposing.ts)을 골랐다. [실내 차음](../src/audio/motor/partition.ts)도 열린 지붕에서 배기 고역을 더 통과시킨다. 앞쪽 터보는 페달을 놓아도 축의 회전과 압력이 따로 줄어든다.
- [WRX 전](data/av/71d/audio/awd_rally/stock-before.ogg)과 [후 X](data/av/71d/audio/awd_rally/stock-after.ogg), [타르가 전](data/av/71d/audio/rr_targa/stock-before.ogg)과 [후 X](data/av/71d/audio/rr_targa/stock-after.ogg)를 들었다. [부분 부하 맞대기](data/av/71d/peers.json) YYX에서 GC8의 불균일한 저음과 Evo VI의 높은 금속성, 964의 팬 성분이 구별됐다. 변속 전후 화면은 [WRX YX](data/av/71d/audio/awd_rally/cue)와 [타르가 XY](data/av/71d/audio/rr_targa/cue)다. 순정·전 부품 2단계 960틱의 위치와 변속은 전후 같았다. 두 차의 [모듈 요청 실패·재시도와 처리 오류](data/av/71d/audio/recovery.json)에서 대체음으로 복귀했다.
- V 첫 표본은 각각 2/10이었다. [윙 아래](data/av/71d/awd_rally/pillars)와 [열린 지붕](data/av/71d/rr_targa/canopy)에서 차축과 유리의 범위를 따로 읽었다. 치수 보정으로 WRX 측면이 Evo VI와 다시 섞여 실루엣만 쓰는 안과 휠 중심 간격을 반영하는 안을 대조했다. 후자는 WRX와 구형 두 대를 나눴지만 비교용 Evo VI 두 컷을 GC8로 오인했다. [WRX](data/av/71d/awd_rally/blind/verdict.json)와 [타르가](data/av/71d/rr_targa/blind/verdict.json) 채택본은 각각 10/10, 추적 4/4, 가림·외곽 각 2/2다.
- [WRX S](data/av/71d/audio/awd_rally/ear/results.json)의 공회전 한 건은 GC8이었다. 타르가는 5/10·1/4 뒤 [고역의 상대 감쇠와 팬 동기](data/av/71d/audio/rr_targa/spread.json)로 7/10·3/4를 얻었다. 통과한 [유사 네 건](data/av/71d/audio/rr_targa/slope/results.json)은 모름 한 건과 피치 대조까지 고정했다. 저회전에서 고차 성분이 약해지는 정도를 광대역 에너지 또는 회전수로 보정한 [두 방식](data/av/71d/audio/rr_targa/velocity-fall.json)은 실패 사례와 다른 세 차의 비교에서 동률이었다. 시점별 차음에 덜 좌우되는 추정 회전수를 택했다. 일반 열 건만 새로 봉인해 [최종 S](data/av/71d/audio/rr_targa/ear/results.json)에 합쳤다. 두 차의 피치 대조 정답은 모두 0이다. 별도 자유 응답 모델은 쓰지 않았다.

### 일반차 8대 합계

[집계](data/av/71d/collection.json)는 71A~C의 통과 자료를 다시 재생하지 않고 더했다. 각 차의 V는 10/10이다. S 일반·유사는 Civic 9·4, Accord 10·3, Silvia 9·3, Supra 9·4, Golf 8·3, WRX 9·4, 타르가 10·3, 964 10·3이다. [선택 화면](../public/circuits/cars.webp)의 여덟 칸은 모두 비어 있지 않고 서로 다르다.

[이전 차고](data/av/71d/audio/garage.json)는 61A 세 번째 저장에서 발급 면허, 두 보유 차와 선택한 964, Civic 터보 1단계를 되살렸다. 메모리 복사본에 부품 비용을 지급하고 여섯 대를 구매했다. 기존 두 대는 다른 시작 차의 독립 사본에서 가격을 확인했다. 여덟 대 모두 중복 구매를 막고 선택·부품 4종·차감·저장·재개와 이전 키의 바이트 보존을 확인했다. [계약](../dev/av/street/collection.ts)과 [집계](../dev/av/street/collection.py)에 재현 경로가 있다. 타입 검사, 변경 TS의 ESLint와 `tests/vehicle-media.test.ts`의 전체 18대 공개 ID 선택을 통과했다. 다음은 [72A](av-slices.md#s72a)다.
