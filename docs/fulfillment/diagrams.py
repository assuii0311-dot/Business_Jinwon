# 방안별 작업 모습 단면도 생성 → 페이지에 삽입
def R(x,y,w,h,c='w',rx=0): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{c}"{f' rx="{rx}"' if rx else ""}/>'
def T(x,y,s,a='start',sz=20,w=600): return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{sz}" font-weight="{w}">{s}</text>'
def N(x,y,n): return f'<circle cx="{x}" cy="{y}" r="15" class="nb"/><text x="{x}" y="{y+6}" text-anchor="middle" font-size="18" font-weight="800" class="nt">{n}</text>'
FL='<line x1="15" y1="380" x2="585" y2="380" class="l"/>'
def tote(x,y,w=80,h=34,c='t'): return R(x,y,w,h,c)+f'<line x1="{x}" y1="{y+6}" x2="{x+w}" y2="{y+6}" class="l2"/>'
def arm(pts,gx,gy): return f'<path d="M{" L".join(f"{a} {b}" for a,b in pts)}" class="arm"/><circle cx="{gx}" cy="{gy}" r="10" class="e"/>'
def fl(d,dash=False): return f'<path d="{d}" class="fl{" dsh" if dash else ""}"/>'

# A 박스 피커(정면 단면)
def shelf(x0,top,bot,seed):
    o=R(x0,top,120,bot-top,'g')
    ws=[[28,40,30],[44,22,34],[24,36,38],[36,30,32],[30,46,24]]
    for i,y in enumerate(range(top+60,bot+1,60)):
        o+=f'<line x1="{x0}" y1="{y}" x2="{x0+120}" y2="{y}" class="l"/>'
        x=x0+6
        for j,w in enumerate(ws[(i+seed)%5]):
            h=[26,20,30][(i+j+seed)%3]
            if x+w>x0+116: break
            o+=R(x,y-h,w,h,'p'); x+=w+6
    return o
A=FL+shelf(40,40,340,0)+f'<line x1="40" y1="340" x2="40" y2="380" class="l"/><line x1="160" y1="340" x2="160" y2="380" class="l"/>'
A+=shelf(300,40,280,2)+f'<line x1="300" y1="280" x2="300" y2="380" class="l"/><line x1="420" y1="280" x2="420" y2="380" class="l"/>'
A+=R(160,26,140,9,'k')+R(226,26,9,320,'k')+R(196,168,70,36,'e')
A+=f'<line x1="196" y1="174" x2="162" y2="174" class="l3"/><line x1="196" y1="198" x2="162" y2="198" class="l3"/>'+R(164,177,30,19,'p')
A+=f'<path d="M210 318 L470 350" class="chute"/>'+tote(480,342,80,34)+R(450,376,140,8,'g')
A+=R(440,120,140,44,'p')+T(510,149,'투입구','middle',19,700)+fl('M440 142 L425 142')
A+=T(160,18,"집게 로봇(상하·전후 이동)","start",18,700)+T(40,408,'선반: 상자 무작위 저장')+T(250,372,'배출 슈트','start',18)+T(480,408,'주문 토트')
A+=N(560,108,1)+N(184,226,2)+N(330,320,3)+N(574,330,4)
STEP_A=['사람이 투입구에 상자를 올림 → 바코드를 읽고 집게가 빈자리에 저장','주문 → 집게가 해당 상자를 집어 꺼냄','배출 슈트로 미끄러져 주문 토트에 담김','토트가 컨베이어를 따라 검수·봉인으로']

# B 큐브 + 로봇팔(측면 단면)
B=FL
for c in range(9):
    x=30+c*40
    for r in range(7):
        y=380-36*(r+1)
        if c==8 and r>0: continue
        if c==2 and r==6: continue
        B+=R(x+2,y+2,36,32,'t')
    B+=f'<line x1="{x}" y1="128" x2="{x}" y2="380" class="l4"/>'
B+=f'<line x1="390" y1="128" x2="390" y2="380" class="l4"/><line x1="30" y1="126" x2="390" y2="126" class="l"/>'
B+=R(106,64,48,50,'e',6)+f'<line x1="118" y1="114" x2="118" y2="132" class="l"/><line x1="142" y1="114" x2="142" y2="132" class="l"/>'+R(112,130,36,32,'ts')
B+=R(346,76,48,50,'e',6)+fl('M370 150 L370 300')
B+=R(390,300,60,50,'g')+R(396,308,48,34,'ts')
B+=R(552,222,30,138,'k')+arm([(567,222),(500,170),(432,300)],432,304)+fl('M440 290 Q480 250 505 322',True)
B+=tote(470,326,74,34)+R(455,360,92,20,'g')
B+=T(96,52,'상부 로봇','start',19,700)+T(30,408,'빈을 층층이 쌓음(통로 없음)')+T(398,292,'포트','start',18,700)+T(520,150,'로봇팔','start',19,700)+T(474,408,'주문 토트','start',18)
B+=N(60,100,1)+N(170,150,2)+N(330,220,3)+N(470,236,4)
STEP_B=['빈을 통로 없이 쌓아 보관, 칸막이로 빈 하나에 여러 품목','상부 로봇이 목표 빈 위로 가서 위의 빈을 옆으로 치우고 꺼냄','포트 칸으로 내려 작업 창구에 빈을 내놓음','로봇팔이 낱개를 집어 스캔 후 주문 토트에 담음, 빈은 다시 그리드로']

# C A-프레임(끝 단면)
C=FL+f'<path d="M150 380 L292 70 L308 70 L450 380" class="l" />'
for side in (1,-1):
    gx=165 if side==1 else 435; ang=-66 if side==1 else -114
    g=R(0,-15,300,30,'w')
    for k in range(10): g+=R(10+k*28,-11 if side==1 else -11,24,22,'p')
    C+=f'<g transform="translate({gx} 352) rotate({ang})">{g}</g>'
C+=R(225,352,150,20,'g')+''.join(f'<circle cx="{x}" cy="362" r="6" class="k"/>' for x in (240,270,300,330,360))
C+=R(262,330,24,22,'p')+R(318,330,24,22,'p')+fl('M176 330 Q220 300 256 330')+fl('M424 330 Q380 300 350 330')
C+=T(20,60,'채널: 1개에 품목 1종','start',19,700)+T(30,300,'이젝터','start',19,700)+T(225,408,'중앙 벨트 → 끝에서 주문 토트로')
C+=N(110,110,1)+N(214,284,2)+N(300,316,3)+N(560,370,4)
STEP_C=['한가할 때 사람이 채널에 같은 품목을 세로로 채움','주문 → 해당 채널 이젝터가 개수만큼 밀어 떨어뜨림','중앙 벨트의 주문 구간에 품목이 모임','벨트 끝에서 주문 토트로 쏟아짐']

# D 토트 운반 로봇
D=FL+R(36,40,8,340,'k')+R(196,40,8,340,'k')
for i,y in enumerate(range(90,381,50)):
    D+=f'<line x1="36" y1="{y}" x2="204" y2="{y}" class="l"/>'
    if y!=140: D+=tote(50,y-36,140,34)
D+=tote(150,104,140,34,'ts')+R(230,330,150,44,'e',6)+f'<circle cx="252" cy="378" r="8" class="k"/><circle cx="358" cy="378" r="8" class="k"/>'
D+=R(364,44,14,288,'g')+R(300,96,78,48,'e')
for y in (300,250,200):
    D+=f'<line x1="240" y1="{y}" x2="364" y2="{y}" class="l"/>'
D+=tote(250,264,100,34)+tote(250,214,100,34)
D+=R(430,300,130,80,'g')+tote(450,264,80,34,'ts')+R(565,220,22,160,'k')+arm([(576,220),(530,186),(492,262)],492,266)+fl('M385 250 Q410 240 440 262')
D+=T(36,30,'일반 랙(최대 10 m)','start',19,700)+T(390,40,'승강 기구','start',19,700)+T(232,408,'몸체 선반에 여러 개')+T(450,408,'작업대','start',18,700)
D+=N(120,170,1)+N(320,82,2)+N(410,226,3)+N(470,236,4)
STEP_D=['일반 랙에 보관 토트를 둠(높게 쌓을수록 유리)','로봇이 승강 기구로 올라가 토트를 꺼내 몸체에 여러 개 실음','작업대로 가서 토트를 내려놓음','로봇팔이나 사람이 낱개를 피킹, 로봇이 토트를 다시 랙에 넣음']

# E 로봇팔 탑재 이동 로봇
E=FL+R(28,40,8,340,'k')+R(176,40,8,340,'k')
for y in range(100,381,60):
    E+=f'<line x1="28" y1="{y}" x2="184" y2="{y}" class="l"/>'
    if y!=220: E+=tote(40,y-38,136,36)
E+=R(210,310,270,62,'e',8)+f'<circle cx="236" cy="378" r="8" class="k"/><circle cx="454" cy="378" r="8" class="k"/>'
E+=R(212,140,22,170,'g')+R(232,240,150,8,'g')+tote(250,204,110,36,'ts')+fl('M190 200 L232 200',False)
E+=tote(252,272,70,36)+tote(332,272,70,36)
E+=R(420,246,28,64,'k')+arm([(434,246),(410,170),(318,212)],318,216)+fl('M318 230 Q330 260 295 280',True)
E+=fl('M488 340 L580 340')
E+=T(28,30,'랙(보관 토트)','start',19,700)+T(200,128,'보관 토트를 끌어옴','start',18)+T(456,190,'로봇팔','start',19,700)+T(252,408,'주문 토트 2개')+T(500,368,'출고','start',18,700)
E+=N(104,250,1)+N(210,226,2)+N(380,150,3)+N(560,312,4)
STEP_E=['일반 랙에 보관 토트를 둠','로봇이 랙 앞에 서서 보관 토트를 몸체로 끌어옴','실린 로봇팔이 낱개를 집어 주문 토트에 담음','주문 토트를 싣고 출고·인계 지점으로 이동']

# F VLM + 사람
F=FL+R(100,20,262,360,'w')
for col in (110,272):
    for y in range(40,371,26):
        if col==272 and 236<=y<=290: continue
        F+=R(col,y,80,6,'g')
        if (y//26)%2: F+=R(col+10,y-12,16,12,'p')+R(col+40,y-10,20,10,'p')
F+=R(200,250,64,14,'e')+R(300,262,124,8,'g')+R(320,248,18,14,'p')+R(350,250,22,12,'p')+R(386,246,16,16,'p')
F+=f'<line x1="232" y1="24" x2="232" y2="250" class="l2"/>'+f'<path d="M376 30 L392 244" class="beam"/>'
F+=f'<circle cx="480" cy="190" r="18" class="p"/><path d="M480 210 L480 290 M480 230 L420 256 M480 230 L512 280 M480 290 L460 360 M480 290 L500 360" class="body"/>'
F+=tote(510,300,64,32)+R(500,332,84,48,'g')
F+=T(100,408,'트레이를 앞뒤 칸에 보관')+T(374,228,'작업 창구','start',18,700)+T(440,150,'사람이 피킹','start',19,700)+T(242,170,'엘리베이터','start',17)
F+=N(150,26,1)+N(214,232,2)+N(392,290,3)+N(560,286,4)
STEP_F=['트레이를 앞뒤 칸에 촘촘히 보관','엘리베이터가 해당 트레이를 꺼내 작업 창구로','빛 표시가 가리키는 칸에서 사람이 집음','주문 토트에 담고 확인, 트레이는 자동 복귀']

# G 로봇 인계
G=FL+R(30,230,270,22,'g')+''.join(f'<circle cx="{x}" cy="241" r="6" class="k"/>' for x in range(46,300,28))
G+=f'<line x1="60" y1="252" x2="60" y2="380" class="l"/><line x1="270" y1="252" x2="270" y2="380" class="l"/>'
G+=tote(60,196,80,34)+tote(250,196,84,34,'ts')+R(304,230,212,22,'g')+''.join(f'<circle cx="{x}" cy="241" r="6" class="k"/>' for x in range(318,516,28))
G+=R(300,252,220,112,'e',10)+f'<circle cx="330" cy="370" r="9" class="k"/><circle cx="490" cy="370" r="9" class="k"/>'+tote(420,196,84,34)
G+=R(296,150,10,80,'k')+R(514,150,10,80,'k')+f'<path d="M306 168 L514 168" class="beam"/>'+fl('M230 150 L330 150')
G+=''.join(R(x,382,8,8,'k') for x in range(370,452,16))
G+=T(410,320,'배송 로봇(롤러 탑)','middle',19,800).replace('<text','<text class="wt"')+T(30,186,'컨베이어 끝 도크','start',19,700)+T(526,170,'도착 센서','start',17)+T(354,410,'바닥 코드로 정렬','start',17)
G+=N(300,404,1)+N(200,150,2)+N(560,206,3)+N(560,330,4)
STEP_G=['로봇이 바닥 코드를 읽어 도크 끝에 정밀 정렬','도크와 로봇의 롤러가 함께 돌아 토트가 넘어감','도착 센서가 토트 2개를 확인하고 인계 기록','승강기를 호출해 부서로 출발']

CARDS=[
 ('박스 피커','상자 의약품 저장·배출',A,STEP_A,'h','사람 손: 투입만','현재 안'),
 ('큐브형 자동창고 + 로봇팔 포트','소형 품목 저장·낱개 피킹',B,STEP_B,'a','사람 손: 적치만','현재 안, 큐브 단독, A-프레임 + 큐브'),
 ('A-프레임','컨베이어형 자동 배출',C,STEP_C,'h','사람 손: 채널 보충','A-프레임 + 큐브'),
 ('토트 운반 로봇 + 작업대','랙에서 토트를 꺼내 작업대로',D,STEP_D,'a','사람 손: 없음(작업대 로봇팔 시)','토트 운반 로봇 + 로봇팔 작업대'),
 ('로봇팔 탑재 이동 로봇','이동 로봇이 직접 낱개 피킹',E,STEP_E,'a','사람 손: 없음','로봇팔 탑재 이동 로봇(대여)'),
 ('VLM + 사람 피킹','트레이를 사람 앞으로',F,STEP_F,'h','사람 손: 피킹 전부','VLM 3대 + 사람 피킹'),
 ('로봇 인계','컨베이어에서 배송 로봇으로',G,STEP_G,'a','사람 손: 없음','모든 방안 공통'),
]
cards=''.join(f'''<figure class="dcard"><figcaption><h3>{t}</h3><span class="mute">{s}</span> <span class="tag t-{"a" if k=="a" else "h"}">{h}</span></figcaption>
<div class="scroll"><svg class="dg" viewBox="0 0 600 420" role="img" aria-label="{t} 작업 단면도">{svg}</svg></div>
<ol>{"".join(f"<li>{x}</li>" for x in st)}</ol><p class="use">쓰는 방안: {u}</p></figure>''' for t,s,svg,st,k,h,u in CARDS)
SEC=f'''<section class="band" id="work" style="background:var(--card)"><div class="in">
<h2>방안별 작업 모습: 무엇이 움직이고 사람은 어디에 있나</h2>
<p class="mute">장치 단면 개념도. 크기 비율은 맞추지 않음. 번호는 작업 순서, 분홍 상자는 품목, 초록 상자는 빈·토트.</p>
<svg width="0" height="0" style="position:absolute"><defs><marker id="dga" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--emd)"/></marker></defs></svg>
<div class="dgrid">{cards}</div>
<h3 style="margin-top:34px;font-size:22px">토트 운반 로봇을 배송과 잇는 형태</h3>
<p class="mute">토트 운반 로봇이 배송 로봇에 넘기거나 직접 배달할 수 있는지에 대한 판단.</p>
<div class="hgrid">
<div class="hc"><span class="tag t-a">가능</span><h4>고정 인계대를 거쳐 넘김</h4><p>토트 운반 로봇 → 롤러 인계대 → 배송 로봇. 토트를 작업대·컨베이어 입구에 내려놓는 것이 원래 기능이고 여러 개를 한 번에 내리는 하역대도 기성품(TE-O07). 뒤쪽은 로봇 인계 도크와 같은 방식.</p></div>
<div class="hc"><span class="tag t-x">개발 필요</span><h4>로봇끼리 직접 넘김</h4><p>도킹한 배송 로봇 위에 토트 운반 로봇이 토트를 올리는 방식. 조사에서 사례 미확인. 두 로봇의 ±10 mm 정렬, 높이 맞춤, 신호 교환을 따로 개발해야 함 → 고정 인계대 1곳이 싸고 확실.</p></div>
<div class="hc"><span class="tag t-h">어려움</span><h4>토트 운반 로봇이 직접 배달</h4><p>창고 전용 장비: 바닥 QR 등 정해진 길로 주행, 랙 높이까지 닿는 승강 기구, 0.85 m 랙 통로용 차체(TE-P06). 승강기·자동문 연동, 사람 사이 주행 안전, 잠금 칸·수령 인증이 없음. 로봇팔 탑재 이동 로봇도 같은 이유.</p></div>
</div>
<div class="box" style="margin-top:16px"><h3>전제: 토트 하나가 주문 하나일 때만 의미가 있음</h3><ul>
<li>토트 운반 로봇이 나르는 것은 보관용 토트라서 낱개를 주문 토트에 옮겨 담는 피킹 단계가 여전히 중간에 필요 → 배송 로봇에 바로 넘겨도 공정이 줄지 않음</li>
<li>쓰임이 생기는 경우: 부서별 정수 보충 키트처럼 키트 단위로 미리 구성한 토트(구성은 입고 단계에서 유인 가능). 이때 토트 운반 로봇은 완성된 주문 토트의 대기 창고</li>
<li>효과: 밤사이 피킹해 둔 토트를 배송 회차에 맞춰 인계대로 꺼냄 → 피크 시간 배송 로봇 부담 완화</li>
<li>80평에서는 랙 공간이 추가로 필요해 지금 물량(하루 토트 약 200개)이면 컨베이어 대기 구간이 더 단순</li>
</ul></div>
</div></section>
'''
CSS='''.dgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:22px;margin-top:18px}
.hgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:16px;margin-top:12px}
.hc{background:var(--bg);padding:16px 18px;border-top:3px solid var(--ink)}.hc h4{margin:2px 0 6px;font-size:17px}.hc p{font-size:15px;margin:0}.hc .tag{margin:0 0 6px}
.dcard{margin:0;background:var(--bg);padding:18px;border-top:3px solid var(--ink)}
.dcard h3{margin:0 0 2px}.dcard figcaption{font-size:14px}.dcard .tag{margin:6px 0 0}
.dcard ol{margin:8px 0 0;padding-left:22px;font-size:15px}.dcard li{margin-bottom:3px}
.dcard .use{font-size:13.5px;color:var(--mute);margin:8px 0 0}
svg.dg{width:100%;min-width:500px;height:auto;display:block;margin-top:10px}
.dg .w{fill:var(--bg);stroke:var(--line);stroke-width:2.5}.dg .g{fill:var(--gr2);stroke:var(--line);stroke-width:2}
.dg .e{fill:var(--em);stroke:var(--line);stroke-width:2.5}.dg .t{fill:var(--emt);stroke:var(--line);stroke-width:2}
.dg .ts{fill:var(--em);stroke:var(--line);stroke-width:2.5}.dg .p{fill:var(--pk);stroke:var(--line);stroke-width:1.8}
.dg .k{fill:var(--ink)}.dg .l{stroke:var(--line);stroke-width:2.5;fill:none}.dg .l2{stroke:var(--line);stroke-width:1.5;fill:none}
.dg .l3{stroke:var(--line);stroke-width:5}.dg .l4{stroke:var(--emt2);stroke-width:2}
.dg .arm{stroke:var(--ink);stroke-width:12;stroke-linecap:round;stroke-linejoin:round;fill:none}
.dg .fl{stroke:var(--emd);stroke-width:4;fill:none;marker-end:url(#dga)}.dg .dsh{stroke-dasharray:8 6}
.dg .chute{stroke:var(--gr2);stroke-width:16;stroke-linecap:round}.dg .beam{stroke:var(--pki);stroke-width:2.5;stroke-dasharray:6 5;fill:none}
.dg .body{stroke:var(--pki);stroke-width:9;stroke-linecap:round;fill:none}
.dg .nb{fill:var(--pki)}.dg .nt,.dg .wt{fill:#fff}
'''
if __name__=='__main__':
    import sys
    for p in sys.argv[1:]:
        s=open(p).read()
        assert 'id="work"' not in s
        s=s.replace('<section class="band" id="alt">',SEC+'<section class="band" id="alt">',1)
        s=s.replace('@media(max-width:600px){table',CSS+'@media(max-width:600px){table',1)
        s=s.replace('큐브 단독안 등 대안 비교,','방안별 작업 모습 단면도, 큐브 단독안 등 대안 비교,')
        open(p,'w').write(s)
    print('ok')
