# 74A · 필라델피아에서 처음 태우는 손님

> **역사 기록 전용:** 당시의 참조·판정·재현 절차이며 [현행 드라이빙 참조 범위](av-direction.md#visual)의 입력·기준이 아니다. 우마무스메와 비운전 게임 인용 및 옛 `dev/av/references.json`은 현행의 필수·선택·간접 참조에서 전면 배제한다.

[작업과 판정](av-slices.md#s74a) · [정차 인계](art-braking.md) · [선로와 신호](art-streets.md) · [창과 반사](art-depth.md)

## 설계 전 고정할 조건

기존 배차·승객 상태와 승차 구역, 교통 입력, 충돌체, 금액과 정산 시점을 보존한다. Chrome 기본 WebGPU 1440×900 DPR 1 quality와 48kHz 스테레오에서 같은 손님을 낮과 심야에 본다. 올드 시티의 낮은 상점가와 중심가의 긴 유리 입면을 구분한다. 목표는 이동 중 신호와 행인을 먼저 보고 접근할수록 정확한 출입구와 정차 지점을 읽는 것이다.

- A는 발밑에 집중한다. 보도 경계, 선로와 승객의 가방·자세, 차창 높이의 진열이 손님까지의 거리를 알려 줄 것이다. 도보 높이에 내려가도 떠 있거나 접히지 않아야 한다.
- B는 거리 단면을 따라간다. 문 뒤 조명과 가게 깊이, 반대편 차와 가까운 벽의 반향으로 블록마다 거리감을 구분한다. 새 빛과 소리가 신호·요금·승차 안내를 덮지 않아야 한다.
- 각 단계의 두 안에 같은 차와 시점을 적용한다. 후보와 출처를 가리고 순서를 바꿔, U의 주체·배경 구분과 시선 이동, F의 야간 가독성과 차와 건물 사이의 여백에 맞댄다. 동률은 교통 차량과 승객이 겹칠 때로 가른다. 첫 운송과 기둥 복구는 필요한 동작만 한 번 확인한다.

## 1.111.0 · 시청 북쪽 광장과 올드 시티

게임 소스 `cfaf495a`와 제작 중간본 `6fe14597`. [Blender 원본](../assets/source/venues/market.blend)에서 현관과 등, 계단, 꽃바구니, 주철 장식, 간판과 발광면, 가방을 분리했다. 이미 정해진 출입구·차양·벽의 법선에 맞춰 설치했다. 머리 위 돌출물은 통행 공간을 남기며 인도·문·차도 경계와 승객의 발은 기존 좌표를 따른다. 실재 점포나 행인의 복원이 아니다.

### 같은 호출의 화면

| 비교 | AI 판정 |
| --- | --- |
| [기존 낮](data/av/74a/old-near.jpg) · [기존 심야](data/av/74a/old-near-dark.jpg) → [낮](data/av/74a/amber-near.jpg) · [심야](data/av/74a/amber-near-dark.jpg) | 7998틱, 약 16m 앞 승차 위치. 28대가 있는 거리에서 초록 신호 (579, 436), 표식 (804, 514), 바닥 (733, 556), 오른쪽 손님과 간판이 갈라진다. 밤에도 손을 뻗은 방향을 읽는다. |
| [도보 높이](data/av/74a/stool-near-walk.jpg) · [현관](data/av/74a/gaslight-near-walk.jpg) · [밤](data/av/74a/amber-near-walk-dark.jpg) | 보도 소품은 손과 겹쳤다. 창 안을 넓힌 설계가 유리하다. 다만 셔터가 밤에 흰 면으로 남아 선반과 손잡이를 별도 깊이에 넣었다. |
| [기존 골목](data/av/74a/old-brick.jpg) · [판넬](data/av/74a/gallery-brick.jpg) · [주철](data/av/74a/amber-brick.jpg) | 넓은 판넬은 위층 창을 가린다. 주철의 사이와 별 모양 돌출 간판이 벽돌 창의 간격을 살린다. |
| [찬 줄조명](data/av/74a/ribbon-near-walk-dark.jpg) · [승차 중](data/av/74a/full-stop-dark.jpg) · [출발](data/av/74a/full-gone-dark.jpg) | 차가운 띠와 전신광은 코트 색이 빠진다. 따뜻한 현관등 아래 가방·소맷단·귀와 눈의 하이라이트를 살렸다. 8418틱에 손님과 보조광이 함께 사라진다. |
| [선로](data/av/74a/full-rail.jpg) · [통과](data/av/74a/full-pass.jpg) | 강재 반사와 마주 오는 차의 그릴·유리, 버스 문을 나눴다. 축소 화면에서 차이는 작다. 원본에서 레일과 타이어가 떨어져 보이는 쪽을 택했다. |
| [광장 접근](data/av/74a/full-pull.jpg) · [골목 근접](data/av/74a/full-brick-walk-dark.jpg) | 모델을 잘라 보낸 [광장](data/av/74a/broken-pull.jpg)과 [골목](data/av/74a/broken-brick-walk-dark.jpg)에서도 기본 점포·인물·조명과 표식을 유지한다. |

[행별 익명·역순 배치](data/av/74a/comparison.json)와 [원본 해시](data/av/74a/sources.json)를 남겼다. 왼쪽을 X로 읽은 행별 채택은 설계 X/Y/X/X, 제작 X/X/X/X, 창과 인물 수정 Y/Y/X/X, 선로·교통 X/Y, 통합 X/Y다. [공식 장면 번호](../dev/av/references.json) U0·1에서는 앞뒤 주체 분리, U7·8에서는 눈과 손의 마감, F2·3·6에서는 야간 차간 간격과 시선이 길을 따라가는지를 대조했다. AI가 본 해당 장면에서 주체 구분과 움직임 단서는 U에 밀리지 않았다. 이동 중 신호에서 인도 위 손, 바닥으로 이어지는 공간 안내가 더 명료했다. F와는 야간 간격과 진행선 가독성이 비슷했다. 인물 클로즈업 연기나 구매층의 선호를 측정하지 않았다.

### 운행과 음향

- [첫 호출](data/av/74a/trip.json.gz)은 시드 20261219, 새 면허의 순정 Civic Comfort, 시청 북쪽에서 I-676 올드 시티 출구까지다. 제안 수락 뒤 물리를 유지해 8214틱 승차 정지, 8418틱 이동, 20154틱 하차 정지, 20358틱 정산을 확인했다. 운송 97.8초, 양쪽 Smooth, 충돌 0, 요금 133과 팁 14로 지갑 0→147. 근접 통과 4회와 만족도 44점, 별 둘을 그대로 남겼다. 밤 장면은 같은 상태의 조명만 바꿨다.
- 별도 [기둥 접촉](data/av/74a/pole.json.gz)에서 65틱에 한 번 충돌했다. [직립](data/av/74a/full-upright.jpg) → [쓰러짐](data/av/74a/full-down.jpg) → [복구](data/av/74a/full-restored.jpg) 때 렌즈와 번짐이 21→20→21개다. 시야 밖 786틱에 복구한 뒤 다시 보았다.
- [저장한 두 구간](data/av/74a/sound.json.gz)을 [기존](data/av/74a/before.flac) · [X](data/av/74a/X.flac) · [Y](data/av/74a/Y.flac)로 만들었다. 첫 4초는 정차 접근, 다음 4.5초는 차량 통과다. 48kHz 스테레오의 주행·노면·교통만 담았다. 음량을 맞춰 순서를 뒤집어 들었다. X는 블록 전체를 방 하나로 묶어 끝이 짧고 깔끔하다. Y는 좌우 벽에 따로 반사돼 스치는 차가 지나간 뒤에도 엔진과 벽면의 거리가 남는다. 정차 구간까지 들어 Y를 택했다.
- [신호와 채널별 기록](data/av/74a/audio.json.gz)에서 8208틱 황색 전환 때 왼쪽 접점음 한 번, 좌우 벽 거리 25.87·17.05m다. 먼 신호 소리는 작고 짧다. 14706틱 통과음의 좌우 위치는 −0.926이다. 14784틱 최근접과 어긋나는 것은 옆으로 스치는 상대속도를 반영한 결과다. 반사와 통과음은 원래 음량 조절과 일시정지를 따른다. 여러 대가 겹치면 가장 두드러진 통과 한 대만 보강한다. 인물 자세·정차 표식·기둥 접점 계약 3건과 타입·변경 파일 린트를 통과했다.

### 재현 자료

[승하차](data/av/74a/fare.json.gz), [골목](data/av/74a/corner.json.gz), [선로](data/av/74a/rails.json.gz), 기둥 상태를 새 폴더에 복사한다. `node --import tsx dev/av/curb/run.ts <폴더> near,near-dark,pull,stop-dark,gone-dark,brick-walk-dark full`로 본다. 손상 비교는 `pull,brick-walk-dark broken`이다. 도보 높이는 개발 시점이다. [투영과 상태](data/av/74a/evidence.json.gz)를 함께 보관했다. 소리는 sound.json.gz를 복사해 `node --import tsx dev/av/curb/listen.ts <폴더>`로 만든다. 제작은 Blender 5.3.1에서 `tools/av/venues/export.py -- market <원본> <출력> gaslight`와 `pnpm run assets:pack --only=public/av/venues/market.glb`를 사용했다. 다른 안은 gallery다.
