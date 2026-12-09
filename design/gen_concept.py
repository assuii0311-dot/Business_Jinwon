import sys
out = sys.argv[1]
W,H = 1800,1470
s = []
A = s.append
F = "font-family='WenQuanYi Zen Hei'"
def t(x,y,txt,size=15,w='normal',fill='#222',anchor='start'):
    A(f"<text x='{x}' y='{y}' {F} font-size='{size}' font-weight='{w}' fill='{fill}' text-anchor='{anchor}'>{txt}</text>")
def r(x,y,w,h,fill='none',stroke='#222',sw=2,extra=''):
    A(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' {extra}/>")
def l(x1,y1,x2,y2,stroke='#222',sw=2,extra=''):
    A(f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{stroke}' stroke-width='{sw}' {extra}/>")
LEG=[]
def callout(n,x,y,tx,ty,label,anchor='start'):
    A(f"<circle cx='{x}' cy='{y}' r='11' fill='#c0392b' stroke='#fff' stroke-width='2'/>")
    t(x,y+5,str(n),13,'bold','#fff','middle')
    LEG.append((n,label))
    return

    l(x,y,tx,ty,'#c0392b',1.2)
    A(f"<circle cx='{x}' cy='{y}' r='4' fill='#c0392b'/>")
    A(f"<circle cx='{tx}' cy='{ty}' r='11' fill='#c0392b'/>")
    t(tx,ty+5,str(n),13,'bold','#fff','middle')
    dx = 16 if anchor=='start' else -16
    t(tx+dx,ty+5,label,14,'normal','#222',anchor)
BOX='#7a3b4b'; OUT='#3d9a6a'; GLASS='#dceefb'

A(f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'>")
A("<defs><pattern id='hatch' width='10' height='10' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><line x1='0' y1='0' x2='0' y2='10' stroke='#9cc3e0' stroke-width='2'/></pattern>"
  "<marker id='ar' markerWidth='10' markerHeight='10' refX='8' refY='5' orient='auto'><path d='M0,0 L10,5 L0,10 z' fill='#2e7d32'/></marker>"
  "<marker id='arb' markerWidth='10' markerHeight='10' refX='8' refY='5' orient='auto'><path d='M0,0 L10,5 L0,10 z' fill='#555'/></marker></defs>")
r(0,0,W,H,'#fff','none',0)
t(40,48,'칼럼(적층) + 사물함 수령칸 일체형 자판기 — 보완 설계안 (개념도)',26,'bold')
t(40,74,'원 스케치(전면·옆면·밀어내기)를 기준으로 걸림·도난·오작동 방지 요소를 추가했습니다. 치수는 비율 예시이며 실제 상품 크기에 맞춰 정합니다.',14,'normal','#555')

# ================= SIDE SECTION =================
t(60,112,'① 옆면 단면도',19,'bold')
t(200,112,'← 뒤(관리자 보충)                         앞(고객) →',13,'normal','#777')
# cabinet
r(40,130,600,700,'#fafafa','#222',3)
r(40,830,600,24,'#ddd','#222',2)  # plinth
for fx in (70,610): r(fx-8,854,16,10,'#888','#222',1)
# refill lid
l(220,130,400,130,'#fafafa',5)
l(220,130,400,130,'#8e44ad',6)
t(310,155,'▲ 상부 보충 뚜껑(키 잠금)',12,'normal','#8e44ad','middle')
# column walls
l(220,135,220,700,'#222',3)   # rear wall (gap at bottom for pusher)
l(400,135,400,698,'#222',3)   # front wall ends above bottom box -> exit opening
# guide rails hint
for yy in range(160,690,40):
    pass
# boxes in column
bx=230; bw=160; bh=88
ys=[702,610,518,426,334]
for i,y in enumerate(ys):
    r(bx,y,bw,bh,BOX if i else OUT,'#222',2,"rx='4'")
t(310,752,'다음 배출',13,'bold','#fff','middle')
t(310,400,'같은 상품 적층',13,'normal','#fff','middle')
A("<line x1='440' y1='200' x2='440' y2='320' stroke='#555' stroke-width='2' marker-end='url(#arb)'/>")
t(450,245,'중력으로',12,'normal','#555'); t(450,262,'한 칸씩 하강',12,'normal','#555')
# column floor
l(220,790,620,790,'#222',3)
# pusher (rest position), L-shape with top plate extending rear
r(204,712,16,76,'#eee','#222',2)
r(80,704,140,8,'#bbb','#222',1.5)
# drive below floor
r(60,796,60,30,'#999','#222',2); t(90,816,'M',14,'bold','#fff','middle')
l(120,811,560,811,'#555',3,"stroke-dasharray='3 3'")
r(196,798,32,24,'#ccc','#222',1.5)
l(212,790,212,798,'#222',3)
r(150,804,6,14,'#f39c12','none',0); r(540,804,6,14,'#f39c12','none',0)
# one-way flap
l(404,700,412,786,'#222',3)
A("<circle cx='404' cy='700' r='3' fill='#222'/>")
# pickup compartment
l(400,590,640,590,'#222',3)
r(410,700,0,0)
# door (lift-up, transparent) at front x=630..640, y=590..790
r(628,592,10,198,'url(#hatch)','#222',2)
r(628,592,10,198,GLASS,'#222',1.5,"fill-opacity='0.5'")
A("<path d='M633,592 L790,520' stroke='#222' stroke-width='2' fill='none' stroke-dasharray='6 4'/>")
A("<path d='M690,700 A110,110 0 0 0 735,560' stroke='#2e7d32' stroke-width='2' fill='none' marker-end='url(#ar)'/>")
t(752,640,'들어 올림',13,'bold','#2e7d32')
l(600,598,630,640,'#555',3)  # gas spring
r(624,770,12,14,'#c0392b','#222',1)  # lock
# stopper
r(612,740,10,48,'#444','none',0)
# upper front window
r(628,150,10,430,GLASS,'#222',1.5)
# sensors
A("<circle cx='224' cy='520' r='6' fill='#e74c3c'/><circle cx='396' cy='520' r='6' fill='#e74c3c'/>")
l(224,520,396,520,'#e74c3c',1,"stroke-dasharray='4 3'")
A("<circle cx='420' cy='765' r='6' fill='#e74c3c'/><circle cx='606' cy='765' r='6' fill='#e74c3c'/>")
l(420,765,606,765,'#e74c3c',1,"stroke-dasharray='4 3'")
# dims
# callouts (left column numbers placed outside right)
callout(1,140,782,700,880,'밀대 구동: 모터 + 리드스크류, 원점·끝점 리밋 스위치(주황)')
callout(2,60,690,40,920,'밀대 상판: 밀어내는 동안 위 상자를 받쳐 2개 동시 배출 방지')
callout(3,425,680,40,950,'칼럼 출구 높이 = 상자 높이 + 5~10mm (1개만 통과)')
callout(4,432,735,40,980,'역방향 플랩: 상자만 앞으로 넘어가고, 손은 칼럼 안으로 못 들어감')
callout(5,512,748,40,1010,'배출 확인 센서(수령칸) — 감지돼야 결제 확정')
callout(6,204,505,40,1040,'재고 부족 센서(칼럼) — 원격 보충 알림')
callout(7,658,800,700,910,'전자 잠금(솔레노이드) + 문 닫힘 센서')
callout(8,580,612,700,770,'가스 스프링: 투명 문을 들어 올린 상태 유지',)
callout(9,592,725,700,940,'고무 스토퍼: 상자가 문에 부딪히지 않게')

for i,(n,lab) in enumerate(LEG):
    A(f"<circle cx='52' cy='{892+i*25}' r='10' fill='#c0392b'/>")
    t(52,897+i*25,str(n),12,'bold','#fff','middle')
    t(70,897+i*25,lab,14)
# ================= FRONT VIEW =================
fx0=880
t(fx0,112,'② 전면도 (상품별 칼럼 3열 + 결제부 예시)',19,'bold')
r(fx0,130,620,700,'#fafafa','#222',3)
r(fx0,830,620,24,'#ddd','#222',2)
cols=['#7a3b4b','#2f5d8a','#8a6d2f']
names=['상품 A','상품 B','상품 C']
for i in range(3):
    x=fx0+20+i*160
    r(x,150,145,430,GLASS,'#222',2)
    r(x,150,145,430,'url(#hatch)','none',0,"opacity='0.35'")
    for k in range(4):
        r(x+22,495-k*86,100,80,cols[i],'#222',1.5,"rx='3' opacity='0.85'")
    r(x,590,145,30,'#fff','#222',1.5)
    t(x+72,611,f'{names[i]}  ₩0,000',13,'bold','#222','middle')
    r(x,630,145,170,GLASS,'#222',2)
    r(x,630,145,170,'url(#hatch)','none',0,"opacity='0.5'")
    r(x+40,780,65,10,'#666','#222',1)  # handle
    A(f"<line x1='{x+72}' y1='760' x2='{x+72}' y2='665' stroke='#2e7d32' stroke-width='4' marker-end='url(#ar)'/>")
    A(f"<circle cx='{x+130}' cy='645' r='6' fill='#2ecc71'/>")
# payment
px=fx0+500
r(px,150,105,650,'#eef0f2','#222',2)
r(px+10,170,85,120,'#1e2a38','#222',1.5); t(px+52,235,'터치',12,'normal','#fff','middle'); t(px+52,252,'화면',12,'normal','#fff','middle')
r(px+15,310,75,50,'#ccc','#222',1.5); t(px+52,340,'카드',12,'normal','#222','middle')
r(px+20,380,65,65,'#fff','#222',1.5)
for a in range(4):
    for b in range(4):
        if (a+b)%2==0: r(px+26+a*14,386+b*14,12,12,'#222','none',0)
t(px+52,465,'QR 결제',12,'normal','#222','middle')
t(px+52,520,'통신모듈',11,'normal','#555','middle'); t(px+52,536,'(원격 재고)',11,'normal','#555','middle')
t(fx0+310,885,'윗칸: 칼럼 재고가 보이는 투명창   ·   아랫칸: 들어 올리는 수령문(상품마다 1개)   ·   초록 LED: 수령 가능 표시',13,'normal','#555','middle')

# ================= RIGHT: 보완 요약 =================
# placed under front view
bx0=880; by0=950
r(bx0,by0-30,880,170,'#f6f8f6','#cfd8cf',1.5,"rx='10'")
t(bx0+20,by0,'스케치 대비 보완 사항',17,'bold')
items=['밀대에 상판을 달아 위 상자를 받침 → 2개 동시 배출·걸림 방지',
       '칼럼 출구를 상자 1개 높이로 제한, 수령칸 사이에 역방향 플랩 → 손 넣어 빼가기 차단',
       '배출 센서 확인 후 문 잠금 해제 → "돈 내고 상품 안 나옴" 분쟁 방지',
       '문 닫힘 감지 후 재잠금·다음 판매 허용, 가스 스프링으로 문 열림 유지',
       '재고 부족 센서 + 통신모듈로 원격 보충 알림, 상부 잠금 뚜껑으로 보충']
for i,it in enumerate(items):
    t(bx0+24,by0+30+i*26,f'{i+1}. {it}',14)

# ================= SEQUENCE =================
sy=1170
t(40,sy-20,'③ 판매 동작 순서',19,'bold')
def mini(ox,oy,step):
    # column
    l(ox,oy,ox,oy+150,'#222',2); l(ox+80,oy,ox+80,oy+150,'#222',2)
    l(ox-20,oy+190,ox+210,oy+190,'#222',2)  # floor
    l(ox+80,oy+110,ox+200,oy+110,'#222',2)  # pickup top
    # door
    if step==4:
        l(ox+200,oy+110,ox+250,oy+80,'#1565c0',3)
    else:
        l(ox+200,oy+110,ox+200,oy+190,'#1565c0',3)
    bh=36
    if step==1:
        stack=[oy+154,oy+118,oy+82,oy+46]; px=ox-8; out=None
    elif step==2:
        stack=[None,oy+112,oy+76,oy+40]; px=ox+90; out=ox+92
    elif step==3:
        stack=[oy+154,oy+118,oy+82]; px=ox-8; out=ox+110
    else:
        stack=[oy+154,oy+118,oy+82]; px=ox-8; out=ox+110
    for i,y in enumerate(stack):
        if y is None: continue
        r(ox+5,y,70,bh,OUT if (i==0 and step==1) else BOX,'#222',1.2,"rx='2'")
    if out and step!=4:
        r(out,oy+154,70,bh,OUT,'#222',1.2,"rx='2'")
    if step==4:
        r(out,oy+154,70,bh,OUT,'#222',1.2,"rx='2' opacity='0.5'")
        A(f"<line x1='{ox+185}' y1='{oy+172}' x2='{ox+240}' y2='{oy+172}' stroke='#2e7d32' stroke-width='3' marker-end='url(#ar)'/>"); t(ox+245,oy+160,'고객',12,'bold','#2e7d32')
    # pusher
    r(px-6,oy+157,6,32,'#eee','#222',1.5)
    r(px-70,oy+152,70,5,'#bbb','#222',1)
    if step==2:
        A(f"<line x1='{ox-40}' y1='{oy+205}' x2='{ox+60}' y2='{oy+205}' stroke='#2e7d32' stroke-width='3' marker-end='url(#ar)'/>")
    if step==3:
        A(f"<line x1='{ox+60}' y1='{oy+205}' x2='{ox-40}' y2='{oy+205}' stroke='#555' stroke-width='3' marker-end='url(#arb)'/>")
        A(f"<circle cx='{ox+145}' cy='{oy+140}' r='12' fill='#2ecc71'/>"); t(ox+145,oy+145,'✓',14,'bold','#fff','middle')
    if step in (1,2,3):
        r(ox+194,oy+170,12,12,'#c0392b','#222',1)
titles=[('1. 대기','문 잠김 · 맨 아래 상자 대기'),
        ('2. 결제 → 밀대 전진','상자 1개를 수령칸으로 밀어냄, 상판이 위 상자 받침'),
        ('3. 배출 확인 → 밀대 복귀','센서 감지 ✓, 나머지가 한 칸 하강'),
        ('4. 잠금 해제 → 수령','문 들어 올려 꺼냄 → 닫힘 감지 후 재잠금')]
for k in range(4):
    ox=110+k*430
    mini(ox,sy,k+1)
    t(ox-70,sy+235,titles[k][0],15,'bold')
    t(ox-70,sy+256,titles[k][1],13,'normal','#555')
    if k<3: A(f"<line x1='{ox+290}' y1='{sy+100}' x2='{ox+340}' y2='{sy+100}' stroke='#999' stroke-width='3' marker-end='url(#arb)'/>")
A("</svg>")
open(out,'w').write("<!DOCTYPE html><html><body style='margin:0'>"+"".join(s)+"</body></html>")
