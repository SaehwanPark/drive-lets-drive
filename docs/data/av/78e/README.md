# 78E · 현도 33호 동단 헤어핀

[고정한 좌표와 해당 굽이](../78a/README.md#장소와-독립-검증-경계) · [원본 식별표](../78a/sources.csv) · [FH6 시점별 용도](../78a/observations.md)

## 지세와 검수 조건

- 인수 대상은 내리막 단면 1889~2069 사이 538.053 m다. 진입 1964, 기존 반사경 1981, 동단 1983, 탈출 1998을 서로 구분한다. 반대 방향에서도 같은 물체가 같은 위치에 있어야 한다. 게임의 도로 메시와 충돌 버텍스, 선형과 뱅크, 진행·노면 판정, 독립 검증용 굽이·시드에 손대지 않는다.
- [D15 숫자 표고를 지역 좌표로 변환](../../../../tools/haruna/shoulders.py)했다. `uv run tools/haruna/shoulders.py artifacts/av/78a/refs/dem15.png`가 [주변 경사면의 높이](../../../../src/data/generated/haruna-bend.json)를 재현한다. SHA-256 `7ba9c094ef7e337938fb0a9fa739872a8313fbb04eef7948e6b79934c47e9a73`. x 동쪽, z 남쪽, 4m 간격, 690m를 뺀 뒤 cm 정수로 저장했다. 표고 원자료 해상도보다 작은 배수로·절개선과 울퉁불퉁한 흙은 별도 조형한다.
- 出典：国土地理院「地理院タイル（標高タイル（基盤地図情報数値標高モデル））」を加工して作成. [標高タイル](https://maps.gsi.go.jp/development/ichiran.html#dem) · [利用規約](https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html). [도로 DB의 별도 출처와 권리](../../../haruna.md)를 유지한다. 사진과 표고 타일 원본을 배포하지 않는다.
- G17·G18의 수직 시야에서 어두운 진입로, 위아래 두 길 사이 빽빽한 수목, 동단을 지나 밝아지는 탈출로가 읽혀야 한다. M12·14와 S24·27·29는 같은 노선에서 본 식생 깊이와 수피, 절개지, 빗금판·반사경과 전주, 페인트와 노견의 상태를 보여준다. 계절과 사진 위치가 다르므로 현장 실측으로 일반화하지 않는다.
- FH-H의 비스듬한 원경에서 가지가 줄기와 이어지고, 나무 아래에서 다시 작은 군락과 사면이 보인다. FH-P·D에서는 운전석에서 가까운 가드레일과 표지가 길을 가리지 않고 굽이 바깥 나무와 분리된다. 같은 높이의 울타리와 복제한 수목, 지면에 뜬 소품, 갑자기 끊기는 경사나 노면 무늬, 지도·사진에 근거 없는 빈 계곡이나 블록형 구조물은 재작업 대상이다. 홍보 스틸과 타인의 플레이 화면이며 직접 조작이나 선호는 미확인이다.

## 측구와 시설물

[새 Blender 원본](../../../../assets/source/haruna33/roadside.blend) SHA-256 `d08cb8849d3e340d62555c8655dd3e70b10eea1ed85047df1cd885ae3ee4fe69`. [작성 스크립트](../../../../tools/av/haruna33/assemble.py)에서 기존 작업의 좌표 변환과 기본 면 생성기만 공유했다. Blender 5.3.1에서 `--background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/av/haruna33/assemble.py -- --generate`로 원본을 만들고 다시 열어 정규화한다. 저장한 원본만 내보낼 때는 마지막 `--generate`를 생략한다. `pnpm run assets:pack --only=public/av/haruna/roadside.glb`의 15개 메시 SHA-256은 `ab48557cb7a49a5c2cdb299be9319b4d55668679a2f1079b14d5b23ede85ea00`이다.

- S24·27의 방호판은 하단이 열려 기둥 사이로 풀이 보인다. 높이 418~805 mm의 접힌 강판과 고정부, 원형 반사판, 배수 격자 아래를 보이게 했다. 폭과 체결 간격은 추정이다. `steel/press.png`는 날씨와 주변부가 없는 작업대의 중립광 대조다.
- M12의 작은 육각 표지, S24·M14의 둥근 반사경과 방향 안내판을 참고했다. 첫 `steel/fittings.png`에서 거꾸로 보인 33을 고쳐 `front33.png`와 `reverse.png`에서 양면을 확인했다. 숫자 중앙에 남던 작은 구멍도 `reverse2.png`에서 제거했다. 주황색 접시는 하우징이며 기존 게임 유리를 조립하기 전이다. 반사와 접지는 실제 화면에서 판단한다.
