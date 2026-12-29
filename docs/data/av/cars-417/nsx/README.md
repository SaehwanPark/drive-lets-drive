# Nexis NA-1 · 1.153.0 · 1990년 9월 E-NA1 5단 수동

[차량별 진행](../README.md) · [실차 선정](reference.md) · [출처 24건](sources.csv) · [카메라와 부품 구도](angles.json) · [접지와 눈점](clearance.json) · [주행과 복구](passes.json) · [보존 해시](evidence.csv) · [PR #440](https://github.com/SaehwanPark/drive-lets-drive/pull/440)

![실제 선택 메뉴에 표시된 Nexis NA-1](sun-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → Nexis NA-1 → 주간 또는 심야를 선택한다. W로 출발하고 추적에서 V를 두 번 눌러 실내로 바꾼다. 출발선 전부터 직선 약 410 m에서 확인했다. 전 구간 완주와 코너에서의 연속 변속은 확인 범위 밖이다.

## 실차 단면에서 조립까지

[실차 시트 ed5590aa](https://github.com/SaehwanPark/drive-lets-drive/commit/ed5590aa3d3d74cb5bb793b17096edc3a1841400), [외판 ce56a0cb](https://github.com/SaehwanPark/drive-lets-drive/commit/ce56a0cb01837539df5bb6924b997547c0ac728f), [실내 ee4119b4](https://github.com/SaehwanPark/drive-lets-drive/commit/ee4119b4422067f83e4165e463015e9b01dadbe7), [운전자와 구동음 e73005c3](https://github.com/SaehwanPark/drive-lets-drive/commit/e73005c31902ff73920d656b412f4fdea89d6740), [실주행 교정 8ea60a22](https://github.com/SaehwanPark/drive-lets-drive/commit/8ea60a22c92f09ae13b5eb211c8811e66d054e5d) 순으로 작업했다. [Blender 저작 코드](../../../../../tools/av/tochigi), [고정 지붕 원본](../../../../../assets/source/cars/nsx/tochigi/nsx.blend) 1bf58963, [게임 GLB](../../../../../public/av/cars/nsx.glb) af50baf8, [선택 사진](../../../../../public/av/cars/nsx.webp) ecc52a18을 연결했다. 최종 정적 조립본과 게임 압축본은 바이트 단위로 일치한다.

| 구역 | 관찰과 교정 |
| --- | --- |
| 외판 | [정면](parts/na1-nose.png) · [옆면](parts/na1-side.png) · [앞 사선](parts/na1-gallery.png) · [뒤 사선](parts/na1-rear.png). 4,429.95 × 1,810 × 1,170 mm이고 미러를 포함한 너비는 2,021 mm다. [캐노피와 뒤 유리](parts/bubble-canopy.png) 아래에는 가로 배치 엔진의 덮개가 있다. [첫 공기 통로](parts/ducting-duct.png) 밑으로 바깥이 보여 입술 안쪽과 바닥을 [되접었다](parts/na1-duct.png). |
| 등과 하부 | [처음](parts/projection-lowbeam.png) · [카세트 각도 교정](parts/stowed-lowbeam.png) · [올린 상태](parts/na1-raised.png). 방향지시등 원점이 중앙에 남아 있던 내보내기 오류도 고쳤다. [후미등 정면 반사](parts/tinted-end.png)를 [최종 후면](parts/na1-end.png)과 [렌즈 사선](parts/redline-lamp.png)에서 비교했다. [하부](parts/hoop-pan.png)에서 [관 안에 보이던 가로살](parts/hoop-outlet.png)을 끝관 뒤에서 끊었다. [두 출구](parts/na1-outlet.png) 간격은 1,222 mm, 중심 높이 216 mm, 한 쪽 너비 138 mm로 추정했다. |
| 축과 휠 | [초기 볼트 포켓](parts/forging-stud.png)의 비틀림을 [별도 원환](parts/turned-stud.png)으로 수정했다. [단조 휠](parts/na1-wheel.png)과 함께 도는 원판, 고정되는 [캘리퍼](parts/na1-brake.png)를 구분했다. 앞 205/50ZR15, 뒤 225/50ZR16, 전륜 [조향](parts/pearl-steer.png) ±35°, 상하 ±40 mm를 포함한 60개 배치에서 타이어와 차체가 닿지 않았다. |
| 시트와 문 | [등받이 안감이 보이던 상태](parts/leather-hem.png)에서 가죽면의 방향을 고치고 [주름과 봉제선](parts/ratchet-hem.png)을 다시 잡았다. [두 좌석](parts/pearl-pairseat.png), [문 안쪽](parts/pearl-card.png), [노출된 실내](parts/na1-occupied.png), [자세](parts/pearl-hip.png)와 [수동 콘솔](parts/na1-centre.png)에서 레버와 팔걸이 간격을 확인했다. |
| 조작계 | [6계기](parts/pearl-cluster.png) · [368 mm 휠](parts/na1-spokes.png) · [처음 가리던 눈금](parts/srs-through.png) · [수정 후](parts/na1-through.png). 휠 중심을 눈 앞 433 mm로 옮기고 계기를 낮췄다. 180 km/h에서 멈추는 바늘과 게임 속도 창은 분리했다. 보조계 네 개와 라디오·시계 숫자는 정적 장식이다. [손가락](parts/pearl-glove.png)과 [두 손](parts/na1-hands.png)이 놓인 상태로 [눈점](parts/na1-eye.png)에서 가장 가까운 천장 안감까지 147.25 mm다. |

## 실제 메뉴에서 본 것

M1 Max, Chrome 159.0.8154.113의 별도 프로필, WebGPU, 품질 설정, 1440 × 900, DPR 1에서 `/?seed=71`로 들어갔다. W로 출발한 다음 개발용 기록기와 주행 보조 입력을 썼다. 지점 70–83에서 가속을 떼고 104–117에서 55% 제동했다. 시간과 속도는 게임에서 읽었다. V로 시점을 바꿨다. 모든 회차에서 네 바퀴 접지와 충돌 0, ESC 일시 정지와 재개 뒤 R 복구, W 재출발을 확인했다.

| 화면 | 거리와 최고 속도 | 관찰 |
| --- | --- | --- |
| e73005c3 주간 | 412.7 m · 145.3 km/h | [중앙 미러](noon-hands.png)의 반사면을 지지대가 가렸다. [분리한 프레임](parts/sight-mounting.png)도 가운데 일부만 보였다. 미러 둘레 법선을 눈 쪽으로 돌리고 지지대를 반사면 뒤로 옮겼다. |
| 8ea60a22 주간 | 409.5 m · 145.4 km/h | [출발](sun-launch.png) · [132.8 km/h 부근 운전석](sun-hands.png) · [재가속](sun-wheel.png) · [제동](sun-braking.png). [지지대 수정](parts/na1-mounting.png) 후 미러 중앙에서 후방 차선이 이어진다. 덮개 각도는 0이다. |
| 8ea60a22 심야 | 409.3 m · 145.3 km/h | [가속](night-first.png) · [도로와 거울](night-eyes.png) · [미등](night-glass.png) · [윙과 양쪽 제동등](night-pedal.png) · [실내 복귀](night-view.png). 램프는 0.351 rad까지 열렸다. 야간 유리 아래 실내와 배기 근처 검은 살이 가장 어둡다. |

1→2단 7,575→5,216 rpm, 2→3단 7,574→5,618 rpm에서 왼손을 변속봉으로 보낸다. 두 번 모두 가장 가까운 표본의 손 기준점과 노브 중심 간격이 0으로 기록됐고 이어서 손이 돌아왔다. 최종 주간 72개, 심야 161개 운전석 표본에서 계기 표시와 조향각에 어긋남이 없었다. 모든 손가락의 충돌을 측정한 것은 아니다.

## 소리

[가로 배치 6기통 합성](../../../../../src/audio/motor/cross-chamber.ts)은 120° 간격의 펄스를 양쪽 뱅크에 번갈아 보낸 뒤 한 소음기와 좌우 출구로 잇는다. 좌석 뒤 흡기와 뒤 유리의 짧은 반사, 4,800 rpm에서 연결되는 흡기실, 개도에 따라 5,780–6,200 rpm 사이에서 바뀌는 고회전 음색을 분리했다. 전환의 히스테리시스와 반사 길이는 추정했다. 실제 ECU, 출력 곡선, 변속 로직은 구현 대상에서 제외했다.

독립된 브라우저를 음소거하고 Web Audio 출력 장치를 `none`으로 확인한 뒤 음악 없이 리미터 앞의 48 kHz 스테레오 신호를 기록했다. 게임 마스터는 0.65다. WAV에 끊긴 구간이 없었고 아래 192 kbps MP3 파일 세 개를 디지털로 청취했다. 물리 스피커는 사용하지 않았다. 수치는 원본 WAV 기준이다.

| 파일 | 크기 · 피크 | 들린 변화와 한계 |
| --- | --- | --- |
| [교정 전 주간 20.651초](noon-drive.mp3) | −20.6 LUFS · −13.7 dBTP | 5.261초와 9.181초에 높이가 두 번 꺾인다. 긴 고회전에서 한 음이 도드라져 단일 주기 성분을 낮추고 사이클별 편차와 압력 잡음을 늘렸다. |
| [최종 주간 19.157초](sun-drive.mp3) | −21.4 LUFS · −12.3 dBTP | 출발 저음에서 흡기음이 올라오고 4.920초와 8.419초에 짧은 충격 뒤 음이 낮아진다. 실내 전환 후 고음이 줄고 11.320–12.848초 관성 주행에서 얇은 잔음이 남는다. 15.099–16.469초 제동과 재가속 사이 소리의 두께가 달라진다. |
| [최종 심야 20.608초](night-drive.mp3) | −23.0 LUFS · −13.8 dBTP | 실내 저속의 작은 떨림, 5.808초와 9.448초 변속 충격, 추적 전환 직후 밝고 거친 소리 순이다. 12.368–13.800초 가속을 놓으면 잦아들고 재개 순간에 짧게 울린다. 15.949–17.389초에 마찰음이 섞인다. |

## 판정 범위

[기존 FH6 화면](../../78a/observations.md)의 FH-G·B에서 본 도장 반사와 어두운 렌즈, FH-D의 손과 노면 사이 시야, FH-C07과 야간 장면의 차체 아래 깊이를 비교했다. 이 차의 노란 후드는 넓게 한 톤으로 밝아지고 뒤 그릴은 플라스틱처럼 보인다. 바깥쪽 작은 계기 일부는 손과 림에 가린다. 긴 고회전의 일정한 윙 소리에는 합성 티가 남는다. 실차 음압, FH6 실기 동등성, 사용자 선호는 미확인이다.

실제 압축 원본의 조립과 운전자, 48 kHz 모터 관련 선별 테스트 9개와 두 TypeScript 구성, Ruff와 ESLint를 확인했다. 실제 진입마다 기존 UV 경고 세 건이 남았다. 차 ID, 입력, 타이어와 물리, 시점, 저장, 코스에는 변경이 없다. #417 네 번째 차량의 내부 시연까지다.
