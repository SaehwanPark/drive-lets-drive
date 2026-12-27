# Race Plus의 통로와 변속 · Phase 70C

> **이력 전용 · 비교 범위 정정 (2026-12-27)**: 이 문서의 우마무스메 비교는 드라이빙 게임과 무관한 기준 혼입으로 기각됐다. 현재 제작·검수의 요구나 참조자료가 아니다. 당시 기능·기록·재현 자료는 보존한다. [현행 드라이빙 참조 범위](av-direction.md#visual)만 적용한다.

[직전 1.99.0](av-electric.md) `88e0faa0`과 [1.84.1 원본](av-baseline.md)을 보존한다. [2022년 양산 제원](https://media.mercedes-benz.com/en/article/f2612158-3abe-409c-8b75-6581489ee0f2), [2024년 기록차](https://media.mbusa.com/news/629090-min-mercedes-amg-one-breaks-its-own-lap-record-on-the-nurburgring-nordschleife), [AMG ONE 공식 사진과 소리](https://www.mercedes-amg.com/en/amg-one), [내연기관](https://www.mercedes-amg.com/en/technical-briefing-combustion-engine)과 [전동계](https://www.mercedes-amg.com/en/technical-briefing-hybrid-system)를 대조한다. 자료는 열람만 한다. 외부 표식·녹음·메시를 게임에 넣지 않는다.

- [이전 물리](legends-hybrid.md)의 축거 2720mm, 길이·폭·높이 4756·2010·1261mm를 기준으로 한다. 19·20인치 휠과 시각 폭 285·335mm를 적용하고 게임의 실효 반경 348mm, 앞뒤 하강 37·30mm, 윤거와 시점은 유지한다. 은색 측면과 빨간 서킷 사선의 창·펜더 경계를 맞추고 정면 3셀, 뒷등과 중앙 배기, 보닛에서 보이는 루버, 조향할 때 계기와 도로의 경계를 비교한다.
- 설계는 바람이 지나는 개구부와 좁은 천장을 따라가는 안, 차폭 양단의 조명과 뒤 날개·중앙 배기 위치를 먼저 정하는 안으로 나눈다. 같은 중성광과 젖지 않은 주행·제동 장면에서 비교한다. 구현과 수정은 용도별 두 안을 다시 비교한다. 날개와 루버가 서로 또는 덮개에 닿으면 제외한다.
- 음향은 세 배 회전 점화 성분과 중단되는 뒤축 하중, 전륜의 연속 음정과 터빈의 잔향 중 어느 것이 변속을 더 잘 읽히게 하는지 비교한다. 시간축은 고정하고 1단 출발과 변속, 재가속과 제동을 한 입력으로 남긴다. 가려진 V·S와 같은 속도의 대조는 [공통 기준](av-direction.md#identity)을 따른다. 개발 자료를 새 판정에서 배제한다.
- 표준 Chrome WebGPU 1440×900, DPR 1, quality, 48kHz 스테레오. 성능 계측은 하지 않는다. 배터리와 120Hz 위치·변속, 기록 키·고스트, 복구를 확인한다. 제품 완성 후의 사람 평가는 별도다.

## 차체 · 1.100.0

[차량 원본](../assets/source/cars/one/one.blend)과 [제작 코드](../tools/av/one/model.py)는 외부 차체를 쓰지 않는다. [계약과 출하용 메시](data/av/70c/model.json)는 506개 노드와 삼각형 389,604개다. 거울 제외 폭 2010.00mm, 길이 4755.76mm, 높이 1261.00mm, 눈과 가장 가까운 좌석 사이 167.98mm다. 기존 윤거 1686mm에 335mm 타이어를 써서 뒤 바깥면이 차체보다 한쪽 5.5mm 넓다. 접촉·시점·공력 계산은 그대로다.

[대조 장면](../dev/av/references.json)은 우마무스메 0·1·7과 FH6 2·3·6이다. 각 행에서 첫 안을 놓은 위치를 쓰고 순서를 뒤집어 판단을 대조했다. 촬영 환경은 하나다. 스튜디오에서 자른 부분과 실제 추적·운전석을 구분한다.

| 단계와 순서 | 관찰과 선택 |
| --- | --- |
| [설계](data/av/70c/design/comparison.json) · valley와 beacons · XXXYYY | 개구부를 크게 낸 쪽은 등화가 휠 아치에 묻혔다. 양쪽 3셀과 날개를 먼저 놓은 beacons에서 외곽과 하단을 읽기 쉽다. 둘 다 배기 끝이 뭉툭하다. |
| [구현](data/av/70c/build/comparison.json) · jewel과 plenum · YXXXYY | 곡면을 타는 조명이 공중에 뜬 평판보다 좋았다. 둘 다 눈과 의자 간격 134mm와 위 숫자 겹침으로 탈락했다. jewel은 아치 면이 뒤집혔고 길이도 4777.85mm다. |
| [끝단](data/av/70c/fascia/comparison.json) · lip과 bead · XYXYYX | 돌출된 립은 전면 깊이가 살아났고 호 길이로 정렬한 테두리는 위쪽 선이 안정됐다. 각각 창과 흡기 테두리의 뒤집힌 면을 걷어 냈다. 길이와 좌석을 수정했다. |
| [유리](data/av/70c/window/comparison.json) · flush와 rail · XYYY | 낮은 테두리만 두면 측면에서 유리가 지워진다. rail의 지붕과 앞 유리 경계, 프레임을 채택했다. |
| [시야](data/av/70c/sight/comparison.json) · halo와 visor · YX | 매립 계기가 송풍구 세로 리브보다 시선 이동이 짧다. 두 안 모두 아래 눈금과 그립 굴곡이 남아 보류했다. |
| [계기](data/av/70c/gauge/comparison.json) · saddle과 podium · YY | 휠 턱을 도려낸 쪽은 조향 때 계기와 닿았다. 계기와 실시간 표시를 함께 37mm 올리고 곡선 그립을 쓴 podium을 채택했다. |
| [통합](data/av/70c/final/comparison.json) · 직전과 신규 · XXYXYY | 같은 376틱에 [98km/h](data/av/70c/final/live/road.jpg), [제동](data/av/70c/final/live/stop.jpg), [조향](data/av/70c/final/live/steer.jpg)을 확인했다. 중앙 흡기부터 검은 등줄기, 양쪽 5개 루버, 큰 배기와 두 작은 배출구까지 끊기지 않는다. |

0의 주인공과 뒤쪽 주자, 1의 옆 윤곽, 7의 얼굴과 화면 안내처럼 주시점이 명확한지 봤다. 최종안에서는 추적 때 도로 중앙이 열리고 등화와 날개 사이 배경이 보여, 겹친 윤곽을 나누는 점에서 0보다 앞선다. 계기와 전방 시선 사이 가림도 없다. FH6의 2에서 두 차가 갈라질 때의 등화 간격, 3의 추적 중심선, 6의 후면 광택과 어깨선을 각각 대조했다. 해당 거리에서 차폭과 진행 방향, 면을 따라 움직이는 밝은 선이 비슷하게 읽혔다. 배경과 전체 게임의 우열로 확대하지 않는다.

[간섭](data/av/70c/gauge/podium/motion.json)은 고정부와 11개 가동부, 가동부끼리 닫힘·절반·열림에서 모두 0건이다. [조향과 스트로크](data/av/70c/gauge/podium/fit.json)는 좌우 17.5·35도와 40mm 상승 8자세다. [910틱](data/av/70c/wing/open.jpg) 209.85km/h에서 날개 −0.035rad, 루버 0에서 [912틱](data/av/70c/wing/closed.jpg) 제동 208.62km/h에 −0.37과 −0.49rad로 바뀐다. 서로 다른 앞뒤 하강량을 반영하고 [경사 3075](data/av/70c/wheels/slopes.json)에서 네 바퀴의 국소 접지를 확인했다. 손상 GLB에서 [대체 차량](data/av/70c/wheels/lostfalse.jpg)과 [복원](data/av/70c/wheels/restoredfalse.jpg)을 같은 342틱에 대조했다. [세 코스](data/av/70c/retention.json)의 키·개인 기록과 참조 고스트는 물리 4, 고정 사양 1로 격리된다.


## 구동음과 식별

공식 [음향 자료의 분석값](data/av/70c/audio/amg.json)에서 정지 3.5초에 96·236·376Hz, EV 주행 7초에 72·188·124Hz, 트랙 가속 3.5초에 376·152·228Hz, 통과 5.25초에 404·212·1048Hz가 두드러진다. 회전과 마이크 위치가 일치하는 녹음은 아니다. 게임의 공회전 1250rpm과 V6 점화 3차를 유지하고 전기 구동과 배기 대역이 바뀌는 양상을 참고했다. 터빈 회전은 실측하지 않았다. 압력·압축기·발전 전력으로 추정한다.

- [설계](data/av/70c/audio/principle/levels.json)에서 pipes와 transfer, [구현](data/av/70c/audio/instrument/levels.json)에서 manifold와 pulses, [수정](data/av/70c/audio/detail/levels.json)에서 ceramic과 plume을 각각 정순·역순으로 들었다. 같은 주행의 2.65초와 8.05초부터 각 3초를 −23 LUFS로 맞췄다. 뒤쪽만 강조하면 변속 때 속도가 끊겨 보인다. transfer의 일정한 고음을 기류로 바꾸고, 압력파의 날카로운 단음 대신 차수 합성에 불규칙한 압력 변화를 얹은 plume을 채택했다. ceramic은 고회전에서 얇게 울렸다.
- [출력·제동·에너지·위치](data/av/70c/audio/power/power.json.gz) 29열 1920틱은 [직전](data/av/70c/audio/before.ogg)과 [적용 뒤](data/av/70c/audio/after.ogg) 추적에서 같다. 0.514413kWh 사용, 0.299110kWh 회수, 0.081256kWh 손실, 잔량 8.103441kWh다. [50ms 창](data/av/70c/audio/mix.json)과 [비교용 전륜·후방 분리 녹음](data/av/70c/audio/stems.ogg)에서 623·796·1001틱 변속 때 전륜은 484·677·853Hz로 이어진다. 전후 100ms의 뒤 배기는 502→405, 511→439, 515→444Hz로 떨어진다. 같은 차의 제동 장면과 비교하면 날개가 닫히고 전륜 회생이 올라오는 순서를 읽을 수 있다. [입력 누락](data/av/70c/audio/diagnose/drop.json) 전·중·후 RMS는 0.06389·0·0.06581이다.
- **V** · [첫 7/10, 추적 1/4](data/av/70c/hold1/blind/verdict.json)에서 낮 두 건을 GT2, 심야 한 건을 R32로 오인했다. [등화 분리와 흡기 윤곽](data/av/70c/contrast/comparison.json) XYYY와 역순에서 밝은 등이 합쳐지는 조건을 비교했다. 지붕의 단차와 등화 전체 폭을 쓰면 세 건과 별도 GT2 반례를 구별했다. [새 표본](data/av/70c/blind/verdict.json)은 10/10, 추적 4/4, 앞·뒤·옆 각 2/2, 부품 가림과 실루엣 모두 정답이다. 측면의 축거는 Accord, 사선의 흡기는 919, 심야 등화는 GT2가 가깝다.
- **S** · [개발용 NSX와 부분 부하](data/av/70c/audio/diagnose/comparison.json)에서 뱅크만으로는 양쪽이 NSX였다. [독립 회전 차수](../dev/av/timbre/dual.py)는 18종 제원과 공통 롤러 속도에서 전륜 감속비·반경에 대응하는 대역의 돌출을 더해 구분했다. 2차와 4차는 모델 가설이다. [첫 판정](data/av/70c/audio/bank/results.json) 5/10과 1/4에서 운전석의 강한 기계 2차가 V4로 들렸다. [전달량과 우회 통로](data/av/70c/audio/inside/levels.json) 순·역순 비교에서 두 안 모두 가속과 변속을 구분했다. 우회 통로는 고역이 전륜을 가렸다. 운전석에만 엔진실 1.04, 뒤 배출구 15.7의 차폐 전 계수를 적용했다. [새 판정](data/av/70c/audio/ear/results.json)은 8/10과 3/4, 음정 단독 0/10과 1/4, 연소·전기 오인 0건이다. 저속 두 건은 NSX, 같은 부하 첫 건은 미정이다. [음량](data/av/70c/audio/ear/levels.json)은 −23.0003 LUFS, 50ms RMS와 피크를 병기했다.

[외형](../dev/av/identity/judge.py)은 `--scoop`, [음향](../dev/av/timbre/lock.py)은 `--car=one --dual`이다. [시드 731의 입력과 행 순서](../dev/av/hybrid/road.ts), [외형](data/av/70c/hashes.json)과 [음향 해시](data/av/70c/audio/hashes.json)를 보존한다. 판정에는 제작·첫 실패·이전 표본을 제외했다. 자유 응답은 미측정이다. 이 결과는 자동 비교와 AI 검토이며 사람의 평가와 구분한다.
