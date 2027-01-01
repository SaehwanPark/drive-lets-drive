# 5번가에서 Independence Mall로 들어가는 길

[이슈 #543](https://github.com/SaehwanPark/drive-lets-drive/issues/543) · [966 m 기본 추적 원본](../state-house-roof/square.png) · [측정 구간](../state-house-roof/frames.csv)

## 확인한 장소와 게임에서 정한 부분

- [NPS 공원 관리 규정](https://www.nps.gov/inde/learn/management/compendium.htm)은 Market–Chestnut, 5th–6th의 Liberty Bell Center 블록과 5번가 서쪽 보행 공간을 구분하고, 독립기념관까지의 시야 보존 취지를 설명한다. [부록 2의 지도](https://www.nps.gov/inde/learn/management/upload/A_2-Compendium-Map-LBC-Block-2025.pdf)에서 5번가 변을 따라 난 길에서 서쪽으로 횡단로가 뻗는다. 안쪽에 녹지 사이의 작은 순환 공간과 더 넓은 열린 부지가 있다. 이 지도는 집회 장소 안내용이며 측량도가 아니다. 기념관 남쪽 Independence Square의 계단·담장은 이곳에 적용하지 않는다.
- [AIA, David Hollenberg, §3.9, PDF 41–42쪽](https://www.aia.org/sites/default/files/2026-02/FAIA_2021_Hollenberg_David.pdf#page=42)의 OLIN 계획도와 남향 사진에서 동쪽 작은 녹음 공간과 잔디를 가로지르는 벽돌 길의 폭·재료 관계를 보았다. [NPS 북면](../philly-415/old/sources.csv)의 열린 전경과 [FH6 FH-C07](../78a/observations.md)의 주행 중 가까운 가장자리와 중거리 분리를 참고했다. 후자는 일본의 고속 직선 화면이다. 외부 자료는 관찰에만 사용했다.
- [게임 지도](../../../../src/data/generated/philly-pack.json)의 공원 동단은 x584, 5번가 중심은 x620이다. 도로 반폭 4.6과 [보도 제원](../../../../src/shared/street-border.ts)을 빼면 보도 뒤 x611.805부터 공원까지 27.805 m가 남는다. 기존 수목 (612.95,76.02), 등주 (614.24,81.62), 벤치 (612.766,88.648) 사이에서 통행과 휴식을 구분한다. 공원 나무 (579.54,80.92)와 (580.87,90.77) 사이가 열린다. 좌표는 게임의 x,z 미터다.
- 벽돌 보도에서 나무 사이로 통하는 한 곳만 다룬다. 보도 높이에서 낮아지는 접합, 벤치 옆 쉼터와 안쪽 잔디를 돌아 나오는 길, 진입부 양쪽의 낮은 초본 군락은 게임 배치를 따른 창작이다. 실제 지반 경사, 수종, 출입구 위치나 시설 접근성을 재현했다는 주장은 하지 않는다. 건물·도로·차량·충돌·조작·카메라·저장과 80L 보류를 유지한다.

## 판정 기준

기존 FF Compact 한낮 5번가 남행 966–969 m 약 43.55 km/h 화면을 재사용한다. 지정 M1 Chrome WebGPU quality 1440×900 DPR1 격리 프로필, 브라우저와 오디오 출력 모두 무음, 실제 메뉴 출발 한 번. 입구가 식재로 막혀 보이거나 평면 색 띠만 남거나 보도에서 안쪽으로 이어지는 방향을 구별할 수 없으면 기각한다. 측면 확대나 정적 계약으로 전방 가독성을 대신하지 않는다.
