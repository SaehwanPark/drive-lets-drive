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
