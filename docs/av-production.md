# Blender 원본과 실차 참조표

> **2026-12-27 · 과거 제작/기술 증거**: 사용자 결정과 [1.116.7 독립 감사](av-independent-audit-1167.md)에 따라 기존 절대 시청각 목표는 실패로 판정한다. 아래 기록·기능 성과·후보 ZIP은 그대로 보존하며 미적 합격이나 확대 지시로 사용하지 않는다. 현재는 [Phase 78의 신규 대표 기준점](av-reference-rebuild.md)과 [승인된 확대 순서](roadmap.md#world-art)를 적용한다.

[판정 기준](av-direction.md#identity) · [게임 표시명과 저장 ID](drive-fleet.md) · [실차별 감사](vehicle-av-audit.md) · [제작 순서](av-slices.md)

## 차종을 먼저 고정한다

[산길 순정 사양](haruna-cars.md)의 GC8 STi VI, 에보 VI GSR, BNR32, 3도어 트레노 GT APEX, NA1과 [Legends 기록차](legends-reference.md)의 991.2 GT2 RS Manthey, 992.1 GT3 RS Manthey, ID.R 북쪽 사양, AMG ONE Race Plus, 919 Hybrid Evo를 유지한다. 게임에 실차 이름을 새로 노출하지 않는다.

일반차는 차급과 기존 주행 개성을 바탕으로 아래 **디자인·음향 참조**를 채택한다. 기존 차량의 실제 출처나 물리 복제 주장과 구별한다. 63B에서 정답표를 고정하고 [71A에서 모델별 근거와 게임 사양 차이](av-street.md)를 확정했다. 실차와 다른 축거·출력·변속은 차이표에 남기며 저장과 물리를 변경하지 않는다. 다른 자료가 더 적합하면 두 안의 근거와 변경 사유를 먼저 기록하고 판정 표본을 새로 분리한다.

| 저장 ID | 제작 참조 | 외형과 소리에서 구분할 것 |
| --- | --- | --- |
| ff_compact | Honda Civic EG6 SiR | 짧은 3도어, 낮은 앞유리와 해치, 고회전 자연흡기 4기통 |
| ff_exec | Honda Accord CL9 | 긴 뒷문과 세단 데크, 중역 중심의 4기통과 실내 차음 |
| fr_coupe | Nissan Silvia S15 Spec-R | 가늘게 뻗는 전면과 뒤 렌즈, 터보 4기통 |
| fr_grand | Toyota Supra JZA80 RZ | 긴 보닛과 둥근 뒤 어깨, 직렬 6기통 과급 |
| awd_hatch | Volkswagen Golf R Mk7 | 두꺼운 뒷기둥과 짧은 뒤 오버행, 터보와 변속 응답 |
| awd_rally | Subaru WRX STI VA | 넓은 4도어와 스쿠프, 수평대향 터보와 구동계 |
| rr_targa | Porsche 911 Targa 4S 991 | 타르가 바와 유리, 후방 6기통의 개방감. 구동계는 게임 RR 유지 |
| rr_classic | Porsche 911 Carrera RS 964 | 둥근 펜더와 지붕 하강선, 공랭 수평대향 6기통 |

## 원본에서 게임까지

1. 차별로 순정 연식·트림, 정면·측면·뒤·사선 사진과 순정 흡배기·실내·통과 자료의 URL·출처·조건·허용 범위를 적는다. 참조 열람과 재배포 허용을 구분한다. 불명확한 파일은 번들에서 제외하고 자체 제작한다. 게임에 포함하는 자산은 매니페스트와 생성 크레딧에 반영한다.
2. Blender에서 미터 단위로 축 중심·바퀴 반지름·시점·접지 가이드를 먼저 놓는다. 원본은 차별 독립 .blend로 만들고 공용 리그만 공유한다. 측면 축거로 카메라를 맞춰 앞뒤 오버행, A·B·C필러, 유리와 펜더를 겹쳐 본다. 회색 블록아웃 → 검정 실루엣 → 흰 반사띠 → 렌즈·휠·실내 → 게임 조명을 거친다. 각 시점에서 저장한 결과를 V와 연결한다.
3. 원본에 차체, 유리, 고무, 전후 등화와 좌우 신호, FL·FR·RL·RR 조향과 회전, 계기와 핸들, 팝업·윙·플랩 피벗을 구분한다. 게임 기준 +Y 위, −Z 전방, +X 우측으로 한 번만 변환한다. 피벗 좌표 오차 1mm 이내, 바퀴 좌우와 조향 부호 일치, 전타·제동·경사·가동부 관통 0건을 확인한다. 운전석, 보닛, 추적, 상대, 차고와 썸네일은 같은 원본을 쓴다.
4. 도로 중심선과 물리 단면은 읽기 전용 가이드다. Blender에서 옹벽·교량·수목·건물 모듈을 만들고 구간별 고유 구조와 배치 시드를 분리한다. 진입·정점·탈출에서 시각 도로와 충돌 경계, 양방향 시야, 그림자·빛·소리 경계를 맞춘다. 지형의 폐쇄도와 좌우 반사면은 위치 자료로 전달한다. 렌더러에서 오디오를 호출하지 않는다.
5. 음원은 각 차의 저속·부분 부하·전가속·타력·재가속을 구분한다. 흡기·배기·기계·구동계·회생의 레이어와 시점별 거리, RPM·부하·변속·점화 차수, 루프 경계와 실패 대체음을 기록한다. 같은 틱에서 화면과 음향이 반응하고 시점 전환으로 루프 위상이 초기화되지 않게 한다.
6. 원본과 텍스처·음원은 버전·해시와 재생성 명령으로 추적한다. 대용량 원본은 자동 접근 가능한 허용 저장소에 보관하고 경로와 복구 절차를 남긴다. 64A에서 Blender 배경 실행용 내보내기 스크립트와 도구 버전을 고정한다. 64B에서 [기존 패킹 도구](../scripts/pack-assets.mjs)의 assets/normalized 입력에서 GLB·Meshopt, KTX2의 색상·선형 채널과 Opus까지 연결한다. 고품질 원본을 덮어쓰지 않는다.

### Thunder Apex 86 · 1.150.0

[실차 시트](data/av/cars-417/ae86/reference.md) · [현재 원본과 가이드](../assets/source/cars/ae86/trueno) · [제작 코드](../tools/av/trueno) · [선택 카드](../public/av/cars/ae86.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py ae86 trueno`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py ae86` → `pnpm run assets:pack --only=public/av/cars/ae86.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['ae86'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다. 디스크 표면을 읽을 때 필요한 UV를 보존한다.

### Impulse WR-6 · 1.151.0

[실차 시트](data/av/cars-417/gc8/reference.md) · [현재 원본과 가이드](../assets/source/cars/gc8/impreza) · [제작 코드](../tools/av/impreza) · [선택 카드](../public/av/cars/gc8.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py gc8 impreza`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py gc8` → `pnpm run assets:pack --only=public/av/cars/gc8.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['gc8'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Lance Evo VI · 1.152.0

[실차 시트](data/av/cars-417/evo6/reference.md) · [현재 원본과 가이드](../assets/source/cars/evo6/lancer) · [제작 코드](../tools/av/lancer) · [선택 카드](../public/av/cars/evo6.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py evo6 lancer`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py evo6` → `pnpm run assets:pack --only=public/av/cars/evo6.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['evo6'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Nexis NA-1 · 1.153.0

[실차 시트](data/av/cars-417/nsx/reference.md) · [현재 원본과 가이드](../assets/source/cars/nsx/tochigi) · [제작 코드](../tools/av/tochigi) · [선택 카드](../public/av/cars/nsx.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py nsx tochigi`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py nsx` → `pnpm run assets:pack --only=public/av/cars/nsx.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['nsx'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다. 전륜과 후륜의 단조 휠은 각각 15·16인치다. 좌우 램프 덮개와 제동등, 운전자와 변속봉은 주행 상태에서만 값을 읽는다. [관찰 기록](data/av/cars-417/nsx/README.md)에서 사진과 추정치를 구분한다.

### Center City Sedan · 1.154.0

[실차 시트](data/av/cars-417/ff_exec/reference.md) · [현재 원본과 가이드](../assets/source/cars/ff_exec/saitama) · [제작 코드](../tools/av/saitama) · [선택 카드](../public/av/cars/ff_exec.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py ff_exec saitama`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py ff_exec` → `pnpm run assets:pack --only=public/av/cars/ff_exec.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['ff_exec'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Broad St Coupe · 1.155.0

[실차 시트](data/av/cars-417/fr_coupe/reference.md) · [현재 원본과 가이드](../assets/source/cars/fr_coupe/silvia) · [제작 코드](../tools/av/silvia) · [선택 카드](../public/av/cars/fr_coupe.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py fr_coupe silvia`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py fr_coupe` → `pnpm run assets:pack --only=public/av/cars/fr_coupe.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['fr_coupe'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다. 계기 오른쪽 창은 게임 회전수, 중앙 창은 기어, 왼쪽은 게임 속도다. A필러는 부하를 %로 표시한다.

### Parkway GT · 1.156.0

[실차 시트](data/av/cars-417/fr_grand/reference.md) · [현재 원본과 가이드](../assets/source/cars/fr_grand/motomachi) · [제작 코드](../tools/av/motomachi) · [선택 카드](../public/av/cars/fr_grand.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py fr_grand motomachi`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py fr_grand` → `pnpm run assets:pack --only=public/av/cars/fr_grand.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['fr_grand'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다. 가동 스포일러는 전개 및 복귀 속도만 당시 일본 발표에 맞췄다. 작동 시간과 이동 거리는 시각적 추정이다.

### Schuylkill AWD · 1.157.0

[실차 시트](data/av/cars-417/awd_hatch/reference.md) · [현재 원본과 가이드](../assets/source/cars/awd_hatch/wolfsburg) · [제작 코드](../tools/av/wolfsburg) · [선택 카드](../public/av/cars/awd_hatch.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py awd_hatch wolfsburg`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py awd_hatch` → `pnpm run assets:pack --only=public/av/cars/awd_hatch.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['awd_hatch'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Fairmount Turbo · 1.158.0

[실차 시트](data/av/cars-417/awd_rally/reference.md) · [현재 원본과 가이드](../assets/source/cars/awd_rally/gunma) · [제작 코드](../tools/av/gunma) · [선택 카드](../public/av/cars/awd_rally.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py awd_rally gunma`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py awd_rally` → `pnpm run assets:pack --only=public/av/cars/awd_rally.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['awd_rally'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Rittenhouse S · 2015 911 Targa 4S 미국형 · 1.159.0

[실차 시트](data/av/cars-417/rr_targa/reference.md) · [현재 원본과 가이드](../assets/source/cars/rr_targa/targa) · [제작 코드](../tools/av/targa) · [선택 카드](../public/av/cars/rr_targa.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py rr_targa targa`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py rr_targa` → `pnpm run assets:pack --only=public/av/cars/rr_targa.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['rr_targa'], 'turn')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### 911 Heritage (RR) · 1992 Carrera RS 3.6 · 1.160.0

[실차 시트](data/av/cars-417/rr_classic/reference.md) · [현재 원본과 가이드](../assets/source/cars/rr_classic/weissach) · [제작 코드](../tools/av/weissach) · [선택 카드](../public/av/cars/rr_classic.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py rr_classic weissach`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py rr_classic` → `pnpm run assets:pack --only=public/av/cars/rr_classic.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['rr_classic'], 'nose')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Flat Six GT2-R · 991.2 Manthey · 1.161.0

[실차 시트](data/av/cars-417/gt2/reference.md) · [현재 원본과 가이드](../assets/source/cars/gt2/meuspath) · [제작 코드](../tools/av/meuspath) · [선택 카드](../public/av/cars/gt2.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py gt2 meuspath`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py gt2` → `pnpm run assets:pack --only=public/av/cars/gt2.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['gt2'], 'tail')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Flat Six GT3-R · 992.1 GT3 RS Manthey · 1.162.0

[실차 시트](data/av/cars-417/gt3/reference.md) · [현재 원본과 가이드](../assets/source/cars/gt3/hoheacht) · [제작 코드](../tools/av/hoheacht) · [선택 카드](../public/av/cars/gt3.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py gt3 hoheacht`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py gt3` → `pnpm run assets:pack --only=public/av/cars/gt3.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['gt3'], 'tail')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Volt ID-X · 2019 Nordschleife · 1.163.0

[실차 시트](data/av/cars-417/idr/reference.md) · [현재 원본과 가이드](../assets/source/cars/idr/flugplatz) · [제작 코드](../tools/av/flugplatz) · [선택 카드](../public/av/cars/idr.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py idr flugplatz`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py idr` → `pnpm run assets:pack --only=public/av/cars/idr.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['idr'], 'nose')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Apex One Hybrid · Race Plus · 1.164.0

[실차 시트](data/av/cars-417/one/reference.md) · [현재 원본과 가이드](../assets/source/cars/one/galgenkopf) · [제작 코드](../tools/av/galgenkopf) · [선택 카드](../public/av/cars/one.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py one galgenkopf`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py one` → `pnpm run assets:pack --only=public/av/cars/one.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['one'], 'tail')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

### Proto 919 Evolution · 2018년 6월 29일 노르트슐라이페 · 1.165.0

[실차 시트](data/av/cars-417/evo/reference.md) · [현재 원본과 가이드](../assets/source/cars/evo/schwedenkreuz) · [제작 코드](../tools/av/schwedenkreuz) · [선택 카드](../public/av/cars/evo.webp)

`DRIVE_VIEWS_DIR`에 새 경로를 정해 `python3 tools/av/cars.py evo schwedenkreuz`로 제작한다. 현재 원본 재출력은 `python3 tools/av/cars.py evo` → `pnpm run assets:pack --only=public/av/cars/evo.glb` 순이다. [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['evo'], 'tail')` 결과에서 [모델 목록](../src/shared/car-models.json)의 해시와 일치하는 행을 쓴다.

<a id="civic-dash"></a>

### Civic Hatch 원본과 차고 이미지

1.135.0부터 [1991년 9월 SiR 시트와 차이표](data/av/civic-414/reference.md), [현재 원본과 가이드](../assets/source/cars/ff_compact/eg6), [개별 제작 코드](../tools/av/civic)를 쓴다. `python3 tools/av/cars.py ff_compact`는 현재 원본을 두 번 열어 정규화 결과가 같은지 확인한다. `pnpm run assets:pack --only=public/av/cars/ff_compact.glb`로 이 차만 패킹한다. 새 원본을 별도로 제작할 때는 새 작업 디렉터리를 `DRIVE_VIEWS_DIR`로 지정해 `python3 tools/av/cars.py ff_compact eg`를 실행한다. 원본 변경 시 [차량 목록](../src/shared/car-models.json)의 해시와 [게임 스튜디오](../dev/circuit/studio.ts)의 `plates(['ff_compact'], 'tail')`이 반환하는 행의 해시를 비교한 뒤 [선택 카드](../public/av/cars/civic.webp)를 갱신한다. 스튜디오는 문서 기준 URL을 게임 루트로 둔다.

#### 1.115.1 당시의 실내 마감

[1.115.1의 송풍구와 계기 덮개](av-audit-fixes.md#civic)는 원본 [ff_compact.blend](../assets/source/cars/ff_compact/ff_compact.blend)를 읽은 뒤 [출력용 실내 형상](../tools/av/ff_compact/dashboard.py)을 적용한다. Blender 5.3.1에서 원본 파일의 SHA-256은 `9ed843ebbc326d3d44732c344cef4da61c9b17166fb32f1268e33f38c3a1bdaa`다. 당시 원본과 가이드는 이력과 함께 보존한다.
