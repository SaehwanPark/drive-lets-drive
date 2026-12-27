# 두 세대의 기록차 · Phase 70A

## 원본과 기록

[1.97.0](av-thunder.md)에서 같은 시드 71, Sport, 120Hz, 960틱의 직선 가속·감속·재가속을 남겼다. GT2는 181·312·531, GT3는 238·422·838틱에 변속했다. 1.84.1은 [초기 비교 기준](av-baseline.md)이다. [기록 검증](legends-manthey.md)의 물리 4와 사양 1, 120Hz 입력과 고스트는 고정한다. [참조표](legends-reference.md)의 독립 구간은 조정에 쓰지 않는다.

- GT2는 [2021년 991.2의 실주행·계기·기록](https://newsroom.porsche.com/en_US/2021/products/porsche-911-gt2-rs-manthey-performance-kit-lap-record-nuerburgring-nordschleife-24889.html), [키트와 측면·전후 사선](https://www.manthey-racing.com/kit-911-gt2-rs-9912?title=2026), [순정 바퀴](https://newsroom.porsche.com/dam/jcr%3A7b4d72bf-075f-4af0-bdbc-88491ef75b14/PCNA18_0106_us.pdf.PDF#page=6)와 [배기 및 실내](https://newsroom.porsche.com/en/products/porsche-911-gt2-rs-world-premiere-festival-of-speed-2017-goodwood-13892.html)를 본다. 기본차 4549×1880×1297mm, 축거 2453mm, 265/35 ZR20과 325/30 ZR21. 뒤 3800cc 수평대향 6기통 트윈 터보 515kW, 게임 상한 7400rpm.
- GT3는 [2026년 992.1의 실주행](https://www.manthey-racing.com/645389-minutes-porsche-911-gt3-rs-manthey-kit-sets-official-lap-time-nordschleife), [키트의 여섯 핀·분할 윙·후면·측면](https://newsroom.porsche.com/en/2024/products/porsche-911-gt3-rs-with-manthey-kit-37927.html), [기본차 제원](https://newsroom.porsche.com/dam/jcr%3A1d390f77-93c3-49c0-89c7-634f5f02b26a/S22_3515_en.pdf#page=3)과 [계기와 운전대](https://newsroom.porsche.com/en_US/2022/products/porsche-911-gt3-rs-world-premiere-29439.html)를 본다. 기본차 4572×1900×1322mm, 축거 2457mm, 275/35 ZR20과 335/30 ZR21. 뒤 3996cc 수평대향 6기통 자연흡기 386kW, 상한 9000rpm.
- 위 자료는 대조용이다. 타사 메시·사진·소리·로고를 넣지 않는다. 키트 장착 외곽 치수는 공개된 기본차와 사진의 축거 투영에서 추정한다. 네 바퀴 반지름 356mm, 축 중심과 1590mm의 물리 윤거를 고정하고 좌우 대칭인 시각 폭을 따로 쓴다. 조향·접촉점과 눈 높이 및 계기 마운트를 움직이지 않는다. 고정 공력 물리에 새 조작을 넣지 않는다.

## 차체와 구분 가설

각 차별 독립 Blender 원본에 첫 안은 지붕선과 도어 프레임, 펜더와 좌우 어깨가 만나는 세대별 곡선을 먼저 그린다. 둘째는 전면의 개구부, 뒤 날개 높이와 지지 방향, 배기구와 냉각 경로를 먼저 놓고 그 사이를 잇는다. 색을 없앤 1440×900 전후 사선·측면과 제동, 검은 윤곽과 역광, 같은 376틱 낮·심야 주행을 익명과 역순으로 대조한다. 가림·전타·비슷한 크기의 911을 반례로 둔다.

- 매 단계 [공식 장면과 해시](../dev/av/references.json)의 U7·1·0(소개·측면·두 주자), F6·3·2(벚꽃 뒤 사선·숲 추적·야간 시가지)를 나란히 연다. 주체와 외곽의 겹침·정보 순서, 중앙 진로와 차체의 분리·등화 및 접지의 경계를 대응시킨다. 정지 그림에서는 움직임이나 소리를 추정하지 않는다.
- [V·S](av-direction.md#identity)는 18종의 동의어와 모델 정답을 고정한다. V는 911 계열과 두 세부 모델을 분리해 각각 8/10·7/10 이상, 낮과 심야 추적 3/4와 앞·뒤·측면 각 1개 이상을 요구한다. S는 차별 8/10·유사 동력 3/4 이상, 전동 혼동 0과 음높이 대조를 넘겨야 한다. 4000rpm과 고회전에서 같은 부하·페달과 변속, 초기 로딩 실패 및 재시도도 별도 대조한다. 새로운 비공개 표본은 개발 입력과 분리하고 자동 판정과 미측정인 사람 평가를 구분한다.

## 설계 검토

- 차체 굴곡부터 잡은 `roof`의 GT2는 후면 가운데 빈 판과 낮은 유리, GT3는 높은 꼭짓점과 솟은 뒷펜더에 집중했다. 바람길부터 잡은 `flow`는 GT2의 양쪽 열교환기와 독립 배기, GT3의 중앙 열교환기와 등지느러미·깊은 하부 날개를 먼저 배치했다. 같은 차의 두 작업은 각기 다른 단면·차창·등화·날개 원본으로 작성했다. 두 차가 공유하는 것은 미터 단위 보간·리그·형상 도구다.
- 첫 `design`의 6장씩에서 모두 전조등이 묻혔다. GT2의 추가 `lens`에서도 동일하게 원의 일부만 보였다. 광학부 중심을 발광부에 맞춘 뒤에도 공통 단면을 1라디안만 그린 오류가 남아 있었다. 두 방식 모두 원주 전체로 재생성했다. `recheck`는 양쪽 모두 경사면과 평면 렌즈가 교차했고 GT2의 하부, GT3의 후미등 안쪽이 낮의 도장에 묻혀 탈락했다.
- `circle`은 펜더의 실제 단면에 광학계를 투영하고 후미를 어두운 테두리 안에 넣은 `stream`과, 별도 돌출 타원 하우징과 깊은 코너 냉각구의 `pods`다. 첫 안의 X 위치는 전후 6행에서 GT2 XXXYXX, GT3 YXYXYY, 검은 윤곽·반사·전타 3행에서 각각 XXY이고 역순에서도 같은 형상을 택했다. 두 차 모두 전자 채택. 후자는 앞의 냉각구가 잘 보이지만 제동 때 시선이 밝은 도장과 빨간 띠 사이를 오가고 GT3의 하부가 빗살로 끊긴다. 전자는 GT2의 양끝 발광부와 GT3의 가로 띠·중앙 쌍등이 회색 도장 위에서도 분리된다. GT2 앞 흡기구 바깥과 바퀴 안쪽의 빈 곳은 구현에서 재검사한다.
- 설계 단계의 정지 비교는 U7·1의 머리와 어깨처럼 옆유리와 지붕의 선을 이어 주체 경계 동등, U0의 중앙 두 주자 사이 겹침에 비해 중앙 하단의 날개와 등화 안에 보조 정보가 걸리지 않아 읽는 순서 우세다. F6의 양쪽 램프와 차폭, F2의 간판 속 제동점, F3의 숲 사이 차 지붕과 중앙 진로에 대응해 당사 1440×900 좌우 광학부와 화면 중앙 아래 추적차·소실점의 분리는 동등으로 봤다. 노면·환경 밀도와 실제 구동 시간은 이 설계 판정에 포함하지 않았다.

## 장착·주행·수정

[GT2 원본](../assets/source/cars/gt2/contract.json)과 [GT3 원본](../assets/source/cars/gt3/contract.json)에서 물리 접지 반경 356mm, 앞 축 −1210mm, 뒤 축 1243·1247mm, 좌우 ±795mm와 기존 시점은 그대로다. 명목 단면 폭은 차별 전후 265·325와 275·335mm로 만들었다. 차체 폭은 미러·타이어와 중앙 잠금구를 뺀 값이다. 뒤 타이어 어깨와 허브 끝은 고정 윤거 때문에 펜더보다 바깥이다.

| 단계와 판정표 | 첫 안과 둘째 안 | 선택·탈락 및 반례 |
| --- | --- | --- |
| [GT2 구현](data/av/70a/gt2/build/comparison.json) | 열교환기별 망 cells · 전폭 연결다리 bridge | 앞 유입부 3칸이 따로 읽히고 광택이 끝나는 cells 방향. 공통 램프 돌출로 4580·4579mm여서 둘 다 치수 미달 |
| [GT2 후미](data/av/70a/gt2/deck/comparison.json) | 말아 넣은 덮개 smoke · 분할 광학부 prism | 전장 교정 후 둘 다 4549.10mm. 덮개 가운데 흰 반사가 발광부를 끊어 prism 선택 |
| [GT3 구현](data/av/70a/gt3/build/comparison.json) | 익형 단면 압출 pivot · 폭 방향 리브 link | 고정면을 상대로 회전한 33위치에서 베어링·연결대 132건, 리브·아래 날개 22건의 부품쌍이 겹쳐 모두 폐기 |
| [GT3 재설계](data/av/70a/gt3/deck/comparison.json) | 고정 슬리브와 회전축 cuff · 고정축과 가동 슬리브 cradle | 양쪽 33위치 간섭 0. 보류 정면·윤곽은 비슷했고 중앙 가로 막대가 아래 날개와 겹쳐 보이지 않는 cuff 채택 |
| [GT2 실내](data/av/70a/gt2/interior/comparison.json) | 둥근 창 고무와 개별 계기 cowl · 넓은 띠와 안장형 계기 덮개 visor | 등간격으로 다시 나눈 곡선과 평평한 띠 모두 이전 흡기구·창틀의 뒤집힌 삼각형 해소. cowl의 앞 기둥 아래가 뜬다. **visor**의 봉제선 양옆에 세로 송풍구를 분리 |
| [GT3 실내](data/av/70a/gt3/visibility/comparison.json)와 [수정](data/av/70a/gt3/fitment/comparison.json) | 깊은 선반 ledge · 독립 계기 덮개 hood → 받침과 말아 넣은 아치 shoe · 도어 캡과 안쪽 리턴 fold | 앞 기둥 하단과 뒷바퀴 고무까지 1911mm인 폭이 문제였다. 양쪽 연결 후 기둥이 시야를 덜 가리고 별도 받침이 보이는 **shoe** 채택. 네 조절 다이얼은 외형 전용 |

- [GT2](data/av/70a/gt2/interior/visor/fit.json)의 차체 폭 1879.66mm, 지붕 1297.00mm. [GT3](data/av/70a/gt3/fitment/shoe/fit.json)의 전장 4571.99mm, 차체 폭 1900.02mm, 지붕 1321.97mm이며 윙 끝판까지 1424.70mm다. 각 차의 눈에서 가장 가까운 면은 149.5mm. 양쪽 전타 9위치와 뒤 차축, 상하 ±40mm를 합친 차별 60조건 간섭 0, 경사 3곳 접지 12점 모두 1mm 미만이다. GT3의 최종 [날개 회전](data/av/70a/gt3/fitment/shoe/motion.json)도 33위치 모두 간섭 0이다.
- [GT2 압축본과 이전 차체](data/av/70a/gt2/final/comparison.json), [GT3](data/av/70a/gt3/final/comparison.json)의 제동·추적 전후와 역순을 두 Chrome 경로에서 확인했다. 각 376틱의 위치·차속·변속 동일. [GT2 운전석](data/av/70a/gt2/final/live/driver.jpg)과 [GT3 심야 조향](data/av/70a/gt3/final/live/steer.jpg)에서 고정 시점으로 실제 회전수를 가운데에, 속도·기어 숫자를 오른쪽에 둔다. 핸들 회전과 계기값은 스냅샷에 대조했다. 세로 송풍구와 가로 대시보드, 단일 고정익과 복엽 윙 사이의 구분을 유지했다.
- 구현·후미·회전 수정에서 U1의 팔·몸통 간격처럼 양쪽 끝판을 펜더와 분리해 윤곽 동등, U0과 비교해 날개 아래 두 제동점이 상대나 문구와 겹치지 않아 우선순위 우세. F6의 뒤 창과 등화, F2의 트렁크 아래 제동점처럼 중앙 하단에 폭·제동 단서가 따로 남아 동등이다. 실내·아치 수정과 최종 압축본은 U7 얼굴과 머리카락처럼 회전수와 핸들 위쪽을 분리해 동등, U0의 주체 겹침 대비 앞 기둥이 왼쪽에 머물고 중앙 진로를 비워 우세다. F3의 밝은 하늘 아래 진행 방향과 F2의 좌우 광원 속 정지등에 대응해 두 축 동등. 78도 광각과 전타에서도 확인했다. 각 표는 후보 픽셀 해시와 익명 양방향 순서를 보관하며 외부 그림은 담지 않는다.

## 판독·복구

- `absence`는 개발 사진에서 GT2 2/10, GT3 5/10이며 추적은 모두 0/4였다. 날개를 지붕이나 유리로 오인한다. [기준](../dev/av/identity/foils.json)은 위 공식 측면과 후면에 맞춰 높은 독립 날개가 있는지, 기본 지붕과 같은 높이인지 약 100mm 위인지, 평면 수와 가로등화 연결을 구분한다. 개별 차 사진의 픽셀을 정답으로 등록하지 않는다. ID.R와 919의 단일 상부 익형은 보수적 경쟁 가설이며 해당 단계에서 다시 대조한다.
- [개발 사진과 이전 5대](data/av/70a/gt2/aero/comparison.json)에서 중앙·끝 높이차와 날개 두께를 쓰는 apex, 빈 공간과 후미 중앙 국소대비를 쓰는 daylight 모두 70/70, 가림과 윤곽 각각 14/14다. 역순 동일. [GT3](data/av/70a/gt3/aero/comparison.json) 심야 두 번째 장면의 2순위 GT2와 최소 거리 차 0.69 대 2.76으로 daylight 고정. U1·0 대비 피사체 경계 동등, 계측 띠를 주체 밖 왼쪽 아래에 두어 중앙 정보 순서 우세. F6·2 대비 좌우 등화 연결 및 배경과 주체 분리는 동등이다.
- 24d8924의 새 표본으로 [GT2](data/av/70a/gt2/blind/verdict.json)와 [GT3](data/av/70a/gt3/blind/verdict.json)는 각각 **911 계열 10/10 · 세부 모델 10/10 · 추적 4/4**, 가림과 검은 윤곽 각각 2/2. 양쪽 앞·뒤·옆 각 2개, 낮·심야 각각 2개다. 각 장 3000~3017ms. 자동 검색이며 독립 자유 응답과 사람 평가는 미측정이다.
- [이전 기록 대조](data/av/70a/wing/retention.json)는 23fa55b의 세 코스와 두 대에서 원래 고스트를 이전 키로 개인 기록에 묶어 다시 읽은 뒤 바이트까지 대조했다. 구간표는 합성 입력이다. 차종과 물리·사양을 바꾼 18조건에서 두 형식 모두 거부했다. [제동과 복귀](data/av/70a/wing/gpu/gt3/info.json)는 108km/h에서 앞차만, 다음은 뒤차만 제동한다. 두 렌더러·두 역할의 320위치에서 55km/h 위 제동등에만 0.25초에 −0.52rad, 해제 뒤 1/3초에 복귀했다. 시각 제어 가설이며 공력·기록 계산은 고정이다. 다른 차 파일·잘림·정상 재시도·늦은 응답을 차례로 주입해 원래 모델 재노출, 숨긴 서킷 번호판과 7개 재질·압축 맵 2개·분리된 제동등의 반환까지 확인했다.

## 두 후방 엔진과 대체음

[점화 순서](https://porschecarshistory.com/wp-content/old/lib/magazines/911PW/2016/01.pdf#page=83)는 1·6·2·4·3·5로 좌우 3기통이 120도마다 교대한다. [GT2의 대형 터빈과 티타늄 배기](https://newsroom.porsche.com/en/products/porsche-911-gt2-rs-world-premiere-festival-of-speed-2017-goodwood-13892.html), [GT3의 6개 개별 스로틀과 공명 밸브 두 개](https://download.newsroom.porsche.com/dam/jcr%3A1d390f77-93c3-49c0-89c7-634f5f02b26a/S22_3515_en.pdf#page=1)를 기준으로 삼았다. 두 차의 부하와 회전수는 원래 스냅샷에서 읽는다. 엔진과 좌우 배기구 중점을 각각 차축 중앙에서 뒤로 GT2 1.57·2.26m, GT3 1.55·2.27m에 둔다. 좌우 출구 사이의 간격은 한 음원으로 근사했다. 공명 주파수·흡기 전환·압력은 합성 가설이며 실차 녹음은 넣지 않았다.

각 안을 960틱 주행과 4000rpm 고정, 4초 구동·2초 타력·2초 재가속에서 독립 제작했다. 48kHz 스테레오 3초 두 쌍을 각각 −23 LUFS로 맞춰 새 이름과 양방향 순서로 들었다. 아래 순서는 첫 번째로 적은 안이 변속·페달 표에서 놓인 위치다. 역순에서는 X와 Y를 교환한다. [GT2](data/av/70a/audio/gt2)와 [GT3](data/av/70a/audio/gt3)의 단계별 comparison.json, measure.json, [기통별 출력](data/av/70a/audio/gt2/orders.json)을 함께 읽는다.

| 단계 | 독립 제작안 | GT2·GT3 | 선택과 남은 문제 |
| --- | --- | --- | --- |
| banks | 회전에 따른 배음 · 양쪽 관의 반사 | YY·XX | 반사안의 변속 직후 감쇠가 더 분명했다. 배음안은 일정 부하에서 주기 반복이 강하다. |
| headers | 기통별 흡기·압력 · 길이가 다른 관의 왕복 지연 | YY·YX | 흡기·압력안은 페달을 놓은 직후 터빈 잔향과 흡기를 나눴다. 왕복 지연은 고회전에서 둘의 질감이 가까웠다. 첫 S는 GT2 6/10·1/4, GT3 0/10·0/4로 둘 다 미달했다. |
| resonators | 흡기 길이 · 양쪽 배기 합류 | YX·YX | 흡기를 바꾸면 GT2 압력 회복과 GT3 고회전 상단이 갈렸다. 합류부는 재가속이 묻혔다. 여전히 GT2의 운전석 고역이 크고 GT3 추적에서 흡기가 약했다. |
| horns | 차체 전달과 두 단계의 흡기 전환 · 좌우 공기 기둥 | YX·XX | 첫 안의 GT3는 회전수를 맞춰도 세 번째부터 다섯 번째 배음이 남았다. 공기 기둥은 같은 속도에서 두 차가 비슷하게 울렸다. GT2는 저부하의 고역이 너무 줄었다. |
| silencers | 얇은 금속관과 터빈 관성 · 가변 베인 기류 | YX·해당 없음 | GT2에만 적용했다. 금속관은 변속 중 터빈이 감속하는 동안 기계음이 남는다. 베인은 타력 때도 바람이 커졌다. |
| pressure | 연소별 압력 변화 · 외판의 비선형 응답 | YX·YX | 연소별 변동을 골랐다. 외판은 일정 부하에서 잡음이 회전음과 별개로 지속됐다. 주기와 압력 변화는 음원에만 적용한다. |
| rescue | 여섯 점화의 합성 · 대역별 포락선 | XY·XY | 차단 시 전자의 구동·타력 RMS 차가 12.50·12.85dB로 후자의 5.89·5.94dB보다 크고 두 차의 배음 분포 차이가 남는다. |
| finalsound | 1.97.0 · 최종 장착 | YX·XX | 이전 공용 순환음에서 분리한 [터빈 감속](data/av/70a/audio/gt2/finalsound/fitted/gt2-pedal.wav)과 [재가속 흡기](data/av/70a/audio/gt3/finalsound/fitted/gt3-pedal.wav)를 채택했다. 일정 회전 구동·타력의 차는 4.70·4.68dB다. |

각 단계와 다음 검색안은 같은 틱의 현재 장착 화면을 U0·1 및 F3·6의 실제 장면 옆에서 양방향으로 보았다. U0의 겹친 두 주자와 U1의 옆얼굴처럼 주체 윤곽은 동등하고 변속·부하 표시는 날개와 후미등 밖으로 떨어져 정보 분리 우세다. F3의 창 너머 진로와 F6의 좌우 후미등에 대응해 노면 중앙 여백과 차폭 단서 동등이다. 주행 중 복구 화면에서도 두 차와 계기 사이가 열렸다. 이 비교는 정지 화면의 가림·위계에 한정한다.

## 음향 판독과 검산

- [공개 제원 기반 18종](../dev/av/timbre/standards.json)에 개별 스로틀과 공통 흡기를 구분했다. 판정기는 입력 이름·현재 조건·계측 없이 익명 음원과 가능한 전체 회전 경로로 기본 점화와 반차수, 두 배·홀수 배음, 방향·감쇠·공기 소리, 터빈의 비동기 협대역 성분을 추정한다. 독립 녹음과의 동일성이나 인간의 자유 응답은 미측정이다.
- [흡기 비교](data/av/70a/audio/gt3/width/timbre.json)는 점화 3~5배 성분의 상대 크기와 4~5배의 두 번째 성분 대비 기울기를 비교했다. 둘 다 첫 수정 후 GT2 7/10·1/4로 미달했다. 두 단계 흡기 전환 후 [재검사](data/av/70a/audio/gt3/pulse/timbre.json)에서 첫 방식 GT3 10/10·3/4, 두 번째 6/10·3/4. GT2는 금속관을 넣은 뒤에도 [두 방식](data/av/70a/audio/gt2/tubes/timbre.json) 모두 10/10·2/4에 그쳤다. 페달을 일정하게 유지한 구간도 회전수가 같으면 감속으로 간주했다.
- [부하 전환 판독](data/av/70a/audio/gt2/veins/timbre.json)은 42~1380Hz와 1400~7300Hz 각각의 중간 0.48초가 양쪽보다 3dB 넘게 낮을 때만 일정 회전 타력으로 채점한다. 두 방식 모두 두 차 10/10·3/4, [이전 126건](data/av/70a/audio/gt2/veins/recall.json)에서 5대 모두 통과했다. 터빈 고역이 방출 중 남으므로 낮은 쪽을 고정했다. 연소별 압력 수정 후에도 개발 표본은 두 대 10/10·3/4였다.
- 코드와 판정기 `1bd96d3`을 고정하고 기존·개발 자료를 제외해 다시 뽑았다. [GT2](data/av/70a/audio/gt2/ear/results.json) **9/10·3/4**, [GT3](data/av/70a/audio/gt3/ear/results.json) **10/10·3/4**. 각 5조건 두 번씩과 근접 4건, 동일 조건의 음높이 전용 14건을 역순으로도 채점했다. 대조군 정답과 전동 오인 0. GT2의 오른쪽 통과는 타르가, 양쪽 모두 2130~2670rpm 근접은 수평대향 4기통 랠리차로 오인했다. 저회전에서 서로 다른 기통 수와 회전 경로의 점화 주파수가 겹친다. 76A에서 새 입력으로 다시 확인한다. [GT2](data/av/70a/audio/gt2/ear/levels.json)·[GT3](data/av/70a/audio/gt3/ear/levels.json) 각각 −23.0003 LUFS, 4배 재표집 피크 최대 0.32060·0.39419, 50ms별 RMS와 피크를 기록했다.
- [4000rpm](data/av/70a/audio/rpm/4000/levels.json)과 [7000rpm](data/av/70a/audio/rpm/7000/levels.json)에 같은 변속과 재가속을 넣었다. 두 차 모두 199.33~200.33Hz와 349.67~350.00Hz였다. 네 배 성분은 같은 구간의 기본 점화 대비 GT3가 각각 18.81~19.75dB, 25.04~25.20dB 강했다. 변속 직후 GT2만 과급이 풀렸다. GT3는 전 구간 과급·방출 0이다.
- [Chrome 실제 경기](data/av/70a/audio/duet) 두 렌더러에서 역할을 바꿔 96틱씩 대조했다. 요청 차단·재시도·내 차 오류·복구 중 음원 수는 두 차 합계 8→2→5→2. 일시정지·복귀·상대 제거와 재등장·종료를 검사했다. [오프라인 재시도](data/av/70a/audio/recover.json)는 두 채널의 초기·복구 RMS 오차 0.00001 미만, 종료 0이다. 다른 렌더의 대체음은 [GT2](data/av/70a/audio/gt2/rounding.json)·[GT3](data/av/70a/audio/gt3/rounding.json) 전체 8초의 최대 절댓값 차가 1.50×10⁻⁷ 이내였고 보관한 16비트 WAV는 한 단계 이내였다. 각 해시를 따로 보관했다.

## 재현

[69B의 준비](av-lance.md)와 [두 차의 원본](../assets/source/cars)을 사용한다. Blender 제작은 [GT2](../tools/av/gt2) visor와 [GT3](../tools/av/gt3) shoe다. 보관 자료는 다음 순서로 다시 읽는다.

```sh
avpython -B dev/av/cars/audit.py docs/data/av/70a/gt2
avpython -B dev/av/cars/audit.py docs/data/av/70a/gt3
python3 dev/av/cars/wing.py docs/data/av/70a/wing
node --import tsx dev/av/cars/retention.ts 23fa55b gt2 gt3
avpython -B dev/av/six/manthey.py
```

외형 227·262개, 날개 37개, 음향 454개와 관련 테스트 18파일 114건을 확인했다. 새 수집은 비어 있는 폴더 D에서 [69C 절차](av-thunder.md)를 따르고 V는 `--daylight`를 쓴다. S는 `node --import tsx dev/av/timbre/render.ts "$D/$car" --car="$car"` 뒤 `avpython -B dev/av/timbre/lock.py "$D/$car" --car="$car" --throats --cadence`에 이전 표본과 개발 폴더 경로를 붙인다. 70A는 직선 서킷에서 산길 잔향을 끈다. 1.97.0의 base 자료를 D에 준비하고 `node --import tsx dev/av/four/crank.ts "$D" --manthey`, `avpython -B dev/av/six/rpm.py "$D/rpm"`을 쓴다. `node --import tsx dev/av/six/pair.ts "$D/audio" --manthey`는 역할 교환과 복구다.

1.98.0 타입·변경부 린트·Vite 빌드와 동봉 매체 대조를 통과했다. 경계 검사에서 배포 폴더 39.71MiB가 20MiB를 넘은 항목만 실패했다. 77의 초기 로딩·패키지 판정에 남긴다. 외부 배포는 하지 않았다.
