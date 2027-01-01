# Schwedenkreuz에서 Aremberg 이탈까지 · #561 / #562

**v1.183.27 검수 후보** · 기준 main `dbb361bd73fa98f8fec2879b4506f54888401f18` · 실제 실행 [`0eaf688f6f8b20b788c521509a6940b8ec41b6d6`](https://github.com/SaehwanPark/drive-lets-drive/commit/0eaf688f6f8b20b788c521509a6940b8ec41b6d6). 독립 판정 전 병합 보류.

916번과 다음 굽이에서 앞쪽 수목의 흰 윤곽이 줄고 뒤의 낮은 능선은 보인다. Aremberg의 변화는 작다. #560과 같은 지형·광학식을 사용하되 정적 수목이 장면 안개 가중치의 첫 값을 계속 쓰는 경로를 고쳤다. [고정 시점의 진단과 재현 방법, 수치 정정, 지형 출처, 계약](diagnosis.md)을 함께 읽는다.

| 장면 | 최초 보관 | #557 | #560 | 이번 한 번의 주행 |
| --- | --- | --- | --- | --- |
| 916번 | [마루](../courses-416/ahr/day-cross.png) | [흰 수목과 진한 산][first] | [옅은 산 앞 흰 윤곽][cross] | [cross.png](cross.png) · 영상 11.16초 |
| 953번 부근 | — | — | [00305.jpg][motion] | [move.png](move.png) · 영상 14.84초 |
| 1131번 | [제동 전](../courses-416/ahr/day-brake.png) | [이전 산][first-brake] | [Aremberg][brake] | [brake.png](brake.png) · 영상 29.36초 |
| 완전 이탈 | — | — | 적용 중에 종료 | [exit.png](exit.png) · 영상 44.16초 |

[46.68초 무음 영상](passage.webm) · [화면별 거리·시점 전후](brackets.json) · [GPU와 광선](ubo.json) · [원기록](road.json.gz) · [해시](SHA256SUMS)

![916번 오르막 왼쪽 수관 위로 측량 기반 구릉이 보인다](cross.png)

## 화면에서 확인한 변화

- 왼쪽 풀밭과 수목 뒤로 완만한 산이 이어진다. 좌상단 원점, 반올림한 3×3 PNG 평균 sRGB에서 (380,282)의 보관판 → #557 → #560 → 이번 값은 214·221·225 → 213·220·224 → 212·220·224 → **158·171·179**다. 옆 (400,282)는 214·221·225 → 169·183·188 → **190·201·206 → 190·201·206**이다. #560에서 수관이 능선보다 밝았던 관계가 바뀌었다.
- #560의 305번째 JPEG와 같은 거리의 이번 294번째 JPEG에서 [고정 진단점](diagnosis.md)을 카메라 역회전·투영으로 추적했다. 화면 (524,264) 부근의 3×3 녹색 평균이 약 219에서 172로 낮아졌다. 11–17초 구간의 확인한 화면들에서 수관이 흰 덩어리처럼 보이지 않는다. 전경 풀밭이 나중에 이 지점을 가린다. JPEG·영상 압축과 렌더 시차가 있고, HUD의 다음 코너 표시도 달라 동일한 잎을 측광한 결과로 볼 수 없다. 안내 동작은 수정하지 않았다.
- Aremberg 왼쪽 (70,279)는 #560의 151·167·157에서 150·166·157로, (180,268)는 189·199·204에서 189·200·204로 바뀌었다. 150 표지와 도로 가장자리, 오르막 윤곽은 구별된다. 전경에 비해 낮은 산의 명암이 약하고 수목 열의 반복과 도로 끝의 밝은 안개가 남는다. 경작지나 수종까지 식별되지 않는다.
- 영상 1.40초 진입, 8.20초 완전 적용, 30.68초 감쇠 시작, 36.20초 이전 종료 부근, 40.76–41.96초 복원, 44.16초 교량을 대조한다. 확인한 표본에서 새 수평 벽·흰 윤곽·잔상이나 순간적인 경계는 찾지 못했다. 진입과 복원 때 마루·가까운 숲·교량이 원경을 가려 균일한 하늘 전체에서의 검증은 제한적이다. 표본 사이 순간 변화나 모든 방향의 가림, 실제 운전자의 체감은 미확인이다.

## 주행과 캡처 차이

Sae-Hwans-Mac-Studio-M1Max.local에서 2026-12-31 23:58:28.448–2027-01-01 00:01:06.347 EST에 출발 대기부터 종료까지 기록했다. 격리 Chrome 159.0.8154.113, WebGPU quality 1440×900 DPR1. Playwright로 `/?seed=20261219`의 실제 메뉴에서 서킷 주행 → 타임 어택 → 02 Nordschleife → Skycrest GT-32 → 낮을 선택해 기본 추적으로 주행했다. 설정의 음량 값은 유지하고 Chrome `--mute-audio`와 AudioContext `sinkId.type=none`(48 kHz, 2채널)을 동시에 적용했다. [실행 환경·메뉴·오디오·저장·마커](session.json)에 기존과 같은 UV 누락 경고 세 건이 있다.

게임의 표준 패드 입력 경로에 [Driver](../../../../dev/circuit/driver.ts) 인수 71을 사용했다. 유효 입력과 연결, 전진, 충돌·트랙 무효·리셋을 함께 감시했다. 주행 틱 1–18893이 모두 있고 패드 읽기 12422회, 최대 6틱 간격이다. 가속이나 제동 요구가 0.12를 넘는데 둘 다 0으로 수신된 틱은 없다. 전 틱 아스팔트·네 바퀴 접지, 충돌 0, 무효·자세 재설정 없음. 4040.516 m에서 Esc 메뉴를 확인하고 종료했다. 격리 저장소의 면허·선택 차량·보유 차량·업그레이드 투영값은 전후 모두 빈 객체였다.

| 요청 | 틱 전후 | 진행 m 전후 | 직전 km/h · 수직 화각 | #560 대비 차량 m · 눈 m · 각도 · km/h |
| --- | --- | --- | --- | --- |
| cross | 14635–14669 | 2938.527–2946.351 | 99.831 · 63.796° | 0.096 · 0.100 · 0.056° · −0.133 |
| move | 15075–15107 | 3057.334–3065.823 | 115.228 · 64.805° | 0.306 · 0.299 · 0.017° · +0.199 |
| brake | 16819–16853 | 3628.717–3636.971 | 106.840 · 64.261° | 0.123 · 0.120 · 0.036° · −0.049 |
| exit | 18591–18619 | 3970.123–3975.257 | 76.718 · 61.912° | 비교 없음 |

PNG는 정지시키지 않고 브라우저 요청 전후를 재었다. 직전값은 합성 틱을 확정하지 않는다. move 비교만 #560의 00305.jpg 메타데이터 시각과 가장 가까운 렌더 기록(15076틱, 3057.640 m)을 썼다. 이번에도 같은 기준으로 00294.jpg가 15075틱에 가깝다. [#560 주행 영상][old-video]과 [보관 원본 해시 및 리비전][archive]을 참조한다. 최초 보관판 `4c50e4bc123b19ff7cf4430e33166f8fb36ac9e1`은 운전석을 거쳐 2523 m에서 추적으로 복귀했고 이후 수목·HUD 등이 변경됐다. #557 실행은 `da99d822ef97e66d5771524aedfb18a9687ca204`이다. 두 판과 이번의 직전 차량 위치 차이는 각각 916번 0.322/0.276 m, 1131번 0.142/0.155 m다. 현재 main 별도 주행은 하지 않았다.

## 실제 GPU 가중치와 가림

[관측 코드](observe.js.txt)는 주 장면 WebGPUBackend.draw에서 해당 개체의 바인딩과 weight 노드 ID를 대조한다. 이번 실행은 render 그룹의 float 인덱스 35(140바이트)였다. Three의 UNIFORM 버퍼는 COPY_SRC가 없다. 주 화면 제출 직후 JS 복원 전에 같은 큐에서 해당 버퍼를 읽기 전용 `array<vec4<f32>>`로 바인딩해 별도 STORAGE에 복사하고 스테이징 버퍼의 mapAsync로 확인했다. 게임 버퍼·가시성·렌더 호출 횟수는 변경하지 않는다. 이것은 제출 뒤의 메모리값이며 개별 프래그먼트의 연산 결과는 아니다.

| 진행 m | GPU 가중치 | 확인 |
| --- | --- | --- |
| 2580.095 | 0 | 진입 전 |
| 2655.317 / 2720.176 | 0.080892 / 0.441507 | 진입 |
| 2850.551 / 2938.065 / 3057.867 / 3628.222 | 모두 1 | 완전 적용 |
| 3780.329 / 3830.257 / 3895.262 | 0.576266 / 0.271745 / 0.007864 | 감쇠 |
| 3930.203 / 3990.319 | 모두 0 | 완전 이탈 후 |

12개 시점의 sky, 일반 spruce·birch, 별도 Foxhole Beech·Bough, 적용 중의 outer에서 JS 가중치를 float32로 변환한 값과 CPU·GPU가 모두 일치했다. 개체명별 69건 중 네 수목명은 한 버퍼 라벨을 공유한다. 시점 안에서 같은 라벨을 한 번만 세면 합계 33건이다. 계측 오류는 없었다.

- 중복 틱·시점을 뺀 9444개 렌더 기록에서 원경은 2616.837–3910.236 m 사이 연속 2360개다. 2840.011–3667.371 m에서 1이었다. 기록 간 최대 변화는 0.003534 미만이다. 마지막 양수는 18189틱의 2.60×10⁻⁸이다. 18191틱 3910.506 m부터 18893틱 4040.516 m까지 352개는 0이며 원경 제출이 없다. #560은 약 0.272에서 끝났다.
- 주 시점의 전방 깊이는 0.2–960 m, 전역 안개 끝은 707 m 그대로다. 원경은 960–12000 m다. 2360개 기록에서 위치·회전 차이는 0, 투영행렬 X/Y 배율 차이의 노름은 5×10⁻¹⁶ 미만이다. 돔 중심과 눈 위치는 12개 관측에서 일치한다. GPU 깊이 버퍼를 직접 읽지는 않았다.
- 주 장면 호출은 중복 포함 9454회였다. 주행 프레임 시작의 가중치 잔류와 호출 후 복원 오류는 각각 0건이다. [제어부](../../../../src/renderer/renderer-controller.ts)는 반사·실내 미러를 먼저 그린다. 북쪽 지형의 두 측량 자료가 있고 groundCorner=0일 때만 horizon을 구성하며 운전 중 한낮 추적이고 결과·후방 화면이 아닐 때만 [renderValley](../../../../src/renderer/city-sky.ts)를 호출한다. finally에서 가중치·변위·숨김 목록·외곽 메시·돔 순서를 복원하고 [오프스크린 제출](../../../../src/renderer/create-renderer.ts)은 표적을 복원한다. 관측한 API에서 다른 표적·장면 호출은 0이다. 내부 그림자까지 추적하지 않았다. 거울·반사·타 시점·다른 시간대·다른 코스 실화면은 검증하지 않았다.

### 같은 제출에서 확인한 광선

주 장면을 그린 직후 캔버스에서 읽은 3×3 평균과 같은 중심 픽셀의 원경 표적을 묶었다. 원경 표적은 선형 RGB와 half float 광로 r(m)를 저장한다. 전방 깊이 D는 같은 방향의 D/r로 환산한다. 아래 T는 기록으로 계산한 광학식의 투과도다.

| 틱 · 픽셀 | 가까운 Bough 868의 D / r · T | 뒤쪽 측량면 D / r · T | 캔버스 RGB | 옆 픽셀 RGB |
| --- | --- | --- | --- | --- |
| 14633 · (380,282) | 848.170 / 957.467 · 0.60946 | 2942.79 / 3322 · 0.39302 | 158·171·179 | (400,282) 192·202·207 |
| 15077 · (524,264) | 788.690 / 843.714 · 0.61869 | 4748.70 / 5080 · 0.28863 | 158·171·178 | (511,258) 197·207·211 |

두 광선에서 CPU상 가장 가까운 삼각형 번호는 485이고 UV는 각각 (0.583616,0.132731), (0.777010,0.589449)다. Bough만 교차 검사했으며 각각 4개와 5개의 교차점이 있었다. 알파 검사·다중 표본 가림을 거친 최종 삼각형 ID는 모른다. 옆 픽셀에는 Bough 교차가 없었다. 15077틱 (544,264)는 더 가까운 초지색 136·146·72다. Aremberg 16817틱의 (70,279), (180,268)에서도 Bough 교차가 없고 각각 147·164·154, 189·199·204였다. 이 시점들의 캔버스 수치와 별도 PNG의 촬영 시점은 다르다.

## 기록 확인과 재현

1. 저장소 루트에서 `shasum -a 256 -c docs/data/av/ahr-weight/SHA256SUMS`로 검사한다. `gzip -dc docs/data/av/ahr-weight/road.json.gz | shasum -a 256`의 결과는 `52b8c7020f97618e2d66a457d5cc344ea95d88bf96b2ff25382cfd9437d67212`이다. frames의 cam은 세로 화각·눈 xyz·회전 xyzw다. inputs의 0, 4, 5, 9, 11, 12, 17, 18, 20–25열(0부터)은 틱, 가속, 제동, 충돌, 조향, 접지 수, 무효, 노면, 진행 m, 패드 가속·제동·축, 상태, 연결이다.
2. [CDP 메타데이터](frames.jsonl.gz)의 timestamp×1000과 가장 가까운 frames.at으로 대조한다. [색인](index.csv)은 원본 JPEG ID·시각·영상 위치·유지 길이·SHA-256을 담는다. CDP에서 세 번째마다 요청한 926개를 전부 유지했다. 최초 인코더가 586·587번의 수신 순서 역전을 감지하고 쓰기 전에 멈춰, 동일 기록을 타임스탬프로 안정 정렬했다. 정렬 후 최대 간격 약 150 ms, 기록 길이 46.648초다. 영상은 무음 VP9 원 해상도이며 각 표본을 40 ms 단위로 유지했다. 색인의 해시는 손실 재압축 전 JPEG에 해당한다. 원 JPEG 묶음은 지정 M1의 artifacts/av/ahr-weight-561.rKap9U/day/frames 아래 검수용으로만 보존했다.
3. [#560 계측기][driver]와 [인코더][encoder]에 [주행 차이](drive.mts.patch), [정렬 차이](encode.py.patch)를 적용하면 실행에 쓴 도구를 복원할 수 있다. 아래는 기록 복구 예시다. 계측기와 관측기 해시는 session.json의 origin에 있다. 인코더 해시는 `2f5449524c4cdf889dd84d2bf0dec9cb9a3c98219119fc154cfa2abe74d6de42`다.

```sh
e=docs/data/av/ahr-weight
fresh=$(mktemp -d artifacts/av/ahr-repro.XXXXXX)
old=117b661c664765fcd635121b3b2dd78be30e2af2
git show "$old:docs/data/av/ahr-air/drive.mts.txt" > "$fresh/drive.mts"
git show "$old:docs/data/av/ahr-air/encode.py.txt" > "$fresh/encode.py"
patch -s "$fresh/drive.mts" < "$e/drive.mts.patch"
patch -s "$fresh/encode.py" < "$e/encode.py.patch"
cp "$e/observe.js.txt" "$fresh/observe.js"
shasum -a 256 "$fresh/drive.mts" "$fresh/observe.js" "$fresh/encode.py"
```

별도 재현을 승인받은 경우에만 지정 호스트와 원래 저장소 경로의 깨끗한 실행 커밋에서 복원한 drive.mts의 경로 문자열 `artifacts/av/ahr-weight-561.rKap9U`를 위 fresh 값으로 모두 바꾼다. 이때 도구 해시가 달라진다. `pnpm exec tsx "$fresh/drive.mts"`와 `python3 "$fresh/encode.py" "$fresh/day" /path/to/ffmpeg`로 새 폴더에 기록한다. 포트 58561과 호스트·커밋·음소거·제어 가드는 유지한다. 이번에는 재주행하지 않았다.

미채택 시 이 브랜치의 실행 커밋을 병합하지 않고 #558 자료를 포함한 기준 main을 유지한다. 반영 후 되돌릴 때는 실행 커밋의 변경 전체를 되돌린다. weight만 되돌리면 #560의 결함이 돌아온다. 80L과 #493/#497/#500의 보류는 유지한다.

[first]: https://github.com/SaehwanPark/drive-lets-drive/blob/1191e0882c89512d7d18b9a4e7ca5401566e7979/docs/data/av/ahr-ridge/cross.png
[first-brake]: https://github.com/SaehwanPark/drive-lets-drive/blob/1191e0882c89512d7d18b9a4e7ca5401566e7979/docs/data/av/ahr-ridge/brake.png
[cross]: https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/cross.png
[motion]: https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/00305.jpg
[brake]: https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/brake.png
[old-video]: https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/passage.webm
[archive]: https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/archive.csv
[driver]: https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/drive.mts.txt
[encoder]: https://github.com/SaehwanPark/drive-lets-drive/blob/117b661c664765fcd635121b3b2dd78be30e2af2/docs/data/av/ahr-air/encode.py.txt
