# 79D · 919 후륜 차동기 가정

**주행 전 결정** · [보류한 P14/V3](phase79d-evo-contact.md)의 오른쪽 뒤 한쪽이 무하중일 때 반대쪽에 하중이 있어도 뒤 구동이 사라졌다. 앞 부스트 문턱 아래에서는 양축 모두 끊겼다. P15/V4에서는 919의 뒤 차동기와 두 바퀴 회전을 분리한다. 아래 값은 새 주행에 앞서 선택했다. 결과에 맞춰 조정하지 않는다.

## 사양과 추정의 경계

- [2015년 포르쉐 바레인 시험](https://newsroom.porsche.com/en/motorsports/porsche-919-hybrid-lmp1-test-drive-sakhir-baharain-wec-10950.html)에는 차동 잠금 설정 변경 시험이 나온다. [2017년 포르쉐 브로슈어](https://porschecarshistory.com/wp-content/old/brochures3/75/2017%20919.pdf#page=18)는 PDF 18쪽, 인쇄 34~35쪽의 2017형 기술표에 `Rear differential lock`, 유압 순차 7단과 마그네슘 단조 휠을 적었다. 외부 보관처의 PDF 마지막 장에서 Dr. Ing. h.c. F. Porsche AG, 2017년 3월판 표기를 확인했다. 파일 SHA-256은 `6646179dee6a92162445644b5ccf27fa8f467d896ccd7cbac844cf7d189536cb`다.
- [2018년 Evo 기록 발표](https://newsroom.porsche.com/en/motorsports/porsche-919-hybrid-evo-record-nuerburgring-nordschleife-5-minutes-19-seconds-55-timo-bernhard-15752.html)는 2017년 챔피언 차량을 기반으로 동력계 하드웨어를 유지했다고 설명한다. 이 계보가 후륜 잠금 기구를 모델링할 근거다. 919의 실제 방식, 압력·전자제어 지도, 동적 잠금률·예압·관성은 확인하지 못했다. 전륜에는 같은 기구를 가정하지 않는다.
- [Porsche Motorsport 2011년 정비서 PDF 53~54쪽](https://www.carreracup.com.au/wp-content/uploads/2018/04/AUS-version-Technical-Manual-MY11.pdf#page=53)에는 별도 경주차인 911 GT3 Cup의 구동 37%, 감속 52%, 반대쪽 플랜지를 고정한 저속 저항 토크 90~135 N·m가 나온다. [2008년 문서 26쪽](https://www.carreracup.com.au/wp-content/uploads/2018/04/PA07_0051_Technical_Info_911_GT3_Cup_2008_MY_ges_en_en.pdf#page=26)에는 40%, 60%, 90~180 N·m가 나온다. 이 두 사례 중 낮은 쪽인 **.37 / .52와 90 N·m**를 채택한다. 정비 시험의 저속 저항은 처음 움직이기 시작할 때의 규모다. 온도와 마모에 따른 차이, 정지·동마찰 차이는 생략한다.
- [Gadola·Chindamo·Lenzo, Engineering Letters 2021, 식 36과 그림 13~15](https://shura.shu.ac.uk/30090/1/Lenzo-RevisitingMechanicalLimited-slip%28VoR%29.pdf#page=12)의 잠금률과 예압에서 램프 작용으로 넘어가는 관계를 이용한다. 구동 또는 엔진 감속의 기어 후 토크를 `T`로 두고, 반축 사이 마찰 토크 상한은 `max(90, 비율 × |T| / 2)` N·m로 둔다. 양쪽 토크 차이는 마찰 토크의 두 배다. 한쪽 고정·하우징 자유 조건에서 반대 플랜지의 일은 이 마찰 토크와 좌우 상대각의 곱이다. 두 효과를 단순 합산하지 않는다. 좌우를 같은 각속도로 묶을 수 있으면 필요한 만큼만, 상한을 넘으면 상대 회전에 반대되는 방향으로 미끄러진다.
- [르망 주최 측](https://www.24h-lemans.com/fr/actualites/michelin-aux-24-heures-du-mans-en-chiffres-11327)은 2014년 LMP1용 31/71-18 미쉐린의 예상 질량 11.5 kg을 제시했다. [FIA 2017년 LMP1-H 규정 15.2.2](https://press.fiawec.com/assets/fileuploads/58/ed/58ed2960cbe93.pdf#page=114)의 타이어 제외 휠 최솟값은 앞뒤 7.5 kg이다. [미쉐린의 관성 설명 PDF 22쪽](https://docenti.ing.unipi.it/guiggiani-m/Michelin_Tire_Rolling_Resistance.pdf#page=22)에서 휠·타이어의 일반적인 회전 등가 질량은 조립체 질량의 약 50%다. 반경 .355 m에서 `.5 × (11.5+7.5) × .355² = 1.197` kg·m²이므로 **뒤 한쪽당 1.20 kg·m²**를 쓴다. 18인치 림을 균일 원판~테두리, 타이어를 비드부터 트레드까지의 균일 고리~바깥 테두리로 본 단순 계산은 약 1.22~1.84 kg·m²다. 선택값은 이 하단 근처의 근사다. 기록차의 특별 제작 타이어, 실제 하중 반경, 회전축과 디스크의 추가 관성은 미상이다. 이미 차량 질량에 포함한 부품의 병진 질량을 더하지 않는다.

## 물리와 판정

두 바퀴의 각속도를 개별 적분한다. 노면 접점의 좌우 속도 차이를 마찰판 속도 차이로 쓰지 않는다. 타이어 힘은 P14의 선형 종슬립 기울기와 횡력 여유 및 마찰원을 지킨다. 하중 0이면 그 타이어의 노면 힘은 0이며, 축 입력은 바퀴 회전이나 열로도 갈 수 있다. 두 바퀴가 모두 뜨면 구동력을 내지 못한다. 차동 마찰, 타이어 미끄러짐, 바퀴 에너지 증감, 브레이크와 회전체 적분의 수치 소산을 구별한다.

P14의 수직 모델·노면·공력, V4·7단과 단일 전륜 모터, 부스트 문턱, 회생과 마찰 제동 경로를 보존한다. 저속의 60 Hz 횡력 반전은 별도 미해결 사항이다. 공통 적분기를 바꾸거나 평지 시간을 검증 목표로 쓰지 않는다. 같은 정상 메뉴 준비 구간을 한 번 확인하고 20,615~20,632 m의 위치·속도·조작과 네 전달력, 무하중 및 양축 중단을 대조한다. 단독 기여는 같은 출발 상태에서 잠금만 끈 짧은 기계 계약으로 분리한다. 실차 제어·사용자 체감·랩 재현은 미확인이다. 독립 검토 이전에는 병합하지 않는다.
