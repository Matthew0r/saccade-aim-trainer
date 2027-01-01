"""Bind grey box: source data, compiled by build_map.py's compiler. Units are metres.
x: defender side to attacker side. z: A to B. y = height; the attackers' lobby and B Site are at 5, A Site a flight of steps higher.
Outline from the labelled minimap, steps, boxes, doors and roofs from the angle-guide video. Pieces marked GUESS were not in the footage.
Run: python3 build_bind.py  ->  writes bind.json. Needs build_map.py and bind_trace.py beside it."""
import sys,math
src=open('build_map.py').read();head,comp=src.split('# ============================ compile')
exec(head[:head.index('# ---- A site')])
from bind_trace import OUTW,HOLEW,P as PX,B as QB,S as PS
CAP=30.0;Y=5;OUT=OUTW;HOLES=HOLEW
L1=1.0;L2=2.0;TW=3.0;WN=1.1      # A Site and B Short; A Short and A Lamps; A Tower; B Window
HELL=box(-900,-900,-899,-899)
R_=lambda a,b,c,d:box(*QB(a,b,c,d))
def f(q,h,ceil=None):return flat(q if hasattr(q,'exterior') else R_(*q),Y+h,None if ceil is None else Y+ceil)
def rx(q,y0,h0,y1,h1,steps=0,ceil=None):return ramp(R_(*q),'x',PX(0,y0)[0],Y+h0,PX(0,y1)[0],Y+h1,steps,None if ceil is None else Y+ceil)   # slope along the map's up and down
def rz(q,x0,h0,x1,h1,steps=0,ceil=None):return ramp(R_(*q),'z',PX(x0,0)[1],Y+h0,PX(x1,0)[1],Y+h1,steps,None if ceil is None else Y+ceil)  # slope along its left and right
poly=lambda L:Polygon([PX(*p) for p in L])
FLOORS=[f((100,0,1600,1656),0),
 # defenders: spawn a step up, B Hall runs down to the site (GUESS), A Link runs in level
 f((740,100,1070,500),L1),rz((600,300,770,376),745,L1,620,0,0),f((336,300,607,372),0,4.4),f((336,300,381,414),0,4.4),f((236,412,381,476),0,4.6),f((236,475,302,567),0,4.6),
 f((983,360,1062,482),L1),
 # A Site, and up the steps from the defenders' side to A Tower (GUESS for the steps)
 f((1040,420,1352,670),L1),f((1060,380,1100,500),L1),rz((1045,300,1120,370),1062,L1,1104,TW,11,6.6),f((1104,300,1332,392),TW,6.9),f(poly([(1262,390),(1297,390),(1329,428),(1228,428)]),TW,6.9),
 # A Short, the plaza in front of the teleporter, A Lamps
 f((940,500,1068,909),L2),f((1060,830,1196,909),L2),f((1148,900,1196,962),L2),rx((1100,905,1149,970),913,L2,952,0,11),f((1000,566,1068,722),L2),
 f((1060,568,1186,722),L1),rz((1064,568,1092,722),1068,L2,1090,L1,6),
 f((943,500,1092,567),L2+.08,6.2),rz((1050,498,1092,528),1062,L2+.08,1088,L1,6,6.2),
 # A Bath and A Lobby: the upper half is level with the bath, steps and a slope lead up to it
 f((1228,668,1459,823),L1,5.6),f((1296,822,1452,960),L1),f((1440,798,1556,904),L1),rx((1296,955,1368,1034),960,L1,1030,0),f((1367,955,1450,988),L1),rx((1367,986,1450,1014),988,L1,1012,0,6),
 # the links: steps to both sides (B from the video, A is a GUESS)
 f((606,938,690,1010),L1,4.9),rz((686,958,722,1010),690,L1,718,0,6,4.9),f((718,958,842,1010),0,4.9),f((836,832,947,930),L2),rx((836,912,892,962),916,L2,956,0,11),
 # B Short, its way into the window room, B Exit, the slope down to the fountain
 f((560,700,830,941),L1),f((558,676,826,785),L1),f((566,704,632,757),L1,4.6),rz((485,892,614,941),606,L1,500,0),
 f((481,600,567,812),WN,5.0),
 f((350,648,459,752),0,5.2),
 # the cave
 f((507,1054,741,1126),0,4.8),f((861,1146,1163,1243),0,5.0)]
SURF=[('d',R(-20,-20,130,140)),('s',R_(740,100,1332,392)),('s',R_(983,300,1352,670)),('s',R_(940,500,1196,970)),('s',R_(1186,300,1352,428)),('o',R_(1228,668,1459,823)),('p',R_(943,500,1092,567)),('o',R_(481,600,567,812)),('p',R_(350,648,459,752)),('o',R_(236,412,302,567)),('o',R_(236,412,381,476)),('o',R_(336,300,607,372)),('s',R_(606,938,947,1010)),('s',R_(836,832,947,962))]
B.clear();VIS=[]
def C(q,h,k='green',y0=0):
    a,b_,c,d=QB(*q);b((a,b_,c,d),y0,y0+h,k)
def tall(q,lo,hi,k='wall'):b(QB(*q) if not hasattr(q,'exterior') else q,Y+lo,Y+hi,k,True)
def arch(p,q,spring,crown,hi,t=1.0,n=16,k='wall'):
    """fill over a round opening from p to q: the curve starts at `spring` and its top is at `crown`"""
    (ax,az),(cx,cz)=p,q;L=math.hypot(cx-ax,cz-az);nx,nz=-(cz-az)/L*t/2,(cx-ax)/L*t/2
    yy=lambda u:spring+(crown-spring)*math.sqrt(max(0,1-(2*u-1)**2));V=lambda u,sd:(ax+(cx-ax)*u+nx*sd,az+(cz-az)*u+nz*sd)
    for i in range(n):
        u0,u1=[(1-math.cos(math.pi*j/n))/2 for j in(i,i+1)];y0,y1=yy(u0),yy(u1);y=max(y0,y1);c=[V(u0,1),V(u1,1),V(u1,-1),V(u0,-1)]
        b(c,Y+y,Y+hi,k,True)
        # drawn smooth: the underside, and the sliver between the curve and the block on both faces
        P=lambda q,h:(q[0],Y+h,q[1]);VIS.append([*P(c[0],y0),*P(c[1],y1),*P(c[2],y1),2]);VIS.append([*P(c[0],y0),*P(c[2],y1),*P(c[3],y0),2]);w=0 if y0<y1 else 1
        for a_,b_,sd in((c[0],c[1],1),(c[3],c[2],-1)):VIS.append([*P(a_,y0),*P(b_,y1),*P((a_,b_)[w],y+.03),.83+.17*sd*(nx*.55+nz*.83)/(t/2)])

def dw(a,b_,lo,spring,crown,hi,t=.8,n=16):
    """a pointed or round doorway between two minimap points"""
    arch(PX(*a),PX(*b_),spring,crown,hi,t,n)
# ---- B Site
C((388,497,406,514),1.75);C((388,497,406,514),1.75,'green',1.75)
# the container: open at both ends, you can walk through it
for y in((452,454),(487,489)):C((435,y[0],504,y[1]),2.45,'metal')
tall((435,452,504,489),2.45,2.68,'metal')
C((457,490,503,509),1.3,'metal');C((503,435,523,455),1.65,'metal')
C((327,564,347,603),2.6,'wall');C((544,584,564,600),1.25,'crate')
tall((235,473,248,477),0,4.6);tall((288,473,302,477),0,4.6);tall((248,473,288,477),2.9,4.6)
tall((603,306,611,316),0,4.4);tall((603,360,611,370),0,4.4);tall((603,316,611,360),3.1,4.4)
tall((545,368,583,377),3.1,4.4)
# the window: a sill to climb over, a round top
tall((482,598,507,604),0,6.2);tall((543,598,566,604),0,6.2);tall((507,598,543,604),0,WN+1.05,'wood')
arch(PX(507,601),PX(543,601),3.4,4.5,6.2,.6,16)
# ---- B Window
C((541,660,566,683),.55,'wood');C((545,664,566,679),.55,'wood',.55)
C((482,785,510,811),.55,'wood');C((482,790,505,811),.55,'wood',.55)
tall((563,690,569,709),WN,5.2);tall((563,753,569,812),WN,5.2);dw((566,709),(566,753),WN,3.6,4.3,5.2,.6)
tall((606,752,632,759),0,4.9);dw((631,706),(631,753),0,3.6,4.4,4.9,.6)
# ---- B Garden and B Long
tall((354,645,382,651),0,5.4);dw((382,647),(428,647),0,2.7,4.5,5.6,.8);tall((349,668,355,683),0,5.2);dw((352,683),(352,723),0,2.7,4.3,5.6,.7)
b(poly([(410,750),(457,704),(458,735),(440,750)]),0,.85,'wood')
FX,FZ=PX(407,1014);ring=lambda r,n=8:[(FX+r*math.cos((i+.5)*2*math.pi/n),FZ+r*math.sin((i+.5)*2*math.pi/n)) for i in range(n)]
b(ring(3.2),0,.55,'ledge');b(ring(.9),.55,1.5,'ledge')
# ---- B Short and B Exit
C((691,771,710,788),1.85,'crate');C((691,771,710,788),1.85,'crate',1.85)
tall((710,679,717,705),0,5.2);tall((710,757,717,784),0,5.2)
tall((606,936,640,943),0,5.6);tall((677,936,689,943),0,5.6);dw((640,940),(677,940),0,3.6,4.9,5.6,.7)
# ---- A Site
C((1095,541,1155,565),1.1,'metal');C((1095,541,1150,565),1.75,'metal',1.1);C((1155,541,1174,565),1.7,'green')
C((1221,525,1260,545),1.85);C((1221,525,1260,545),1.85,'green',1.85);C((1221,545,1240,582),1.85)
C((1045,571,1063,603),3.6,'metal');C((1045,603,1063,612),.9,'crate')
C((1163,639,1184,656),1.8,'crate');C((1163,639,1184,656),1.8,'crate',1.8)
C((1335,582,1351,617),1.35,'metal');C((1309,649,1330,665),1.9,'metal');C((1330,649,1351,665),1.0,'metal')
b(Point(*PX(1346,485)).buffer(.45,quad_segs=3),0,3.2,'metal')
tall((1060,497,1092,501),L1,6.2)
tall((1239,663,1250,671),0,6.4);tall((1290,663,1296,671),0,6.4);tall((1250,663,1290,671),L1+2.75,6.4)
tall((1228,425,1329,428),TW,TW+.45,'metal')
tall((1183,306,1188,318),TW,6.9);tall((1183,357,1188,369),TW,6.9);tall((1183,318,1188,357),TW+2.7,6.9)
# ---- A Lamps: pointed doorways
tall((943,565,947,571),L2,6.6);dw((945,568),(977,568),0,L2+2.0,L2+3.3,6.6,.6);tall((1088,500,1092,504),0,6.2);dw((1090,504),(1090,526),0,L2+1.1,L2+2.3,6.2,.5)
# ---- A Short
C((1044,719,1064,760),2.3,'crate');C((1044,760,1064,771),1.0,'crate');C((946,897,1014,907),.9,'wood');C((1180,855,1194,865),1.0,'crate')
b(R_(1148,905,1151,958),0,.65,'ledge');tall((1130,852,1195,856),L2+2.7,6.2)
tall((1100,965,1106,971),0,5.6);tall((1145,965,1151,971),0,5.6);dw((1106,968),(1145,968),0,3.2,4.6,5.6,.7)
tall((942,834,948,843),L2,6.4);tall((942,877,948,909),L2,6.4);dw((945,843),(945,877),0,L2+2.1,L2+3.3,6.4,.7)
# ---- A Bath and A Lobby
tall((1355,820,1375,826),L1,6.4);tall((1403,820,1428,826),L1,6.4);dw((1375,823),(1403,823),0,L1+2.0,L1+3.5,6.4,.7)
C((1298,905,1318,926),1.9,'crate');C((1298,926,1309,936),.9,'crate');C((1426,967,1446,980),1.1,'crate')
C((1240,1092,1262,1112),1.9,'crate');C((1250,1112,1262,1122),.9,'crate')
b(Point(*PX(1108,1046)).buffer(.45,quad_segs=3),0,1.1,'wood');b(Point(*PX(851,848)).buffer(1.0,quad_segs=3),0,4.2,'wood')
tall((1367,962,1448,966),4.7,4.95,'wood')
C((869,986,889,1006),1.9,'crate');C((860,996,869,1006),.9,'crate');C((536,1062,555,1081),1.9,'crate')
CALLS=[[n,*PX(x,y)] for n,x,y in[('A Lobby',1230,1010),('A Short',1060,880),('A Cubby',985,765),('A Teleporter',1030,665),('A Exit',1500,850),('A Bath',1395,715),('A Lamps',975,535),('A Site',1200,500),('A Tower',1250,345),('A Link',862,890),
 ('B Link',650,985),('B Fountain',400,1060),('B Long',318,850),('B Teleporter',285,712),('B Garden',405,690),('B Short',660,850),('B Exit',765,732),('B Window',525,735),('B Site',470,545),('B Elbow',268,530),('B Hall',470,340),('Defender Side Spawn',860,235),('Attacker Side Cave',990,1212),('Attacker Side Spawn',985,1436)]]
# ================================ buildings: eaves height, rise, colour (2 stone, 5 pink plaster, 6 sand, 7 blue plaster, 1 dark metal)
BL=[];H_=lambda i:Polygon(HOLEW[i])
def bl(p,eave,rise=0,col=6,D=5,over=0):BL.append((p.buffer(0),eave,rise,col,D,over))
U=unary_union
bl(H_(0),8.2,0,6);bl(H_(0).intersection(R_(930,480,1062,640)),7.6,0,6);bl(H_(0).intersection(R_(940,700,1004,840)),7.4,0,5);bl(H_(0).intersection(R_(560,370,612,760)),6.8,0,6);bl(H_(0).intersection(R_(620,660,730,800)),5.6,0,7)
bl(H_(1),7.6,0,2);bl(H_(2),7.6,0,5);bl(H_(3),7.8,0,5);bl(H_(4),7.4,0,7);bl(H_(5),7.6,0,7);bl(H_(6),6.4,0,1);bl(H_(7),6.0,0,6)
bl(U([H_(8),R_(943,500,1092,569)]),7.4,0,6)
bl(R_(236,412,381,513),6.4,0,1);bl(R_(336,306,607,372),5.6,0,1)
bl(R_(1104,306,1331,428),8.4,0,1);bl(R_(1045,306,1104,369),7.6,0,2)
bl(R_(1228,669,1458,823),7.8,0,6)
bl(R_(606,938,842,1010),6.6,0,7);bl(R_(566,704,632,757),6.4,0,7);bl(R_(481,600,567,812),8.0,0,7)
bl(R_(350,648,459,752),5.8,0,2);bl(R_(507,1054,741,1126),6.4,0,6);bl(R_(861,1146,1163,1243),6.6,0,6)
ZN=[(R_(100,280,760,660),6.4,1),(R_(100,660,352,1200),6.2,7),(R_(900,0,1656,300),7.4,2),(R_(1331,290,1656,668),6.6,2),(R_(1448,600,1656,880),7.2,5),(R_(1448,880,1656,1200),5.2,5),(R_(1262,1054,1656,1656),5.0,6),(R_(200,1125,900,1656),5.6,6)]
def HB(x,z):
    q=Point(x,z)
    for p,e,*_ in reversed(BL):
        if p.buffer(.03).contains(q):return Y+e
    for p,e,_ in ZN:
        if p.contains(q):return Y+e
    return Y+8.5
comp=comp.replace("lo,hi=f+y0,min(f+y1,max(top(s),y1 if ab else 0)) if y1<90 else top(s)","lo,hi=f+y0,f+y1")
comp=comp.replace("if not N:quad(ax,az,bx,bz,fa,fb,max(t,fb),max(t,fa),0,fa,fb,solid=2,flip=sg<0)","hb=HB(mx-nx*sg*4,mz-nz*sg*4) if not S['ceil'] else t\n            if not N:quad(ax,az,bx,bz,fa,fb,max(hb,fb+.3),max(hb,fa+.3),0,fa,fb,solid=2,flip=sg<0)")
comp=comp.replace("if N['ceil'] and tn<t:quad(ax,az,bx,bz,max(tn,fa),max(tn,fb),t,t,0,fa,fb,solid=1,flip=sg<0)","t_=t if S['ceil'] else hb\n                if N['ceil'] and tn<t_:quad(ax,az,bx,bz,max(tn,fa),max(tn,fb),t_,t_,0,fa,fb,solid=1,flip=sg<0)")
assert comp.count('HB(')==1 and comp.count('t_=t')==1
comp=comp.replace("tarp=6,crate=8)","tarp=6,blue=7,crate=8)").replace('assert walk.is_valid','walk=walk.buffer(0)').replace("'map.json'","'bind.json'")
# ---- roofs: rings drawn in from the eaves, so every corner gets its hip
ROOF_='''
RF=[];RL=[];cov=unary_union([s['p'] for s in sectors if s['ceil']]).buffer(.01);opn=unary_union([s['p'] for s in sectors if not s['ceil']])
def put(p,hf,col,st,un=0):
    for g in getattr(p,'geoms',[p]):
        if g.geom_type!='Polygon' or g.area<.02:continue
        for t in tris(g):
            q=[(x,hf(x,z),z) for x,z in t];u,v,w=q;d=(v[0]-u[0])*(w[2]-u[2])-(w[0]-u[0])*(v[2]-u[2])
            if abs(d)<.004:continue
            ga=((v[1]-u[1])*(w[2]-u[2])-(w[1]-u[1])*(v[2]-u[2]))/d;gb=((v[0]-u[0])*(w[1]-u[1])-(w[0]-u[0])*(v[1]-u[1]))/d
            if math.hypot(ga,gb)>1.6:          # a sliver would stand up like a wall and stop shots: lay it flat
                m_=sorted(c[1] for c in q)[1];q=[(c[0],m_,c[2]) for c in q]
            RF.append([r2(v) for c in q for v in c]+[col,st,un])
done=Polygon()
LV=[]
for p,e,rise,col,D,over in reversed(BL):
    v=p.difference(done);done=done.union(p)
    if v.area>.05:LV.append((v.buffer(-.001).buffer(.001,join_style=2),e,rise,col,D,over))
for v,e,rise,col,D,over in LV:
    for g in getattr(v,'geoms',[v]):
        if g.geom_type!='Polygon' or g.area<.05:continue
        bd=g.exterior;h=lambda x,z,bd=bd,e=e,rise=rise,D=D:Y+e+(rise*min(1,bd.distance(Point(x,z))/D)**1.25 if rise else 0)
        n=1 if not rise else 3;cur=Polygon(g.exterior)
        for i in range(n):
            nx_=cur.buffer(-D/n,join_style=2) if i<n-1 and rise else Polygon();band=cur.difference(nx_)
            for part,st in((band.difference(cov),1),(band.intersection(cov),0)):put(part,h,col,st)
            cur=nx_
            if cur.is_empty:break
        if over and e>3.9:
            ov=g.buffer(over,join_style=2).difference(g).intersection(opn)
            for q,_e,*_r in LV:
                if q is not v:ov=ov.difference(q.buffer(.01))
            put(ov,lambda x,z,g=g,e=e:Y+e-.34*g.distance(Point(x,z)),col,0);put(ov,lambda x,z,g=g,e=e:Y+e-.10-.34*g.distance(Point(x,z)),col,0,1)
    # the wall that shows over a lower neighbour
for i,(v,e,*_r) in enumerate(LV):
    for j,(w,e2,*_r2) in enumerate(LV):
        if e<=e2+.05 or v.distance(w)>.02:continue
        ln=v.boundary.intersection(w.buffer(.02))
        for g in getattr(ln,'geoms',[ln]):
            if g.geom_type!='LineString' or g.length<.08:continue
            c=list(g.coords)
            for (ax,az),(bx_,bz) in zip(c,c[1:]):
                l=math.hypot(bx_-ax,bz-az)
                if l<.05:continue
                mx,mz=(ax+bx_)/2,(az+bz)/2;qx,qz=(bz-az)/l*.05,-(bx_-ax)/l*.05;inside=v.contains(Point(mx+qx,mz+qz));quad(ax,az,bx_,bz,Y+e2,Y+e2,Y+e,Y+e,0,Y+e2,Y+e2,solid=1,flip=inside)
# a coping on the outer walls
band=Polygon(OUT).buffer(1.3,join_style=2).difference(Polygon(OUT)).difference(done.buffer(1.35))
# and the back of every building that stands at the edge of the map
AL=unary_union([v for v,*_r in LV])
for v,e,*_r in LV:
    ln=v.boundary.difference(opn.buffer(.06));ln=ln.intersection(AL.boundary.buffer(.03)).difference(walk.buffer(-.04))
    for g in getattr(ln,'geoms',[ln]):
        if g.geom_type!='LineString' or g.length<.1:continue
        c=list(g.coords)
        for (ax,az),(bx_,bz) in zip(c,c[1:]):
            if math.hypot(bx_-ax,bz-az)>.05:quad(ax,az,bx_,bz,Y-3,Y-3,Y+e,Y+e,0,Y-3,Y-3,solid=1)
for p,e,col in ZN+[(box(-90,-90,190,190),8.5,2)]:
    q=band.intersection(p);band=band.difference(p);put(q,lambda x,z,e=e:Y+e,col,1)
'''
PAINT_='''
# colour every piece of floor by what it is made of
def paint():
    KI=dict(g=1,s=2,m=3,o=4,w=5,p=6,d=7);out=[]
    for t in T:
        if len(t)>9:out.append(t);continue
        P=Polygon([(t[0],t[2]),(t[3],t[5]),(t[6],t[8])])
        if P.area<1e-5:continue
        d=(t[3]-t[0])*(t[8]-t[2])-(t[6]-t[0])*(t[5]-t[2]);a=((t[4]-t[1])*(t[8]-t[2])-(t[7]-t[1])*(t[5]-t[2]))/d;c=((t[3]-t[0])*(t[7]-t[1])-(t[6]-t[0])*(t[4]-t[1]))/d;rest=P
        for k,p in reversed(SURF):
            if rest.is_empty:break
            q=rest.intersection(p);rest=rest.difference(p)
            for g in getattr(q,'geoms',[q]):
                if g.geom_type=='Polygon' and g.area>1e-4:
                    for u in tris(g):out.append([r2(v) for x,z in u for v in(x,t[1]+a*(x-t[0])+c*(z-t[2]),z)]+[KI[k]])
        for g in getattr(rest,'geoms',[rest]):
            if g.geom_type=='Polygon' and g.area>1e-4:
                for u in tris(g):out.append([r2(v) for x,z in u for v in(x,t[1]+a*(x-t[0])+c*(z-t[2]),z)]+[0])
    T[:]=out
paint()
'''
comp=comp.replace("outer=Polygon(OUT).buffer(5",ROOF_+PAINT_+"\nouter=Polygon().buffer(0);_x=Polygon(OUT).buffer(5",1)
comp=comp.replace("    if s['ceil'] and s['ceil']<CAP:\n        for t in tris(s['p']):RO.append","    if 0:\n        for t in tris(s['p']):RO.append")
# the two one-way teleporters: the gate (centre on the wall, which way it faces, floor), then where you come out and which way you look (yaw: 0 = to A, 90 = to the attackers)
def gt(n,x,y,nx,nz,h,w,ox,oy,oh,yaw,ex,ey,enx,enz,eh,ew):
    g=PX(x,y);o=PX(ox,oy);e=PX(ex,ey);return dict(n=n,x=g[0],z=g[1],nx=nx,nz=nz,y=Y+h,w=w,ox=o[0],oz=o[1],oy=Y+oh,yaw=yaw,ex=e[0],ez=e[1],enx=enx,enz=enz,ey=Y+eh)
TP=[gt('A Teleporter',1003,677,0,-1,L2,4.0,790,730,L1,180,824,729,0,1,L1,3.4),
    gt('B Teleporter',236,715,0,-1,0,3.8,1520,852,L1,180,1552,852,0,1,L1,3.6)]
comp=comp.replace("roof=RO,calls=CALLS)","roof=[],calls=CALLS,split=99,rf=RF,vis=[[r2(v) for v in q] for q in VIS],tp=TP,surf=[[k,[r2(v) for q in p.exterior.coords[:-1] for v in q]] for k,p in SURF])")
comp=comp.replace("if g.geom_type=='LineString':","if g.geom_type=='LineString' and not g.is_empty:")
comp=comp.replace("walk=unary_union([walk,HELL.buffer(0)])","")
exec('# '+comp)
print('roof',len(RF))
