## 진단을 다시 확인하는 방법

[#560 원기록과 세 판본 비교](https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/README.md)에서 916번 왼쪽 수목이 뒤의 구릉보다 밝았다. [기존 원본 해시](https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/SHA256SUMS)와 [보관판·#557 해시](https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/archive.csv)를 그대로 참조한다. 이전 실패 화면과 원자료는 이 브랜치에 복사하지 않았다.

아래는 구현 전 조사자의 단일 고정 장면 관측이다. 이전 주행에서 GPU 버퍼를 소급 계측하지 않았고, 독립 판정도 받지 않았다. 임시 고정 장면은 정리했다.

1. #560의 실행판 `22993679b557afb5b79ef5a79eab5762aa643671`, 증거판 `117b661c664765fcd635121b3b2dd78be30e2af2`를 사용한다. [cross.json](https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/cross.json)의 `pre.cam`에서 세로 화각, 위치, 회전 순으로 읽고 화면비 1.6, 전방 0.2–960 m로 설정한다. 정적 진단은 실제 주행의 모든 차량·시설·HUD를 만들지 않았다.
2. Three r187 WebGPU에서 north.json → parseTrack → eifel → horizon, CircuitBatches·landscape를 구성한다. pre.x/z로 배치와 숲을 갱신한다. Fog(0xd1e6f4,177,707), 태양(0xfff4da,2.73), 반구광(0xdcecff,0x97a0ac,1.46), 방향 (−.314,.669,−.674), configureShadow 및 SunShadow.follow(방향×100, 시점 좌표), CitySky의 midday를 쓴다. **먼저 가중치 0으로 주 장면을 그린 뒤** 같은 시점에서 renderValley를 호출한다. 처음부터 가중치 1로 그리면 정적 개체에 1이 남아 문제가 가려질 수 있다.
3. 좌상단 기준 픽셀 중심 (380.5,282.5)의 화면 UV는 (0.2642361,0.3138889)다. NDC는 (2u−1,1−2v)다. 세계 광선 (−.4581614,−.039078,−.888010)으로 별도 수목을 교차하면 Foxhole Bough 868번의 삼각형 다섯 개가 걸렸다. 최근접점 (−1928.3345,217.8603,−2560.5695), 광로 957.16 m, 전방 깊이 847.94 m다. 뿌리 (−1929.6978,203.0935,−2561.3928), 균일 배율 1.110486, 회전·배율 행렬의 X축 (.759047,0,−.810572)이다. 위치를 임의로 옮기지 않는다. 교차점은 텍스처 알파 검사·MSAA 전이다. 당시 개별 잎의 UV를 보존하지 않아 최종 기여 삼각형을 단정할 수 없다.
4. 같은 픽셀의 원경 표적은 선형 RGB (.06787,.09680,.06232), 광로 약 3320 m였다. 주 시점 광선에서 범위 계수와 방향 계수는 1이고 전방 250 m를 넘었다. 기존 안개라면 707 m 이후 하늘색에 수렴한다. 이전 진단의 투과도 근삿값 0.625를 정정한다. 전방 847.943 m와 광로 957.162 m를 #560 식에 대입하면 k₀=0.0012560/m, s=674.961 m, T≈0.60950이다. 수식·관측 색은 바뀌지 않았다. 840 m 하늘 돔은 카메라와 함께 이동하며 원경 적용 중 먼저 그려지고 깊이를 쓰지 않는다.
5. WebGPUBackend.draw의 주 카메라 항목에서 getBindings()로 균일 버퍼를 찾고 노드 이름과 실제 WGSL 구조체 순서를 대조한다. 당시 그림자 사용 Bough의 object.nodeUniform34는 마지막 float였다. 런타임 생성 이름과 순서는 고정 API가 아니다. 원경 제출 때 JS 값은 1인데 Three의 업로드용 CPU 개체 버퍼 끝은 [177,707,0,0]으로 남았다. Bough 한 종류에 갱신을 강제한 진단에서 [177,707,0,1]이 되었고 그 수관만 변했다. 해당 강제 갱신은 제품에 넣지 않았다. 당시 버퍼 수치는 GPU에서 되읽은 값이 아니다. 동일한 0→1 순서에서 weight만 renderGroup에 등록해 대조했다.

| 1440×900, 3×3 평균 RGB | 수관 (380,282) | 옆 능선 (400,282) |
| --- | --- | --- |
| 보관 #560 PNG | 212·220·224 | 190·201·206 |
| 고정 장면, 기존 개체 단위 | 213·220·224 | 191·202·206 |
| 고정 장면, 렌더 단위 | 158·171·179 | 191·202·206 |

[Foxhole](../../../../src/renderer/fox-trees.ts)에서는 알파 검사와 피복을 쓰는 기존 MeshLambertMaterial을 유지한다. Three r187의 StandardNodeLibrary.js와 NodeLibrary.fromMaterial은 이 재질을 MeshLambertNodeMaterial로 변환하고 NodeManager는 장면의 fogNode를 제공한다. [일반 수목](../../../../src/renderer/circuit-landscape.ts)은 자체 노드와 528–680 m 피복 감쇠를 쓴다. 별도 수목이 안개에서 배제되었다는 설명으로는 두 경우를 구별할 수 없다.

관건은 렌더 호출 사이의 갱신이다. Three r187의 [NodeMaterialObserver](https://github.com/mrdoob/three.js/blob/r187/src/materials/nodes/manager/NodeMaterialObserver.js)에서 containsNode는 재질 속성과 일부 컨텍스트를 본다. 장면 안개 노드만으로 정적 Lambert 재질의 hasNode가 참이 되지 않는다. needsRefresh가 SHARED를 반환하면 [Renderer](https://github.com/mrdoob/three.js/blob/r187/src/renderers/common/Renderer.js)는 updateSharedForRender 경로를 쓴다. [UniformGroupNode](https://github.com/mrdoob/three.js/blob/r187/src/nodes/core/UniformGroupNode.js)의 renderGroup은 렌더 호출마다 갱신할 공유 그룹이다. 같은 프레임에 다른 카메라가 렌더될 수 있어 frameGroup을 쓰지 않았다.

## 구현과 근거 범위

- [#558 자료·가공 방법](../ahr-ridge/README.md) 및 [200개 원본 타일 장부](../ahr-ridge/tiles.csv)를 재사용했다. ©GeoBasis-DE / LVermGeoRP 2026, [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0), [www.lvermgeo.rlp.de](https://www.lvermgeo.rlp.de/) [Daten bearbeitet]. EPSG:25832 평면, EPSG:7837 높이, 기준고 324.995849609375 m, 배율 1.0007705688476562. 8 m 및 40 m 표본은 지표면이다. 식생·색·시정은 창작 추정이다. [현지 NS2·NS3](../courses-416/ahr/reference.md)는 마루 너머 낮은 구릉과 코너의 해석에 썼다. [FH-C07](../78a/observations.md)은 낮 추적에서 차와 먼 배경의 거리 구별 기준이다.
- [지형 접합](../../../../src/renderer/ahr-terrain.ts)은 도로 중심선 표본에서 671 m 이내를 보존하고 8 m 지면을 710–820 m에서 40 m 지면으로 이행한다. 기존 지면의 32 m 외곽 격자와 접합한다. 결측값을 외삽하지 않는다. [대기식과 경계](../../../../src/renderer/ahr-air.ts)는 전방 깊이 250 m에서 기존 투과도와 그 기울기를 이어 광로에 따라 감쇠한다. 전방 960 m에서 주 시점과 원경(최대 12 km)을 분할하고 선형광에서 합성한다. #560의 수식과 구도는 그대로다.
- 실행상 #560 대비 변경은 weight의 그룹 하나다. 수목의 위치·색·재질, 전역 안개·조명·물리·조작·기록은 바꾸지 않았다. [세 계약](../../../../tests/ahr-air.test.ts)은 250 m 연속성과 960 m 깊이, 실제 지형 보존·접합, renderGroup 등록과 0→0.5→1→0.5→0 및 호출 후 복원을 다룬다. 테스트 대역의 전체 렌더러 단언은 타입 검사에서 실패해 draw가 사용하는 두 속성만 받도록 타입을 좁혔다. 최종 변경 TS의 Prettier·ESLint, pnpm run typecheck와 이 Vitest 파일 3건이 통과했다.
