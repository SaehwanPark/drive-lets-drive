# 파크웨이 가로수와 로건 서클 사이의 빛

[#548](https://github.com/SaehwanPark/drive-lets-drive/issues/548) · 기준 main `0eb890a808a77cb94fb1e8ff1a3c801b69a9b30e` · 독립 판정 전

## 관찰과 추정

- [파크웨이 전방](../philly-ecotopes/park-trees.png)에서는 낮은 가지가 양쪽에서 같은 높이로 벌어지고 뒤쪽 가로수가 작은 우산처럼 끊어진다. [로건 측면](../philly-ecotopes/park-island.png)에서는 수직 줄기 위 좁은 가지들이 비슷한 높이에서 모여 앞뒤 수관을 가르기 어렵다. [두 보관 장면](../philly-ecotopes/menu.csv)은 681ce274의 FF Compact 한낮 주행이다. 현재 main을 다시 찍은 자료가 아니다.
- 두 버전에서 도시 팩, street-layout, 줄기, avenue-trees, avenue-leaves, park-grove 및 city-exposure는 동일하다. tree-canopy 변경은 올드 시티, streetscape의 별도 조경은 3·5번가에 해당한다. 현재 로건의 물방울은 #512에서 바뀌었다. 시청과 다른 건물, UI, 교통, 분수 등은 대조에서 제외한다.
- [TCLF의 2012년 파크웨이 사진과 Visit Philadelphia의 로건 낮 사진](../philly-ecotopes/sources.csv)을 직접 확인했다. 측도에서는 수관이 이어지다가 하늘이 열리고 차도 위 그늘도 끊어진다. 로건에서는 잎이 무성한 둥근 수관과 가느다란 수관 사이로 뒤쪽 건물과 탑이 보인다. [거리의 실제 구조와 압축 지도의 차이](../philly-415/park/reference.md)를 유지한다. 측도를 게임에 추가하거나 현실의 광장과 같은 밀도라고 가정하지 않는다. 사진의 렌즈와 촬영 높이는 미상이다.
- [FH6 FH-C07](../78a/sources.csv)의 추적 구도에서 가까운 열차, 짙은 수관과 밝은 골짜기가 겹쳐도 진행 방향은 읽힌다. 거리감만 참고했다. 개별 수종과 가지의 성장·전정 방향은 창작이다. 외부 사진과 게임 자료는 관찰에만 쓴다.

## 비교 범위

파크웨이 남동쪽 직선 양쪽 각 11그루와 로건 중심 (−320, −315) m에서 29 m 안의 38그루가 대상이다. 기존 위치와 줄기, 주행 공간을 유지하고 이웃과 통로가 만드는 틈을 가지 구조에 반영한다. 도로 끝의 신호와 보행로 입구가 가려지거나 녹색 천장, 성긴 잎의 반복, 떠 있는 가지로 바뀌면 기각한다. M1 Max Chrome WebGPU quality 1440×900 DPR1에서 이중 무음으로 한 번만 주행한다.
