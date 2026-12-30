# 79A · 대표 트림과 실차 제원의 적용 범위

[#460 사양·계측·기록 경계](phase79a-contract.md) · [현재 물리 기준선](phase79a-audit.md) · [계측](phase79a-measurement.md) · [기록](phase79a-records.md)

**선택한 트림에 무엇이 달렸는지와 게임에서 무엇을 계산하는지를 따로 읽는다.** 2026-12-30 UTC 대조. 아래 자료는 동일 연식·시장·트림의 사양 근거다. 개별 차량 실측, 장착 인증, 게임의 목표 랩이나 사용자 체감은 확인하지 않았다.

- **P** 제작사 원문·공식 규정표 등에서 해당 열 확인. **M** 당대 기술서·제원표·형식자료의 외부 전재본. **T** 원자료의 제3자 번역으로 원문 판독에 제한. **S** 2차 자료 또는 다른 사양에서 온 간접 근거. 자료 수준은 해당 셀 전체에 적용하고 예외는 따로 표기한다. 같은 자료를 옮긴 사이트 수를 독립 증거 수로 세지 않는다.
- **G** v1.171.0 순정 값 또는 그 계산값. **가정**은 민감도만 보는 범위다. **?** 해당 기준에서 미확인이라 입력을 보류한다. **—** 그 축으로 구동하지 않거나 해당 사양에 적용하지 않는다. 원문의 무표기는 ‘장착 확인 안 됨’까지만 말해 준다.
- 질량은 kg, 외곽은 길이×폭×높이, 축거·윤거는 mm, 타이어와 축중의 순서는 앞 / 뒤다. 차량중량·총중량·건조·한 명 탑승은 서로 교체하지 않는다. 축중은 정지 상태의 질량 상당량이고 동적 타이어 하중은 N이다.

## 내연기관 7대

일본 판매형 5MT 여섯 대와 스위스 인도형 5MT 한 대를 기준으로 삼는다. 옵션으로 중량이나 기구가 바뀌는 차량은 별도 조건이다.

| ID · 대상 · 근거 | 질량과 정적 축중 | 외곽 · 축거 · 윤거 | 타이어 |
| --- | --- | --- | --- |
| ff_compact · 1991.09 E-EG6 Civic SiR 3도어 [P](https://www.honda.co.jp/factbook/auto/CIVIC/19910910/cv91-028.html) | P 차량 1040 · ? | P 4070×1695×1350 · 2570 · 1475/1465 | P 195/55R15 |
| ae86 · 1983.05 E-AE86-FCMVF Sprinter Trueno 3도어 GT APEX [P](https://www.toyota.co.jp/jpn/company/history/75years/vehicle_lineage/car/id60009032/) | P 차량 940 · 총 1215 · ? | P 4205×1625×1335 · 2400 · [S 1355/1345](https://www.tc-v.com/specifications/toyota/sprinter%2Btrueno/gt_apex_3door_mt_1.6/18990/) | [S 185/70HR13](https://response.jp/assistance/catalog/model/TO/S083/F001/M001/G001/) |
| nsx · 1990.09 E-NA1 NSX [P](https://www.honda.co.jp/factbook/auto/NSX/19900913/ns90-036.html) | P 차량 1350 · [P 1인 승차 42/58%](https://www.honda.co.jp/factbook/auto/NSX/19900913/ns90-011.html) · 공차 ? | P 4430×1810×1170 · 2530 · 1510/1530 | P 205/50ZR15 / 225/50ZR16 |
| r32 · 1989.08 E-BNR32 Skyline GT-R [P](https://www.nissan-global.com/EN/HERITAGE_COLLECTION/skyline_gt-r_1989.html) | P 공차 1430 · ? | P 4545×1755×1340 · 2615 · 1480/1480 | P 225/50R16 |
| gc8 · 1999.09 GF-GC8 Impreza WRX STi Version VI 일반 4도어 [SUBARU 4501121](https://ucar.subaru.jp/php/catalog/grade.php?cat_id=4501121) · [T](https://www.nengun.com/oem/subaru/impreza-wrx-gc8/impreza-wrx-september-1999-brochure) | T 차량 1270 · 총 1545 · ? | T 4350×1690×1405 · 2520 · 1470/1460 | T 205/50R16 |
| evo6 · 1999.01 GF-CP9A Lancer Evolution VI GSR SNGF 052 [M 8-4~6](https://manuals.plus/m/d24a6d7bad632eb4a9d4e78f64d4cfe51a07e04eac3ff028f862a2a1c487f717.pdf#page=4) | M 차량 1360 · 820/540 · 앞 60.294% | M 4350×1770×1415 · 2510 · 1510/1505 | M 17인치 · [S 225/45ZR17](https://www.goo-net.com/catalog/MITSUBISHI/LANCER/4003219/) |
| rr_classic · 1992 964 Carrera RS 3.6 Basic C10 [M 1P5049](https://typenscheine.ch/en/Info/1P5049-PORSCHE911CarreraRS) | P DIN 1220 · M 공차 490/730 · 앞 40.164% | M 4275×1652×1270 · 2272 · 1379/1380 | M 205/50ZR17 / 255/40ZR17 |

### 크랭크 정격과 감속

순서대로 토크 kgf·m(별도 표기 시 Nm), 출력 PS(별도 표기 시 kW), 각각의 rpm이다. 1 kgf·m = 9.80665 Nm, 1 PS = .73549875 kW. 다른 측정 규격의 출력과 중간 회전수 곡선, 전달 효율을 임의 환산하지 않는다. 전진·후진은 비의 크기다. 후진 부호는 한 번만 적용한다. 앞 표와 같은 근거를 사용하고 추가 출처는 해당 행과 아래 판독에 적었다.

| ID · 배치 | 정격 토크 / 출력 | 전진 1→5 | 후진 / 종감속 |
| --- | --- | --- | --- |
| ff_compact · 앞 가로 B16A | P 16@7300 / 170@7800 | P 3.230 · 2.105 · 1.458 · 1.107 · .848 | P 3.000 / 4.400 |
| ae86 · 앞 세로 4A-GEU | [P 15.2@5200 / 130@6600](https://www.toyota.co.jp/jpn/company/history/75years/vehicle_lineage/car/id60009026B/news/60009026B.pdf#page=8) | S 3.587 · 2.022 · 1.384 · 1.000 · .861 | S 3.484 / 4.300 |
| nsx · 뒤 차축 앞 가로 C30A | P 30@5400 / 280@7300 | P 3.071 · 1.952 · 1.400 · 1.033 · .771 | P 3.186 / 4.062 |
| r32 · 앞 세로 RB26DETT | P 353 Nm@4400 / 206 kW@6800 | [T 3.214 · 1.925 · 1.302 · 1.000 · .752](https://www.nengun.com/oem/nissan/skyline-gt-r-bnr32/skyline-gt-r-august-1989-brochure) | T 3.369 / 4.111 · [S 대조](https://www.goo-net.com/catalog/NISSAN/SKYLINE/1501472/) |
| gc8 · 앞 세로 수평대향 EJ20 | T 36@4000 / 280@6500 | T 3.166 · 1.882 · 1.296 · .972 · .738 | T 3.333 / 4.444 |
| evo6 · 앞 가로 직렬 4G63 | M 38@3000 / 280@6500 | M 2.785 · 1.950 · 1.407 · 1.031 · .761 | M 3.416 / 4.529 |
| rr_classic · 뒤 차축 뒤 M64/03 | M 325 Nm@4800 / 191 kW@6100 | M G50/10 3.154 · 1.895 · 1.407 · 1.086 · .868 | M 2.857 / 3.444 |

### 차동과 토크의 경로

| ID | 앞 | 앞뒤 연결 | 뒤 |
| --- | --- | --- | --- |
| ff_compact | [P 점성 LSD는 제조사 옵션 ◎](https://www.honda.co.jp/factbook/auto/CIVIC/19910910/cv91-027.html). 기본 SiR에 추가 잠금 생략 | — | — |
| ae86 | — | — | ? 이 트림의 기본 LSD 장착과 잠금률 미확인. 생략 |
| nsx | — | — | [P 5MT·4AT 변속기 내장 LSD](https://www.honda.co.jp/factbook/auto/NSX/19900913/ns90-018.html). 좌우 회전차에 대한 복원 작용, 지도 ? |
| r32 | ? 형식 생략 | P ATTESA E-TS · T 후륜 기반, 유압 다판 클러치로 앞 0–50%, 휠속·횡가속 이용 | T 토크 감응 기계식 LSD. [당시 카탈로그](https://www.nengun.com/oem/nissan/skyline-gt-r-bnr32/skyline-gt-r-august-1989-brochure)의 Super HICAS는 별도 조향 기구, G 생략 |
| gc8 | S 오픈 잠정. 앞 LSD 생략 | T 베벨 센터, 명목 50:50, 앞뒤 속도차 제한용 점성 LSD | T 토크 감응식 Sure-Trac |
| evo6 | M 헬리컬 LSD 장착 표기 없음. 추가 잠금 생략 | M 센터 차동 + VCU. 실제 비율·결합곡선 ? | M 기본 AYC, 유압·제어 지도 ? |
| rr_classic | — | — | M 토크 감응 LSD. 가속·감속 양쪽의 잠금 특성은 별도 취급 |

추가 잠금 생략 시 게임 근사는 기본 대칭 요구로 표시한다. 바퀴 속도·반력 제약까지 만족하는 이상 오픈 디퍼렌셜이나 실차의 미장착 증명으로 간주하지 않는다.

### 어떤 근거가 결정을 바꾸었나

**AE86** · [1983-05-12 Toyota 발표 원표 PDF 13쪽 하단](https://www.toyota.co.jp/jpn/company/history/75years/vehicle_lineage/car/id60009026B/news/60009026B.pdf#page=13)의 3도어 GT APEX 5MT E-AE86-FCMVF 열에서 車両重量 940과 車両総重量 1215를 함께 읽을 수 있다. 275 kg 차이는 정원 5명으로 나누면 55 kg씩이다. 파워스티어링 +10, 선루프 +15는 별도 각주다. [75년사 영문 표](https://www.toyota-global.com/company/history_of_toyota/75years/vehicle_lineage/car/id60009032/)는 1215를 Curb mass로 기재했으나 두 행이 살아 있는 출시 표를 우선해 **차량 940**을 유지한다. 토크는 같은 발표 8쪽 FR 엔진 세로쓰기와 Response를 대조했다. 연식별 출력 측정 조건을 맞추지 않은 절대 가속 환산은 보류한다.

- [TCV](https://www.tc-v.com/specifications/toyota/sprinter%2Btrueno/gt_apex_3door_mt_1.6/18990/) 전장 4180은 다른 두 자료와 충돌해 제외한다. [CUSCO 표 2쪽](https://www.cusco.co.jp/en/pdf/Differential%20Final%20Gear%20Set%20Letter.pdf#page=2) AE86 순정 행과 [FIA 5180 7쪽](https://historicdb.fia.com/sites/default/files/car_attachment/1601065801/homologation_form_number_5180_group_a.pdf#page=7)의 Corolla 1600 GT 3도어 변속비가 기존 G의 근거다. 출시 표의 4.100은 별도 종감속 사양이다. 같은 내수 Trueno 출고 조합의 직접 증거가 부족해 표의 비는 S로 남긴다.

**GC8** · [SUBARU 9월 발표](https://www.subaru.co.jp/news/archives/99_7_9/09_06.htm)와 4501121로 대상을 한정했다. [99A-37 (99.9) 영문 전재](https://www.nengun.com/oem/subaru/impreza-wrx-gc8/impreza-wrx-september-1999-brochure) 6쪽은 typeRA STi·typeR STi를 제외한 5MT의 센터가 속도차에 따라 앞뒤 배분을 바꾼다고 설명한다. 8쪽과 일반 세단 장비 목록은 뒤 Sure-Trac의 캠 마찰과 가감속 작용을 기술한다. R·RA STi의 DCCD와 별도 기계식 뒤 LSD를 가져오지 않는다. 16쪽 사양 첫 열을 사용했다. 번역 본문을 읽었고 일본어 원본 확대 판독은 하지 못했다.

- [GC8G4ED 대응표](https://legacypic.uk/car/specs.php?id=1665) → [TY754VBAAA](https://legacypic.uk/transmission/search.php?type=ty754vbaaa)와 [변속기표 3쪽](https://wiki.24subaru.ru/images/8/87/SubaruTransmissionsSpecs.pdf#page=3)의 앞 오픈 표기는 S다. 형식표의 단위·시험 조건이 불명확한 잠금 수치를 Nm 지도로 바꾸지 않는다. [11월 발표](https://www.subaru.co.jp/news/archives/99_10_12/11_29.htm/)의 앞 헬리컬 LSD는 typeRA STi Limited 장비다. 9월 일반형에 적용할 근거가 없다. [앞 750 / 뒤 500 kg인 예](https://www.kougu-damashii.jp/page/119)는 E-GC8 자동변속 1250 kg 차량이므로 GF-GC8 5MT의 앞 비를 정하는 데 쓰지 않았다.

**CP9A** · [Mitsubishi N9806CNCP9-A, 1999.03, 서문·0-2](https://www.tuningevo.club/manuals/EVO_6/1999_Lancer_Evo_6_Technical_Infomation_Manual.pdf)에서 SNGF가 GSR이고 SNDF는 RS다. [8-5 표](https://manuals.plus/m/d24a6d7bad632eb4a9d4e78f64d4cfe51a07e04eac3ff028f862a2a1c487f717.pdf#page=5)의 052는 AYC(C) 포함, 선루프(S) 제외다. 총중량 915+720=1635와 056 선루프 차량 830+550=1380을 제외했다. 8-6의 4.529에는 뒤 차동과 트랜스퍼의 비를 연이어 곱하지 않는다.

- [8-8 장비표 원면](https://manuals.plus/m/d24a6d7bad632eb4a9d4e78f64d4cfe51a07e04eac3ff028f862a2a1c487f717.pdf#page=8)의 병합 셀과 기호를 확인했다. 센터+VCU 양쪽 ●, AYC GSR ●, 앞 헬리컬·초근접 5MT 묶음은 RS △와 GSR 빈칸, 뒤 기계식 LSD는 RS ●다. 생산 시기에 따라 사양이 달라질 수 있어 1월의 개별 차대까지 단정하지 않는다.
- [정비서 22B-3](https://www.jdmfsm.info/Auto/Japan/Mitsubishi/Lancer%20Evolution/CN9A%20CP9A%20Lancer%20Evolution%20IV%20V%20VI%20%281998-1999%29/1999%20Lancer%20Evolution%20VI%20CP9A%20Workshop%20Manual/EV6_XE22B.pdf#page=3)의 W5M51-2-X6A4와 X6A8은 모두 기어 조합 A·종감속 4.529인데 앞 LSD 표기가 서로 다르다. 같은 기어비만으로 장비를 추정하면 이 반례를 구분하지 못한다. [제조사의 AYC 설명](https://www.mitsubishi-motors.com/jp/newsroom/stories/sawc_history1/index.html)은 뒤 좌우 구동력 차의 원리만 뒷받침한다. RS·TME·[VII에서 처음 등장한 ACD](https://www.mitsubishi-motors.com/jp/newsroom/stories/sawc_history2/index.html)·Super AYC는 제외한다.

**964** · [기준차 라벨과 트림](data/av/cars-417/rr_classic/reference.md)의 964 360, M64/03, G50/10, C10에 맞춘다. [Porsche DIN 70020 표 4.20](https://files.porsche.com/filestore/download/germany/none/clubs-clubsport-downloadrules-gewicht-92-05/default/306f584b-e68a-4ee1-8185-44d991b88ad4/Klasse-2-Porsche-911-bis-911-GT-2-Modelljahre-1992-2005.pdf#page=1)의 1992 RS와 스위스 1P5049 Basisversion의 공차 합계가 1220으로 일치한다. 스위스 표의 65/75는 더하면 555/805가 되는 추가분이다. 앞뒤 비율로 쓰지 않는다. [판매처 기술표의 공차 1230](https://motorlegenden.de/autos/porsche-911-964-carrera-rs-3-6/)과의 조건 차이는 미확인이다. 이 표의 6200 rpm보다 스위스 형식표와 [기본형 비교표 3](https://www.carreracupusa.com/_files/ugd/18d3b8_1da6f5631d474a5eaacd144f5771fb9e.pdf#page=22)이 일치하는 6100 rpm을 채택한다.

- [정비서 1992판 30-0205·39-210a](https://www.5021.tips/ujanja/DOWNS/Porsche-911-2Carrera-964-Workshop-Service-Manual-_-1989-1993-%5BChassis_-964%5D964%20Volume%202.pdf#page=155)에서 G50/10의 2단 잇수 36/19 ≈ 1.895와 RS 전용 토크 감응 LSD를 확인했다. [Gagnon 표 4와 다음 쪽](https://www.carreracupusa.com/_files/ugd/18d3b8_1da6f5631d474a5eaacd144f5771fb9e.pdf#page=23)의 1.695는 기각한다. 같은 2차 자료의 가속/타력 잠금 계수 20/100%를 좌우 토크 분배나 잠금 Nm로 직입력하지 않는다. Touring·Cup·RS America는 제외한다.

## 전동 3대

대상은 북쪽 코스 기록 사양이다. 기본차 발표치와 기록 당시 탑승·캠버·공력 설정을 구분한다. 세 대 모두 기록 당시 정적 축중, 배터리 무게·좌표, CG 높이, 각 관성, 실제 감속 효율·전개 지도와 초기 SOC는 **?**다. 모터의 앞뒤 구동은 기계식 센터의 증거가 아니다.

| ID · 주행일 · 대상 | 질량과 외곽 · 축거 · 윤거 | 앞 / 뒤 구동과 회수 |
| --- | --- | --- |
| idr · [2019-06-03 ID.R](https://www.volkswagen-newsroom.com/en/press-releases/605336-minutes-volkswagen-idr-sets-new-electric-record-on-the-nuerburgring-5045) | [P 북쪽 발표판 12·18–19쪽](https://cdn.uc.assets.prezly.com/70a897bb-dc5d-40cd-ad65-3f1aa4ff8b8e/-/inline/no/20190424_IDR_Booklet_Weltpremiere_en.pdf#page=18) 운전자 포함 1100 미만 · 5219×2350×979 · 2850 · 1600 단일 표기. Potenza 330-40/18 | P 축당 모터 하나, 합계 500 kW·650 Nm, 능동 배분. 앞뒤 배분율·축별 감속비·좌우 차동 형식 ? |
| one · [2024-09-23 AMG ONE Race Plus](https://media.mercedes-benz.com/en/article/0712ea57-61cf-4ff0-9585-5cd0ed2bee5e) | [P 2022 양산 제원](https://media.mercedes-benz.com/en/article/ef49f7a6-e738-4716-a6da-2dcf5a7fd931) DIN 1695 · 4756×2010×1261 · 2720 · 1721/1669. 285/35ZR19 / 335/30ZR20 | P 앞 2×120 kW 독립 감속·좌우 제어와 회생 / 뒤 V6 422 kW와 크랭크 120 kW, 자동화 7MT 내장 잠금 차동. 계 782 kW, 터보축 약 90 kW는 별도 |
| evo · [2018-06-29 919 Hybrid Evo](https://newsroom.porsche.com/en/motorsports/porsche-919-hybrid-evo-record-nuerburgring-nordschleife-5-minutes-19-seconds-55-timo-bernhard-15752.html) | [P 당일 6–7쪽](https://newsroom.porsche.com/dam/jcr%3Ab4b6ad19-6a02-43ea-9f92-e6da83c84fe2/M18_2693_de.pdf#page=6) 건조 849 · 5078×1900×1050 · ? · ?. 앞뒤 310/710-18 | [P 보조 시 앞 모터와 순차 7단](https://newsroom.porsche.com/en/motorsports/porsche-919-hybrid-evo-top-5-series-technical-check-16834.html), 독일어 원표 앞 440 PS / 뒤 V4 720 PS. 앞 회생과 배기 회수 분리. 좌우 기구와 기어별 비 ? |

- **ID.R** · [VW 전기 담당자 발언](https://www.racetechmag.com/2019/05/volkswagen-charges-to-setting-records-at-the-nurburgring-nordschleife/)에 따르면 운전자 옆과 모노코크 뒤 두 묶음이고 양축 모터가 제동에 참여한다. [현장 기사 S 43 kWh](https://arstechnica.com/cars/2019/05/vws-record-breaking-electric-car-takes-on-worlds-scariest-racetrack-nurburgring/)는 팩 용량 보도, [VW 24.7 kWh](https://www.volkswagen-newsroom.com/de/pressemitteilungen/effizienzrekord-in-der-gruenen-hoelle-die-wegweisende-runde-des-volkswagen-idr-auf-der-nordschleife-in-zahlen-5220)는 한 번의 주행 사용량이다. 양산차 배터리 자료와 섞지 않는다. 북쪽 발표판의 약 10%는 소요 에너지 중 회수 **목표**다. 윤거 1600은 G 1932보다 332 mm 좁다. 어느 축의 실제 타이어 중심에 해당하는지 추가 확인 전까지 물리·가이드 교체를 보류한다.
- **ONE** · 위 양산 사양표의 전진 1→7은 **12.803 · 9.267 · 7.058 · 5.581 · 4.562 · 3.878 · 3.435**, 후진 **14.599**다. 종감속 분해는 ?다. 일단 전체 비로 해석하면 공칭 뒤 반경 .3545 m, 무슬립 352 km/h에서 7단 약 9047 rpm으로 정격 9000 부근이다. 여기에 G 종감속 4.1을 또 곱하면 한계 11000을 크게 넘는다. 이는 해석에 대한 계산 검산이다. 앞 모터 감속비는 별개다. 배터리는 앞축 뒤 바닥, 공표 8.4 kWh다. 일상 조건 제동 에너지 회수 최대 80%를 매 틱 효율로 대입하지 않는다. 기록 때 Race Plus 차고 변화 −37/−30 mm를 CG 이동량으로 쓰지 않는다.
- **919** · 종전 경기차 888 kg, 연료탱크 용량, 다른 대회의 랩당 에너지를 기록 당시 질량·가용 kWh로 옮기지 않는다. 제동에 의한 요 제어는 전륜 발전과 분리한다. 배터리의 실제 배치와 좌우 구동력 제어 지도는 이 사양에서 확인하지 못했다. `evo6`와 키가 다르다.

## G · 동결한 게임 사양

[일반](../src/shared/presets.ts) · [스포츠](../src/shared/mountain-cars.ts#L212) · [Legends](../src/shared/circuit/legends.ts). e4fe7ba0의 `mountainPreset(id)`와 `wheelHalfTrack(p,0/2)×2`, `wheelRadius(p,0/2)`로 대조했다. **이 절의 모든 값은 G**다. 앞 정적 하중비는 `(rearAxleZM − comOffsetZM) / (frontAxleZM + rearAxleZM)`의 기하 계산이며, 구동 비율·제동 배분과 구분한다. h는 [하중 이동용 높이](../src/physics/vehicle-rig.ts#L1097)다. 요 관성은 [충돌 상자식](../src/physics/vehicle-rig.ts#L2599)의 계산값이다.

| ID | kg · 앞 % · h m | 축거 · 윤거 mm | 반경 mm | 요 관성 kg·m² | 앞 제동 % · μ · 구동 효율 |
| --- | --- | --- | --- | ---: | --- |
| ff_compact | 1220 · 57.031 · .56 | 2560 · 1560/1560 | 320 | 2091.84 | 68 · 1.06 · .90 |
| ae86 | 940 · 53 · .48 | 2400 · 1350/1350 | 294.6 | 1512.34 | 62 · .99 · .88 |
| nsx | 1350 · 42 · .46 | 2530 · 1510/1530 | 293/315.7 | 2447.54 | 51 · 1.09 · .90 |
| r32 | 1430 · 59 · .51 | 2615 · 1480/1480 | 315.7 | 2687.23 | 68 · 1.07 · .86 |
| gc8 | 1270 · 59 · .49 | 2520 · 1465/1465 | 305.7 | 2189.66 | 68 · 1.09 · .86 |
| evo6 | 1360 · 60 · .53 | 2510 · 1507.5/1507.5 | 317.15 | 2374.63 | 68 · 1.12 · .86 |
| rr_classic | 1260 · 39.370 · .56 | 2540 · 1600/1600 | 330 | 2191.99 | 59 · 1.18 · .89 |
| idr | 1090 · 48.772 · .210 | 2850 · 1932/1932 | 360 | 2826.95 | 57 · 1.96 · .97 |
| one | 1770 · 46.985 · .241 | 2720 · 1686/1686 | 348 | 3735.68 | 61 · 1.855 · .953 |
| evo | 949 · 49.252 · .181 | 2940 · 1596/1596 | 355 | 2208.50 | 56.4 · 2.46 · .965 |

스포츠 5대의 전진·후진·종감속은 내연기관 표와 같고 최고 토크는 ae86 149.06, nsx 294.2, r32 353, gc8 353, evo6 373 Nm다. NSX의 1인 비율을 1350 kg에 적용한 것과 GC8·Evo의 앞뒤 윤거 평균은 근사다. `frontTyre`가 있는 NSX의 접점 위치는 따로 계산하나 횡하중 이동용 폭은 공통 평균이다.

| 나머지 G | `peakTorqueNm` · 전진 비 | 후진 / 종감속 | 구동·전동 제약 |
| --- | --- | --- | --- |
| ff_compact | 260 · 3.40/2.08/1.44/1.08/.86/.71 | 3.20 / 3.90 | 앞 100%, 상향 6100 rpm, 상한 7200 rpm |
| rr_classic | 405 · 3.60/2.25/1.58/1.19/.94/.77 | 3.30 / 3.62 | 뒤 100%, 상향 7000 rpm, 상한 8100 rpm |
| idr | 650 · 1 | 1 / 8.4 | 앞 43%, 165 kWh / 회생 상한 320 kW |
| one | 478 · 3.19/2.27/1.797/1.456/1.218/1.04/.908 | 2.99 / 4.10 | 앞 감속 18, 8.4 kWh / 240 kW |
| evo | 710 · 2.779/1.996/1.571/1.28/1.072/.916/.808 | 2.82 / 3.85 | 앞 감속 14.8, 6 kWh / 360 kW |

- [전동 경로](../src/physics/track-dynamics.ts#L47)에서 ID.R은 출력·가용 전력으로 요구를 제한한다. [하이브리드](../src/physics/hybrid-drive.ts#L44)의 478·710 Nm는 시스템 합성 정격이 아니다. 앞축의 토크 상한 145·218 Nm에 각 감속비를 적용하고 양쪽에 균등 분배한다. 뒤 클러치 재결합 .12초 동안 앞 모터는 구동할 수 있으나 뒤 단수별 `gearTorque`도 앞 요구에 곱해진다. ONE의 독립 앞 좌우 제어, 양산 실차의 뒤 차동 지도를 재현한 것으로 보지 않는다.
- 165와 6 kWh는 세션 값이다. ONE도 명목 용량 전부를 초기 가용으로 쓴다. [배기 회수·회생](../src/physics/electric-drive.ts#L63)과 [기계 제동 분담](../src/physics/vehicle-rig.ts#L1312)은 따로 추적한다. 표의 kW는 바퀴 회생의 한계다. 배기 회수와 합친 단자 충전 한계로 일반화하지 않는다.
- [기존 설계 범위](legends-reference.md#모델링-입력과-불확실성)는 **가정**이다. ID.R 총 1000–1099 kg·감속 5–10, ONE은 DIN에 65–100 kg 추가, 919는 건조에 65–100 kg과 연료 5–45 kg을 더한 단순 시나리오·축거 2800–3100 mm다. 919 뒤 총감속 1단 9–17, 7단 2.5–4.5도 가정이다. ONE은 공개 비와 먼저 대조한다. 1단·7단의 G 총감속은 13.079·3.7228로 각각 공개 비보다 약 2.2%·8.4% 크다.
