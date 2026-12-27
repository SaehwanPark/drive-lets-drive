# 74B · 스쿨킬강과 운전 연습장

> **역사 기록 전용:** 당시의 참조·판정·재현 절차이며 [현행 드라이빙 참조 범위](av-direction.md#visual)의 입력·기준이 아니다. 우마무스메와 비운전 게임 인용 및 옛 `dev/av/references.json`은 현행의 필수·선택·간접 참조에서 전면 배제한다.

[판정 항목](av-slices.md#s74b) · [기존 수면 경계](art-waterfront.md) · [연습과 기능 시험](driving-center.md) · [거리와 첫 운송](av-curb.md)

## 같은 위치에서 비교할 두 가정

도심의 평면 도로, 진입로와 강의 실제 절단선, 연습장의 표식과 콘 접촉체를 보존한다. 강 북쪽 멀리 있는 철교와 차가 통과하는 구간을 구분한다. 도로를 새로 파거나 높이지 않고 아치 스트리트의 양쪽 석벽 위와 I-676 합류 뒤에 상부 강재를 얹어 차가 그 아래를 지나게 한다. 필라델피아를 바탕으로 만든 게임의 교량이다. 연습장에서는 자유 주행, 제동과 다음 관문, 재시작을 구분한다.

- A는 열린 하늘과 가려진 공간의 차이에 집중한다. 교량 안쪽의 그늘과 짧은 반사음, 연습장 바닥과 먼 경계의 밝기 차로 거리와 진입 방향이 읽혀야 한다.
- B는 주행 목표가 일정한 간격으로 나타나는 데 집중한다. 강재 연결부와 물에 맺히는 빛, 반사띠·표식·관문 소리가 다음 움직임을 알려야 한다. 기둥이 합류부로 나가거나 소리가 정지보다 앞서 성공을 알리면 제외한다.
- Chrome 기본 WebGPU 1440×900 DPR 1 quality, 48kHz 스테레오. 같은 입력과 시점의 익명 쌍을 순서도 바꿔 U의 주체·다음 동작 구분, F의 원근과 경계 반사에 대조한다. 동률은 진입과 탈출 때 가림이 적은 쪽으로 가른다. 진행·정산은 74A 증거를 이어 쓰고 새로 바뀐 정보와 복구만 확인한다.

## 1.112.0 · 통과

제작 중간본 `f6923f01`과 게임 소스 `dd13b3c1`. [Blender 5.3.1 원본](../assets/source/venues/river.blend)과 [모듈 12개](../assets/source/venues/river.json), [제작 절차](../tools/av/venues/river.py)를 보관했다. [비교 순서](data/av/74b/comparison.json)의 xy는 첫 판의 X와 Y가 가리킨 원본 순번이고 yx는 역순이다. [원본 해시](data/av/74b/sources.json)와 [시점·관문 좌표](data/av/74b/evidence.json.gz)는 축소본과 구분한다.

### 화면과 거리감

- **설계** · [기존](data/av/74b/old-under.jpg)에서 [가로보](data/av/74b/shade-under.jpg)와 [세로선](data/av/74b/stripe-under.jpg)을 비교했다. 첫 배치 순서로 X/X/Y/X/Y. 그림자 간격으로 다음 위치가 보이는 가로보와 밤의 열린 출구가 좋았다. 연습장의 어두운 경로와 반사띠는 효과가 달랐으나 두 안 모두 [기존 제동 구역](data/av/74b/old-box.jpg) 너머가 비었다. 거리의 기준이 될 수관과 실제 높이의 시설을 담장 밖에 추가했다.
- **구현** · X/X/Y/X/Y/X. [붉은 아치](data/av/74b/bow-under.jpg)는 입구와 밤에 잘 보이나 수직선이 옆 차로의 시야를 자주 가른다. [리벳 가새](data/av/74b/canopy-under.jpg)는 노면에 드리운 빛과 차창을 지나는 보, [건너편 반사](data/av/74b/canopy-shore-walk.jpg)가 이어진다. [두 줄 반사띠](data/av/74b/canopy-weave-walk.jpg)는 고무 받침과 콘 끝을 나눠 준다. canopy를 선택했다.
- **수정** · Y/Y/X/X/X. [푸른 조명](data/av/74b/opal-under-walk-dark.jpg)은 강재 접합부의 명암을 잃었다. [전구색 등](data/av/74b/arc-under-walk-dark.jpg)과 [차도](data/av/74b/arc-east-dark.jpg)의 색을 나눴다. [야간 수면](data/av/74b/whole-shore-walk-dark.jpg)은 등과 가새를 물결에 따라 끊어 비춘다. [상류 철교](data/av/74b/whole-distant-walk-dark.jpg)는 원경이다. 연습장 외곽의 연무를 걷고 기존 표식의 종류를 명시해 경계가 꺾이는 곳도 이어 그렸다. [제동](data/av/74b/arc-box.jpg) → [슬라럼](data/av/74b/arc-weave.jpg) → [다음 관문](data/av/74b/arc-gate.jpg)에서 황색 정지 구역과 흰 가장자리·유도선이 구별된다.
- **통합** · Y/X/Y. [합류](data/av/74b/whole-join.jpg)와 [야간 출구](data/av/74b/whole-exit-dark.jpg)는 신호 아래와 석벽 위로 구조가 갈라진다. 파일을 자른 [합류](data/av/74b/broken-join.jpg)에서도 기본 골조가 남았다. [정차](data/av/74b/whole-release.jpg)는 [기본 콘](data/av/74b/broken-release.jpg)과 같은 위치다. 3인칭에서 비슷해 [발밑](data/av/74b/whole-release-walk.jpg) 마감으로 구분했다.

[대조 장면](../dev/av/references.json) U0·1의 전경과 이동 방향, U7·8의 밝은 대상과 배경 분리를 각 행에서 F2의 밤과 F3·6의 빛이 바뀌는 차체에 맞댔다. AI가 본 최종 장면에서 주체 분리와 마감은 U에 밀리지 않았고 차에서 본 가로보와 옆 수면, 다음 관문까지 이어지는 거리 단서가 더 명료했다. F와 비교한 교량 안팎의 차선 대비와 차체 윤곽은 비슷했다. 연습장에 장식물을 두어 코스를 가리지 않았다. 이 범위의 화면 판단을 사람의 취향으로 일반화하지 않는다.

### 위치와 음향

시드 20261219 순정 Civic Comfort로 [아치 스트리트](data/av/74b/arch.json.gz)와 [합류로](data/av/74b/merge.json.gz) 각각 진입 앞에서 출발해 x=−666m까지 접촉 없이 지났다. 도로와 물리를 격리한 구간 입력이다. [강 건너와 상류](data/av/74b/bank.json.gz)는 개발용 도보 높이 1.72m다. 광원과 차창의 가로보, 수면, 반향은 [공통 지지점](../src/shared/river-span.ts)을 쓴다. 실제 석벽 양쪽의 겹침만 사용해 [진입로](data/av/74b/whole-ramp.jpg)를 비웠다.

| 구간 | 첫 지지점과 마지막 지지점 | 20Hz 음향 상태의 진입과 이탈 |
| --- | --- | --- |
| 아치 스트리트 8칸 | x −785.55~−694.45m, z −210±8.6m | 500·1256틱, x −784.96·−693.98m |
| I-676 3칸 | x −728.95~−694.45m, z −420±16.2m | 1058·1352틱, x −728.90·−694.01m |

[이전](data/av/74b/before.flac) · [X](data/av/74b/X.flac) · [Y](data/av/74b/Y.flac)는 48kHz 스테레오로 같은 차의 주행·노면·안내만 들었다. [신호와 채널 기록](data/av/74b/audio.json.gz)의 deck이 0.5를 지나는 첫 표본을 표에 썼다. 파일의 첫 12.1초는 직진, 12.1~20초는 합류, 이후는 [시험 입력](data/av/74b/yard.json.gz)의 제동과 슬라럼 발췌다. 음량을 맞춘 순·역순 청취에서 X의 짧은 금속 반사와 좌우 거리가 반복되는 Y의 긴 잔향보다 엔진 회전 변화를 잘 살렸다. 기둥 간격으로 변하는 세기와 가로보까지 왕복 약 39ms를 적용했다.

시험은 972틱의 제동 진입과 1422틱에 실제 정지를 인정한 뒤의 출발을 하강과 상승으로 구별했다. 1422·2256·2892틱의 다음 목표는 왼쪽·오른쪽·왼쪽이다. 같은 소리를 횟수로 구별하는 Y보다 X의 방향과 음높이가 먼저 들렸다. 자유 연습에는 시험음을 넣지 않았다.

### Phase 74 종합과 재현

[74A](av-curb.md)의 승객·점포·정차와 요금 147, 기둥의 복구 결과를 이어 썼다. 교량은 차에서 본 등과 도보 높이의 리벳·난간, 연습장은 54개 콘의 위치와 받침이 이어진다. Chrome에서 [자유 연습](data/av/74b/center-free.jpg)은 [재시작](data/av/74b/center-practice-reset.jpg) 뒤 0km/h로 돌아왔다. [기능 과속](data/av/74b/center-fault.jpg) 뒤 [재시작](data/av/74b/center-skills-reset.jpg)에서 100점과 첫 관문 100m가 복원됐다. [연습](data/av/74b/practice.json)과 [시험](data/av/74b/skills.json) 전후 연습 면허, 지갑 875, 호출 0과 전체 저장 문자열이 같다. 석벽 양쪽과 반향 경계 계약, 타입과 변경 파일 린트, 모델·이용 조건을 확인했다. 초기 로딩 중 기본 차체가 잠깐 보인다. 반사는 고정 구조의 근사이며 개별 리벳과 이동 차량을 물에 복제하지 않는다.

- 새 폴더에 arch, merge, bank, yard의 json.gz를 복사해 `node --import tsx dev/av/tide/run.ts <폴더> join,under,exit-dark,shore-walk-dark,box,gate whole`을 쓴다. 손상안은 broken이다. 소리는 `dev/av/tide/listen.ts`, 실제 메뉴의 두 재시작은 `dev/av/tide/center.ts`에 폴더를 준다.
- Blender의 `tools/av/venues/export.py -- river <원본> <출력> canopy`와 `pnpm run assets:pack --only=public/av/venues/river.glb`로 제작했다. 두 번째 가정은 bow다.
