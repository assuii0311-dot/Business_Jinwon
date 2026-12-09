import sys
out=sys.argv[1]
W,H=1800,1540
s=[];A=s.append
F="font-family='WenQuanYi Zen Hei'"
def t(x,y,txt,size=15,w='normal',fill='#222',anchor='start'):
    A(f"<text x='{x}' y='{y}' {F} font-size='{size}' font-weight='{w}' fill='{fill}' text-anchor='{anchor}'>{txt}</text>")
def r(x,y,w,h,fill='none',stroke='#222',sw=2,extra=''):
    A(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' {extra}/>")
def l(x1,y1,x2,y2,stroke='#222',sw=2,extra=''):
    A(f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{stroke}' stroke-width='{sw}' {extra}/>")
def arrow(x1,y1,x2,y2,c='#2e7d32',sw=3,m='ar'):
    A(f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{c}' stroke-width='{sw}' marker-end='url(#{m})'/>")
LEG=[]
def mark(n,x,y,label):
    A(f"<circle cx='{x}' cy='{y}' r='11' fill='#c0392b' stroke='#fff' stroke-width='2'/>")
    t(x,y+5,str(n),13,'bold','#fff','middle'); LEG.append((n,label))
BOX='#5b7fa6'; OUT='#3d9a6a'; GLASS='#dceefb'; ROB='#f2c14e'
A(f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}'>")
A("<defs><pattern id='hatch' width='10' height='10' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><line x1='0' y1='0' x2='0' y2='10' stroke='#9cc3e0' stroke-width='2'/></pattern>"
  "<marker id='ar' markerWidth='10' markerHeight='10' refX='8' refY='5' orient='auto'><path d='M0,0 L10,5 L0,10 z' fill='#2e7d32'/></marker>"
  "<marker id='arb' markerWidth='10' markerHeight='10' refX='8' refY='5' orient='auto'><path d='M0,0 L10,5 L0,10 z' fill='#555'/></marker></defs>")
r(0,0,W,H,'#fff','none',0)
t(40,48,'약 상자 밀어내기 사물함 → 로봇 전달 — 단순화 설계안 (개념도)',26,'bold')
t(40,74,'결제·잠금·보안 없음. 같은 약을 칼럼에 쌓아 두고, 명령이 오면 맨 아래 1개를 밀어내 앞에 대기한 로봇 트레이로 바로 넘깁니다. 치수는 비율 예시입니다.',14,'normal','#555')

# ---------- side view ----------
t(60,112,'① 옆면 단면도',19,'bold'); t(215,112,'← 뒤                                   앞(로봇 쪽) →',13,'normal','#777')
# simple frame
l(60,140,60,830,'#888',4); l(420,140,420,700,'#888',0)
l(60,140,380,140,'#888',4)
l(60,830,400,830,'#888',4)
# controller
r(80,155,100,60,'#e9ecef','#222',1.5,"rx='4'"); t(130,182,'제어기',13,'bold','#222','middle'); t(130,200,'(MCU)',11,'normal','#555','middle')
A("<path d='M180,175 q30,-20 60,0 q30,20 60,0' stroke='#8e44ad' stroke-width='2' fill='none' stroke-dasharray='5 4'/>")
t(300,180,'))) 로봇·서버 통신',12,'normal','#8e44ad')
# column
l(200,250,200,712,'#222',3)
r(354,250,10,450,GLASS,'#222',1.5); r(354,250,10,450,'url(#hatch)','none',0,"opacity='0.6'")
A("<circle cx='359' cy='250' r='4' fill='#222'/>")
A("<path d='M359,250 L520,190' stroke='#222' stroke-width='2' fill='none' stroke-dasharray='6 4'/>")
A("<path d='M470,330 A120,120 0 0 0 500,215' stroke='#2e7d32' stroke-width='2' fill='none' marker-end='url(#ar)'/>")
t(525,300,'보충할 때만',13,'bold','#2e7d32'); t(525,318,'들어 올림',13,'bold','#2e7d32')
ys=[722,652,582,512,442,372,302]
for i,y in enumerate(ys):
    r(212,y,136,66,OUT if i==0 else BOX,'#222',1.8,"rx='3'")
t(280,760,'다음 출고',13,'bold','#fff','middle')
t(280,410,'같은 약 상자',13,'normal','#fff','middle')
# floor
l(200,790,400,790,'#222',3)
# handoff plate (slope)
A("<path d='M400,790 L470,804' stroke='#222' stroke-width='4' fill='none'/>")
# pusher
r(196,724,12,62,'#eee','#222',2); r(80,716,128,8,'#bbb','#222',1.5)
r(80,796,56,28,'#999','#222',2); t(108,815,'M',14,'bold','#fff','middle')
l(136,810,330,810,'#555',3,"stroke-dasharray='3 3'")
r(186,798,30,22,'#ccc','#222',1.5); l(201,790,201,798,'#222',3)
r(150,803,6,14,'#f39c12','none',0)
# exit sensor
A("<circle cx='380' cy='740' r='6' fill='#e74c3c'/>"); l(380,746,380,786,'#e74c3c',1.2,"stroke-dasharray='3 3'")
# robot
r(478,808,250,8,'#888','#222',1.5)          # tray
r(478,790,8,26,'#888','#222',1.5); r(720,790,8,26,'#888','#222',1.5)
r(470,816,266,70,ROB,'#222',2,"rx='10'")
for wx in (510,700): A(f"<circle cx='{wx}' cy='894' r='14' fill='#333'/>")
t(603,858,'로봇 (AMR 등)',15,'bold','#222','middle')
l(440,900,440,910,'#222',0)
r(450,905,30,6,'#2e7d32','none',0)
l(60,910,760,910,'#bbb',2)
arrow(410,770,470,770)
# markers
mark(1,370,232,'투명 전면 덮개 — 원 스케치처럼 위로 들어 올려 약 보충 (잠금 없음)')
mark(2,180,420,'칼럼: 같은 약을 세로로 적층, 칸 폭은 조절 가이드로 약 상자 크기에 맞춤')
mark(3,372,712,'출구 높이 = 상자 높이 + 3~5mm → 1개만 빠져나감')
mark(4,70,700,'밀대 + 상판: 밀어내는 동안 위 상자를 받쳐 2개 동시 배출 방지')
mark(5,108,775,'구동: 소형 스테핑모터 + 리드스크류, 원점 센서 1개(주황)')
mark(6,395,720,'배출 센서 1개: 상자가 나갔는지 확인 → 완료 신호')
mark(7,440,815,'전달 플레이트: 살짝 기울여 로봇 트레이로 미끄러져 들어감')
mark(8,465,925,'도킹 정렬 가이드: 로봇 정차 위치·트레이 높이를 출구에 맞춤')
mark(9,195,170,'제어기: "3번 칸 1개" 명령 수신 → 동작 → 완료 회신')
for i,(n,lab) in enumerate(LEG):
    y=965+i*25
    A(f"<circle cx='52' cy='{y-5}' r='10' fill='#c0392b'/>"); t(52,y,str(n),12,'bold','#fff','middle'); t(70,y,lab,14)

# ---------- front view ----------
fx=860
t(fx,112,'② 전면도 (약 종류별 칼럼 5열 + 공용 컨베이어 → 로봇 1곳에서 수령)',19,'bold')
l(fx,140,fx,830,'#888',4); l(fx+700,140,fx+700,830,'#888',4); l(fx,140,fx+700,140,'#888',4)
cols=['#5b7fa6','#7a3b4b','#8a6d2f','#4f8a5b','#6b5b95']
for i in range(5):
    x=fx+20+i*134
    r(x,250,120,450,GLASS,'#222',2); r(x,250,120,450,'url(#hatch)','none',0,"opacity='0.35'")
    for k in range(6):
        r(x+14,630-k*68,92,62,cols[i],'#222',1.2,"rx='3' opacity='0.9'")
    r(x,700,120,60,'#fafafa','#222',2)
    r(x+10,708,100,44,'#fff','#222',1.2,"stroke-dasharray='4 3'")
    t(x+60,736,'출구',12,'normal','#777','middle')
    r(x+20,220,80,22,'#fff','#222',1.2); t(x+60,236,f'{i+1}번 · 약 {"ABCDE"[i]}',12,'bold','#222','middle')
# conveyor
r(fx,770,720,24,'#555','#222',2)
for cx in range(fx+15,fx+720,30): A(f"<circle cx='{cx}' cy='782' r='5' fill='#888'/>")
r(fx+300,745,70,25,OUT,'#222',1.2,"rx='3'")
arrow(fx+380,815,fx+690,815)
t(fx+270,820,'공용 컨베이어',13,'bold','#2e7d32')
# robot at end
r(fx+730,795,140,8,'#888','#222',1.5)
r(fx+722,803,156,60,ROB,'#222',2,"rx='10'")
for wx in (fx+750,fx+850): A(f"<circle cx='{wx}' cy='871' r='12' fill='#333'/>")
t(fx+800,840,'로봇',14,'bold','#222','middle')
r(fx+770,775,50,20,OUT,'#222',1,"rx='2'")
t(fx,905,'A안(그림): 모든 칼럼이 공용 컨베이어로 밀어내고, 로봇은 끝 한 곳에만 도킹 → 로봇 쪽이 단순',13,'normal','#555')
t(fx,927,'B안: 컨베이어 없이 로봇이 해당 칼럼 앞에 정차 → 사물함이 가장 단순(밀대+센서만), 로봇 위치 정확도 필요',13,'normal','#555')

# summary
bx,by=fx,965
r(bx,by-28,900,180,'#f6f8f6','#cfd8cf',1.5,"rx='10'")
t(bx+20,by,'자판기 안에서 뺀 것 / 남긴 것',17,'bold')
items=['뺀 것: 결제부·화면, 문 잠금·수령칸·역방향 플랩, 재고 진열창, 통신모듈(제어기에 통합)',
       '남긴 것(칼럼 1열당): 칼럼 + 밀대(상판 포함) + 모터 1개 + 원점 센서 + 배출 센서',
       '공용: 제어기 1개, 투명 덮개, (A안이면) 컨베이어 1개',
       '선택: 재고 부족 센서 — 보충 시점 알림이 필요할 때만',
       '로봇 연동: 도착 신호 → 출고 명령 → 배출 확인 → 완료 신호(4개 메시지면 충분)']
for i,it in enumerate(items): t(bx+24,by+30+i*26,f'• {it}',14)

# ---------- sequence ----------
sy=1290
t(40,sy-75,'③ 동작 순서',19,'bold')
def mini(ox,oy,step):
    l(ox,oy,ox,oy+110,'#222',2); l(ox+80,oy,ox+80,oy+108,'#222',2)
    l(ox-20,oy+150,ox+80,oy+150,'#222',2)
    A(f"<path d='M{ox+80},{oy+150} L{ox+110},{oy+156}' stroke='#222' stroke-width='3'/>")
    rx = ox+120 if step>1 else ox+200
    if step==4: rx=ox+175
    r(rx,oy+158,120,5,'#888','#222',1); r(rx-4,oy+163,128,34,ROB,'#222',1.5,"rx='6'")
    bh=36
    if step==1: stack=[oy+114,oy+78,oy+42]; px=ox-6
    elif step==2: stack=[None,oy+72,oy+36]; px=ox+92
    else: stack=[oy+114,oy+78]; px=ox-6
    for i,y in enumerate(stack):
        if y is None: continue
        r(ox+5,y,70,bh,OUT if (i==0 and step==1) else BOX,'#222',1.2,"rx='2'")
    if step==2: r(ox+105,oy+120,64,bh,OUT,'#222',1.2,"rx='2'"); arrow(ox-40,oy+175,ox+60,oy+175)
    if step>=3: r(rx+20,oy+122,64,bh,OUT,'#222',1.2,"rx='2'")
    r(px-6,oy+117,6,32,'#eee','#222',1.5); r(px-70,oy+112,70,5,'#bbb','#222',1)
    if step==1: arrow(ox+330,oy+215,ox+260,oy+215,'#555',3,'arb')
    if step==3:
        arrow(ox+60,oy+175,ox-40,oy+175,'#555',3,'arb')
        A(f"<circle cx='{ox+95}' cy='{oy+100}' r='12' fill='#2ecc71'/>"); t(ox+95,oy+105,'✓',14,'bold','#fff','middle')
    if step==4: arrow(ox+250,oy+215,ox+330,oy+215)
titles=[('1. 로봇 도착','도킹 완료 신호 → 제어기'),
        ('2. 출고 명령 → 밀대 전진','"n번 칸 1개" → 맨 아래 상자를 트레이로 밀어냄'),
        ('3. 배출 확인 → 밀대 복귀','센서 감지 ✓, 나머지가 중력으로 한 칸 하강'),
        ('4. 완료 신호 → 로봇 출발','여러 개면 2~3을 반복')]
for k in range(4):
    ox=100+k*430; mini(ox,sy-40,k+1)
    t(ox-60,sy+200,titles[k][0],15,'bold'); t(ox-60,sy+221,titles[k][1],13,'normal','#555')
A("</svg>")
open(out,'w').write("<!DOCTYPE html><html><body style='margin:0'>"+"".join(s)+"</body></html>")
