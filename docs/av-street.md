# 일반차의 외형과 동력원 · Phase 71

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
