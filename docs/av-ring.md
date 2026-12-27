# 73C · 북쪽 카루셀과 1968년 남쪽 코스

> **역사 기록 전용:** 당시의 참조·판정·재현 절차이며 [현행 드라이빙 참조 범위](av-direction.md#visual)의 입력·기준이 아니다. 우마무스메와 비운전 게임 인용 및 옛 `dev/av/references.json`은 현행의 필수·선택·간접 참조에서 전면 배제한다.

[코스와 자료 범위](circuit-sources.md) · [기존 접촉면](art-circuits.md) · [판정 기준](av-direction.md#criteria) · [진행표](av-slices.md#s73c)

## 판단 기준

[73B](av-gp.md)의 순정 Civic과 같은 시점, Chrome 기본 WebGPU 1440×900 DPR 1 quality, 48kHz 스테레오에서 본다. 코스와 헤드업 표시를 숨기고, 두 장소에서 같은 태양과 시점으로 길·갓길·수관의 윤곽, 바로 다음 움직임과 접지 단서를 우선한다. 판정과 별개로 사료에 있는 노선과 작가가 정한 시대 표현을 구분한다.

- 높은 곳부터 그리는 안은 북쪽 사면을 타는 어두운 상록수의 윤곽과 남쪽 목초지 너머로 열린 수관의 층으로 알아보게 한다. 배경이 제동판과 출구를 삼키면 제외한다.
- 가까운 곳부터 그리는 안은 북쪽 판의 마모·반사·소리와 남쪽의 나무 짜임·풀씨·흙의 차이를 이용한다. 가짜 주행선과 바닥에서 뜨는 구조, 실제 접촉과 따로 노는 소리는 제외한다.
- 두 안의 설계·제작·수정마다 같은 입력을 숨김·역순으로 보고 기존 U의 주체 분리와 다음 동작, F의 원근과 재질 단서에 맞댄다. 동률은 카루셀 출구와 목초지 쪽 갓길로 가른다. 뱅크의 바퀴와 표지, 손상 시 기본 경관, 구간 재시작과 고스트를 확인한다. 이전 세 경로는 통과한 증거를 재사용한다.

## 1.110.0 · 다섯 경로의 마지막 두 곳

[게임 f31bfd39](https://github.com/SaehwanPark/drive-lets-drive/commit/f31bfd39) · [제작 파일](../assets/source/venues/ring.blend)과 [구성](../assets/source/venues/ring.json) · [배포 해시](../src/shared/venue-media.json) · [각 안의 해시](data/av/73c/sources.json) · [순서와 참조](data/av/73c/comparison.json)

[카루셀 코스 설명](https://nring.info/nurburgring-nordschleife-corners/caracciola-karussell/)의 기울어진 판과 연속 충격을 참고했다. 게임은 기존 판정면 전체가 기울고 콘크리트가 깔린 단면을 쓴다. 실제 바깥 평지까지 복제한 것으로 보지 않는다. 남쪽은 [1968년 긴 경로와 고도 추정](circuit-sources.md)을 유지했다. 새 지주·선재, 초소와 요원, 이삭과 활엽수, 짚단과 목책 짜임새는 창작이다. 원화를 쓰지 않았다.

### 화면 비교

[U0·1·7와 F3·4·6](../dev/av/references.json)은 각각 PC 경주 접전·측면과 Cygames 기술, FH6 PC 숲 추적·설경 세 차·꽃길 후면 스틸이다. [대응 영역과 제한](av-direction.md#visual)을 적용했다. 익명화한 첫 배열의 선택을 적었다. 반대로 놓아도 일치했다. 공통 영역은 화면 하단 주체와 중앙 진행 방향, 뒤쪽 경계다. 아래 링크는 보관용 축소본이다.

| 단계 | 관찰과 기각 | AI 대조 |
| --- | --- | --- |
| 설계 | [북쪽 기존](data/av/73c/old-bank.jpg) → [Y](data/av/73c/ridge-bank.jpg), [남쪽 기존](data/av/73c/old-field.jpg) → X. 높은 침엽수와 낮은 계곡 사이의 차이가 [갓길의 반복](data/av/73c/edge-field.jpg)보다 길게 이어진다. | U0·7과 주체의 배경 분리는 동등, 길 가장자리에서 다음 동작으로 이어지는 시선은 우세. F3·6과 도로·수관의 앞뒤 구분 동등. |
| 구현 | bank Y, field X, release Y, fence [Y](data/av/73c/larch-fence.jpg). 철선이 뱅크를 따라 올라가고 목책 이음부가 표지보다 낮게 남는다. [X](data/av/73c/orchard-fence.jpg)의 각재는 이음마다 검은 선이 강하다. | U1·0·7의 주체 분리 동등, 굽이로 향하는 시선 우세. F3·6·4와 원근 및 출구 분리 동등. 가까운 나무가 뭉치고 요원이 기둥처럼 보여 다시 제작했다. |
| 수정 | [X 북쪽](data/av/73c/witness-bank.jpg)·[X 남쪽](data/av/73c/witness-field.jpg)·[X 탈출](data/av/73c/witness-release.jpg). 판마다 작은 파임과 메움 자국, 난간에 기댄 팔과 갈라진 가지가 남는다. [매끈한 판](data/av/73c/glass-bank.jpg)은 바깥이 규칙적으로 짙어지고 [유리 초소](data/av/73c/glass-field.jpg)는 멀리서 검게 뭉친다. | U0·7·1과 실루엣 분리 동등, 접지에서 출구로 가는 순서 우세. F3·6·4와 노면 전환 및 수관 깊이 동등. 수정과 구현에서는 지명판을 숨긴 채 구분했다. |
| 결합 | X·X. [진입](data/av/73c/complete-entry.jpg)과 [목초지](data/av/73c/complete-bend.jpg)에서 바깥 지주와 숲의 층이 구분된다. 파일을 끊은 [북쪽](data/av/73c/broken-entry.jpg)·[남쪽](data/av/73c/broken-bend.jpg)은 기본 수목과 방호벽·판정면을 유지한다. | U0·1과 주체 분리 동등, 다음 굽이로 시선 유도 우세. F3·6과 갓길 여백·원근 동등. 사람의 선호, 외부 게임의 소리나 시간 변화는 스틸로 판단하지 않았다. |

### 음향

[이전](data/av/73c/before.flac)과 [X](data/av/73c/X.flac), [Y](data/av/73c/Y.flac)를 같은 2054~3616틱의 [운전 상태](data/av/73c/clips.json.gz)에서 합성했다. 각 파일은 48kHz 스테레오 기본 믹스다. [접촉·에너지·해시](data/av/73c/audio.json.gz)를 함께 둔다. 통합 음량은 −30.07, −28.66, −29.74 LUFS다. 비교할 때만 −18로 맞췄다.

0.63~4.35초를 양 순서로 듣고 9.25초부터 놓이는 순간을 대조했다. X는 차실 전체가 둥둥 울려 변속 뒤 저음이 묻힌다. **Y**는 바퀴 하중과 방향에 따라 앞뒤 차축의 턱과 짧은 마찰이 갈라지고 탈출 뒤 엔진이 바로 드러난다. 아스팔트에선 연타가 없다. 주행 중 타격을 유발한 첫 틱은 2184, 마지막은 3522다. 좌전·우전·좌후·우후 각각 67·67·66·67회다. 렌더와 같은 2.25m 안팎의 판 간격과 길이 방향 위상을 사용한다. 소리는 바퀴의 판 경계 통과를 받은 첫 업데이트에서 나며 그 전의 기기 지연은 측정하지 않았다. Civic 원음과 차체는 그대로라 [기존 V·S](av-street.md)를 쓴다.

### Phase 73 종합

헤드업 표시 없이 각 경로의 다음 단서를 읽었다. 입력·물리·고스트 형식과 판정 코드는 바뀌지 않았다. 같은 차의 사양과 각 구간에서 한 번 기록한 기준 틱을 고정하고 모든 안에 그 상태를 전달했다. 하루나산과 GP는 통과 자료를 재사용했다.

| 경로 | 장소와 기준점 |
| --- | --- |
| [하루나산 내리막](av-pass.md) | 정상의 열린 능선에서 숲·안쪽 반사경·여관으로 간다. 2433의 입구와 36틱 뒤 경계를 구분한다. |
| [하루나산 오르막](av-pass.md) | 이카호 처마·등롱을 지나 반대 방향의 2433에 진입한다. 36틱 뒤 바깥 반사판과 정상 이삭으로 이어진다. |
| [GP](av-gp.md) | 관중과 유리 피트, 2737틱 제동과 4082틱 아레나 출구. 8→7위와 다음 150m 판을 유지한다. |
| [북쪽 입력·궤적](data/av/73c/north.json.gz) | 11825~12295m, 진입 1337틱과 종료 4321틱, 24.867초. [150m 판](data/av/73c/complete-approach.jpg) 중심 (816, 402). 2739틱 네 바퀴 하중은 2720·4736·1301·3462N이다. 3383틱 콘크리트, 3719틱 아스팔트로 이어진다. |
| [남쪽 입력·궤적](data/av/73c/south.json.gz) | 3740~4175m, 진입 1592틱과 종료 4483틱, 24.090초. [150m 판](data/av/73c/complete-slope.jpg) 중심 (1080, 494)이다. 2105틱의 50m 판과 초소, 3325틱 목책 위 풀밭과 굽이가 분리된다. |

두 연습은 시드 71 순정 Civic, 보관 고스트와 같은 Comfort다. 북쪽 재시작에서 정지·위치와 첫 입력의 네 바퀴 접지·좌표를 확인했다. [고스트](data/av/73c/complete-ghost.jpg)는 기록 도전용 순정 파일의 SHA-256을 확인해 같은 장면 0.94초 앞을 별도로 겹쳤다. 원본 478.14초 위치가 (622, 533)에 보인다. 연습에 기록 저장 기능을 더하지 않았다. 두 계약, 타입과 변경 파일 린트, 모델 바이트와 이용 조건을 확인했다. 표집 구간 밖 모든 수목과 계절은 판정하지 않았다.

### 재현

- 새 폴더에 [정지 상태](data/av/73c/stills.json.gz)를 복사해 `node --import tsx dev/av/ring/run.ts <폴더> approach,entry,ghost,slope,bend complete`를 쓴다. 손상본은 `entry,bend broken`이다. [시점과 투영](data/av/73c/evidence.json.gz)을 보관했다. 음향은 clips.json.gz를 복사해 `node --import tsx dev/av/ring/listen.ts <폴더>`로 만든다.
- Blender 5.3.1에서 `blender -b --factory-startup --python-exit-code 1 -P tools/av/venues/export.py -- ring assets/source/venues assets/normalized/av/venues`와 `pnpm run assets:pack --only=public/av/venues/ring.glb`를 쓴다. 비교안을 만들 때는 새 원본과 출력 폴더를 지정하고 larch, orchard, witness, glass 중 하나를 끝에 붙인다.
