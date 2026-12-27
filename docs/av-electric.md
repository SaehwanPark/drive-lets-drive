# ID.R 북쪽 사양 · Phase 70B

> **이력 전용 · 비교 범위 정정 (2026-12-27)**: 이 문서의 우마무스메 비교는 드라이빙 게임과 무관한 기준 혼입으로 기각됐다. 현재 제작·검수의 요구나 참조자료가 아니다. 당시 기능·기록·재현 자료는 보존한다. [현행 드라이빙 참조 범위](av-direction.md#visual)만 적용한다.

[1.84.1 원본](av-baseline.md)과 [직전 1.98.0](av-manthey.md) `3f072ed`를 보존한다. [기존 주행](legends-electric.md)의 물리 4·사양 1, 두 축 500kW, 단일 감속과 회생 입력 320kW, 게임 세션 165kWh, DRS 상태를 읽는다. 모델과 소리에서 동력과 저장 값을 바꾸지 않는다.

## 두 가정과 확인 순서

- [2019년 기술 자료](https://cdn.uc.assets.prezly.com/70a897bb-dc5d-40cd-ad65-3f1aa4ff8b8e/-/inline/no/20190424_IDR_Booklet_Weltpremiere_en.pdf#page=18)와 [기록 당일](https://www.volkswagen-newsroom.com/en/press-releases/605336-minutes-volkswagen-idr-sets-new-electric-record-on-the-nuerburgring-5045)의 파란 사양, [가변 날개](https://www.volkswagen-newsroom.com/en/press-releases/volkswagen-id-r-uses-formula-1-technology-for-optimal-aerodynamics-4849)를 대조한다. 5219×2350×979mm, 축거 2850mm, 타이어 330/40 R18. 자료의 윤거 1600mm와 게임 1932mm가 다르다. 접지 좌표·반지름 360mm를 고정하고 시각 폭 210mm를 330mm로 바꾼다. 외부 로고·리버리·메시·소리를 가져오지 않는다.
- 외형은 좁고 둥근 캐노피와 휠 포드 높이 차가 지배하는 안, 앞쪽 음각과 날개 아래의 열린 공간이 지배하는 안을 별도로 제작한다. 시점과 조명·조향을 맞추고 정면 광선·앞바퀴 덮개·측면 유리·뒤 터널·날개 개폐·시야에서 919와 구분한다.
- 음향은 모터 회전 차수 중심과 회생·타이어·바람 대비 중심을 따로 제작한다. 좌우·앞뒤 추월을 양쪽 역할에서 재생하고 정차·하중 전환과 복귀, 매 틱 에너지 수지를 비교한다. 전기차는 회전하는 구간만 익명화한다. 18종 검색은 [공통 V·S 기준](av-direction.md#identity)을 따른다. 정답을 열기 전에 개발·검증 표본과 판정기를 분리하고 고정한다.

## 1.99.0 · 차체와 주행

[첫 시험](https://www.volkswagen-newsroom.com/en/press-releases/volkswagen-id-r-completes-its-first-test-on-the-nordschleife-4893), [상부와 노면](https://www.volkswagen-newsroom.com/en/press-releases/volkswagen-idr-on-the-nordschleife-high-tech-meets-tradition-5024), [풍동의 뒷면](https://www.topgear.com/car-news/motorsport/nurburgring-spec-volkswagen-id-r)을 대조했다. [Blender 제작](../tools/av/idr/model.py)에서 페인트의 가는 돌출선이 휠 포드를 따라 끊기고 앞쪽과 날개 아래로 노면이 보인다. 무광 카본, 측면의 오목한 광택, 분리된 흰 발광부와 짙은 파랑으로 구분한다. 실차 내부 구조와 도장 두께는 추정이다.

표의 X/Y는 첫 안이 무기명 비교에서 나타난 위치다. 각 행에서 순서를 뒤집어 같은 결론을 얻었다. 보류 화면도 같은 [기록 폴더](data/av/70b) 아래에 있다.

| 결정과 기록 | 첫 안 · 둘째 안 | 첫 안 위치 | 선정 근거와 반례 |
| --- | --- | --- | --- |
| [설계](data/av/70b/design/comparison.json) | keel · channel | XXYXYX | 둥근 중앙부에서 앞 광선이 직선으로 읽혀 포드 안쪽으로 굽은 광선과 열린 하단의 channel 채택 |
| [구현](data/av/70b/build/comparison.json) | arches · ribs | XYXXYY, 보류 XYYXY | 연속 C자, 좌우 각 두 광학 셀과 위에서 거는 날개 지지대가 끊긴 핀보다 읽기 좋았다. 범프 40mm에 각 16·12개 간섭이 있고 arches의 반전 면과 높은 기둥도 보여 둘 다 반려 |
| [포드 수정](data/av/70b/crown/comparison.json) | spline · wrap | XYXXXX, 보류 YXYXY | 직선판의 꺾임보다 상부를 넓게 유지하는 곡면의 하이라이트와 안쪽 라이너가 우세. 이음매 UV를 단면 순서로 분리했다. 운전석 하단에서 도로가 비쳐 다시 수정 |
| [실내 수정](data/av/70b/sight/comparison.json) | pan · sill | YX | 별도 턱으로 막으면 조향 때 바깥에 틈이 남는다. 운전자용 앞판과 와이퍼로 차폐한 pan 채택 |
| [통합](data/av/70b/final/comparison.json) | 1.98.0 · 1.99.0 | YYXXXY | 얇은 중심 날, 넓은 양쪽 어깨, 날개 두 단과 포드 사이의 음영이 추적과 제동에서도 분리된다. 기존 공용 차체는 어깨가 한 덩어리로 보인다 |

[계약과 해시](data/av/70b/model.json) · 길이 5219, 폭 2350, 높이 978.9mm. 322노드, 212212삼각형, 압축 1631484바이트. 눈과 근접 부품 사이 약 144mm. [앞축 범프](data/av/70b/seal/spline/fit.json)에서 가장 좁은 40mm 압축과 좌우 17.5°·35° 조향 8점의 접촉이 없다. [외피 해시](data/av/70b/hull.json)로 실내 수정 뒤 그대로인 부분을 확인했다. 가변 날개 회전 범위 33단의 간섭 검사를 재사용했다. [실제 개폐](data/av/70b/wing/angles.json)는 864틱 245.50km/h −0.035rad에서 제동 866틱 −0.37rad로 바뀐다. 국소 [경사](data/av/70b/wheels/slopes.json) 3075에서 네 패치의 높이 오차는 표시 정밀도에서 0mm, 단일 평면은 −0.227~−0.251mm였다.

[이전](data/av/70b/final/legacy/road.jpg)과 [장착](data/av/70b/final/live/road.jpg)은 같은 376틱이다. [손상 모델](data/av/70b/wheels/lostfalse.jpg)에서 대체 운전석으로 주행한 뒤 342틱을 그대로 두고 모델과 조향을 되찾았다. [복구 후](data/av/70b/wheels/restoredfalse.jpg) 제동등과 네 접점을 확인했다. [세 코스](data/av/70b/retention.json)의 참조, 합성 분할 기록과 실제 고스트는 전 버전과 호환되고 다른 차·사양·물리 키를 거부한다.

## 두 전동기와 통과음

[저장 입력](../dev/av/electric/trace.ts)은 직선, 시드 731, Sport, 120Hz, 처음 정차부터 부분·전부하, 타력, 회생과 재정차까지 16초다. [직전 Chrome](data/av/70b/audio/chrome.json.gz)과 장착 뒤 1920행 20열이 일치한다. [Node 기준](data/av/70b/audio/energy.json.gz)과는 회생·마찰 제동력만 각각 최대 1.82·3.64×10⁻¹²N 차이다. 최고 233.33km/h, 500kW, 완전 개방 369틱, 회수 0.287820kWh, 잔량 164.302026kWh. 출력·회생의 배타성, 에너지와 두 제동력의 합, 플랩 각을 확인했다.

- [설계](data/av/70b/audio/principle/levels.json) · field와 wake 순, 역순. 2.65초와 8.05초부터 각각 3초, −23 LUFS. 높은 차수가 앞서는 field는 가속 후반에 사이렌처럼 이어진다. 타이어와 바람이 속도를 이어 주고 감속 때 음정이 남는 wake를 채택했다.
- [구현](data/av/70b/audio/instrument/levels.json) · resonance와 winding 순, 역순. 대역 공명은 빠르게 회전할 때 짧게 떨려 탈락했다. [연속 발진과 노이즈](../src/audio/motor/electric.ts)는 회전 4·8차, 회생 6차, 인버터와 DRS 풍압을 분리했다. 차수는 제작 가설이다. 제작사 실측 음색의 재현 여부는 미측정이다.
- [수정](data/av/70b/audio/detail/levels.json) · slots와 aperture 순, 역순. 주파수별로 자르면 제동에서 얇아진다. 앞 회생음이 열리면서 뒤쪽 차폐가 풀리는 aperture는 제동음과 하강하는 회전이 동시에 들린다.
- [기존](data/av/70b/audio/base-drive.ogg)과 [장착](data/av/70b/audio/fitted-drive.ogg) · [왼쪽 뒤에서 앞](data/av/70b/audio/fitted-left.ogg)과 [오른쪽 앞에서 뒤](data/av/70b/audio/fitted-right.ogg). 점화 0Hz인 상대는 이전 양쪽 무음이었다. [모터 위치](data/av/70b/audio/fitted/positions.json)에서 5·6·7초의 좌우는 ±3m, 나란한 순간 앞 −1.385m, 뒤 +1.465m다. 5.78~6.22초에 가까운 채널이 각각 18.66·17.98dB 크다. 정차 구간에 연소음이 없다. 왼쪽 차량 정보를 11~11.75초 끊자 11.58초부터 무음, 12.3초에 RMS 0.00380으로 돌아왔다. [원본 해시와 50ms RMS·피크](data/av/70b/audio/mix.json)는 인코딩 전 스테레오다. 카메라 진동에 따른 청점 변화는 생략했다. 전용 기준이 없는 청자는 공통 추적 위치를 쓴다.

## 외형과 음향을 따로 판정

[첫 V](data/av/70b/hold1/blind/verdict.json)는 2/10이다. 옆모습은 맞았지만 사선 4개는 불명, 추적 4개는 919였다. 게임 윤거와 독립 기준 치수의 차이, 낮은 지붕을 가리는 날개가 원인 후보였다. [투영 수정](data/av/70b/contrast/comparison.json)에서 foreshorten과 spanwise의 순서는 YYXX와 역순이다. 탈락한 여덟 장면은 둘 다 복원했다. 기존 919의 반례를 후자는 불명으로 두었다. 전자는 날개 아래 높이와 차폭, 사선의 축간 투영과 양쪽 바퀴 위치를 함께 맞춰 919로 판정했다. 9.90 대 10.71로 근소해 극단적인 원근에서 오인할 수 있다.

[새 V](data/av/70b/blind/verdict.json)는 10/10, 추적 4/4, 앞·뒤·옆 각 2/2, 옆 윤곽과 부품 가림 각각 2/2였다. 차명·도색과 HUD를 빼고 [제시 기록](data/av/70b/blind/show.json)의 3.000~3.017초만 사용했다. 가장 가까운 오답 919보다 가로로 넓고 캐노피가 낮다. 스튜디오 영상은 1440×900에서 차체 주변을 잘랐다.

음향 개발 대조는 기존 919와 ID.R의 3·8초부터 3초씩이다. 회전 차수만 쓰면 919도 전기로 오인하고, 인버터 대역만 쓰면 ID.R 하나가 불명이다. 회전 피크의 연결은 회생에서 끊겼다. [저역 분포와 중역의 대비](data/av/70b/audio/contrast/floor.json)는 타이어가 깔리는 저역과 상부 회전음의 차이로 전기·연소를 분리했다. 기존 919 두 개의 연소 차종은 fr_grand로 오인했다. 70D에서 해당 차의 V4를 별도로 판정한다.

[새 S](data/av/70b/audio/ear/results.json)는 [저속·부분·전부하·타력/재가속·통과](../dev/av/electric/sweeps.json) 10/10, 같은 전동 계열 4/4, 피치만 바꾼 대조 0건, 전동·연소 오인 0건이다. 순수 전기차가 한 대여서 근접 조건은 세 부하와 회생을 썼다. 다른 전기차 간 식별은 미측정이다. 외형·소리 모두 독립 제원에서 만든 18종과 잠근 검색의 자동 결과다. 자유 응답과 사람 선호는 미측정이다.

## 장면 대조와 재현 범위

[공식 정지 화면 번호와 URL](../dev/av/references.json)은 0부터 센다. PC 소개 축소본 600×338의 우마무스메 U0 접전·U1 측면·U7 인물·U8 훈련, FH6 F2 야간 도심·F3 숲·F5 야간 측후면·F6 밝은 후면을 비교표의 refs로 대응했다. 주행 HUD와 외부 작품의 재생 시간은 평가에서 뺐다. 아래는 AI의 화면 판단이다.

| 단계 | 우마무스메에 대응한 두 축 | FH6에 대응한 두 축 |
| --- | --- | --- |
| 설계·음향 방향 | U7·1의 얼굴과 어깨처럼 윗부분 중심과 양쪽 경계 분리 동등. U0의 주체 사이 중첩과 비교해 날개 위 진로와 아래 포드의 시선 순서 우세 | F6 후면의 두 끝점과 F3 중앙 주행선 분리 동등 |
| 구현·수정 | U1·8처럼 곡면 반사에서도 앞끝 위치 동등. U0의 교차 영역에 비해 조향 때 1/3·2/3 지점의 휠 덮개와 실내 하단 경계가 연속해 주체 분리 우세. 처음의 바닥 틈은 탈락 | F5·2의 어두운 차체 안에서 제동점과 차폭, F3에서 앞 유리 너머 소실점 가독성 동등 |
| 식별 도구·통합 | U1의 작은 윤곽과 같이 무채색 부품 가림에서도 주체 경계 동등. U0의 겹치는 정보에 비해 중앙 하단 날개와 양끝 제동점의 읽는 순서 우세 | F6과 후미의 층 분리, F3·2와 어두운 노면에서 중앙 진로 대비 동등 |

구동과 제동의 화면 단서는 [열림](data/av/70b/wing/open.jpg)과 [닫힘](data/av/70b/wing/closed.jpg), 음향은 별도 직선의 8.5초 페달 해제 이후다. 외부 정지 화면으로 시간·음질의 우열을 추론하지 않았다.

- 기본 WebGPU, 1440×900, DPR 1, quality, 48kHz 스테레오. [장착 기록](data/av/70b/hashes.json)과 [음향 기록](data/av/70b/audio/hashes.json)을 먼저 사용한다. 새 재현이 필요할 때만 이 버전의 [주행 도구](../dev/av/cars/run.ts), [손상과 복구](../dev/av/cars/grid.ts), [가변 날개](../dev/av/electric/drs.ts)를 사용한다.
- 음향은 기존 3f072ed에 같은 직선 입력을 적용해 보관한 두 기준 파일을 별도 폴더에 복사한다. `node --import tsx dev/av/electric/sample.ts <폴더> fitted`가 Chrome의 전후 행을 대조하고 원본 PCM을 남긴다. [음량과 판정](../dev/av/timbre/lock.py)은 `--car=idr`, [외형 판정](../dev/av/identity/judge.py)은 `--foreshorten`이다. 개발 자료와 실패 표본은 정답 공개 이후의 새 판정에서 제외한다.
