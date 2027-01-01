"""Summit grey box: source data, compiled by build_map.py's compiler. Units are metres.
x: defender side (-9) to attacker side (116). z: A (0) to B (125). y = height; both sites and the bottom of mid are at 5.
Outlines were traced from the minimap (scale from the game's own callout positions); floor, ceiling, door and roof heights were read off the
walk-through: the player's place comes from the small map on the screen, the tilt of the view from the foot of the walls.
Run: python3 build_summit.py  ->  writes summit.json. Needs build_map.py and summit_trace.py beside it."""
import sys,math
src=open('build_map.py').read();head,comp=src.split('# ============================ compile')
exec(head[:head.index('# ---- A site')])
from summit_trace import OUTW,HOLEW,bx,ROTW,FOUNT
from shapely.geometry import MultiPolygon
CAP=30.0;Y=5;OUT=OUTW;HOLES=HOLEW
L1=1.1;L2=2.2;TW=3.0      # lobbies and fountain; defender ring; the tower over B Site
HELL=box(-900,-900,-899,-899)
f=lambda b,h,ceil=None:flat(b,Y+h,None if ceil is None else Y+ceil)
def rp(b,ax,a0,h0,a1,h1,steps=0,ceil=None):return ramp(b,ax,a0,Y+h0,a1,Y+h1,steps,None if ceil is None else Y+ceil)
FLOORS=[f(R(-20,-10,130,140),0),
 # attacker spawn, both lobbies, mid top, tiles, fountain, mid bend
 f(R(50.2,42.7,118,103),L1),f(R(73.9,30,118,60),L1),f(R(41.4,43,60,54.4),L1),f(R(49.9,92.5,90,103),L1),
 # tunnels out of spawn
 f(R(92.5,60.3,95.3,65.2),L1,L1+5.4),f(R(85.7,81.1,94.05,85.9),L1,L1+5.4),
 # A Main: six steps down from the lobby arch, then the shop floor, then out to the court
 f(R(74.55,34.5,75.75,42.7),L1,7.9),f(R(68.6,42.6,74.7,44.8),L1,5.6),f(R(59.75,34.5,71.6,42.8),0,7.2),rp(R(71.6,34.5,74.6,42.65),'x',74.4,L1,71.6,0,6,7.2),f(R(59.75,30.5,65,34.6),0,6.2),
 # A Cave, A Art, A Hall
 f(R(15,0,28.3,21.05),0,5.6),f(R(15,20.95,28.9,36.4),0,6.9),f(R(28.85,21.9,30.05,28.2),0,6.15),f(R(14.6,36.2,28.6,54.45),0,6.9),rp(R(14.6,42.4,20.8,54.45),'z',53.4,L2,42.6,0,0,6.9),
 # A Link: in from the garden on a slope, up again to the defender ring
 f(R(22.4,40.6,41.55,54.5),L1,7.6),rp(R(30,35.7,34.6,44.3),'z',36.2,0,42.6,L1,0,7.6),rp(R(22.4,47,25.8,54.5),'z',48,L1,54.4,L2,0,6.6),f(R(41.3,45.5,43.2,49.7),L1,7.0),
 # mid bottom and the steps up to the fountain
 f(R(33.3,61,48.3,84.9),0),rp(R(47.9,63.95,50.35,68.75),'x',48,0,50.2,L1,6,7.0),
 # mid window: down from the ring on both sides
 f(R(25.6,54.4,33.35,80.4),L1,6.9),rp(R(25.6,54.4,33.35,62.35),'z',58,L2,62.3,L1,0,6.9),rp(R(25.6,72.25,33.35,80.4),'z',77,L2,72.3,L1,0,6.9),
 f(R(33.3,64.05,34.4,70.45),L1,6.5),
 # defender ring and spawn
 f(R(-10,54,12.4,80.4),L2),f(R(-10,54,6,72),L2),f(R(12.3,54.4,25.75,60.1),L2,6.9),f(R(12.3,74.5,25.75,80.4),L2,6.9),
 # down to B Gym and B Trophy
 rp(R(6,80.3,12.6,84.2),'z',80.4,L2,84.0,0,12),f(R(20.9,82.6,34.3,91.2),0,5.8),f(R(27.15,84.75,34.3,91.2),0,5.8),rp(R(20.9,80.3,27.3,83.9),'z',80.5,L2,83.7,0,13,6.9),
 # B Main: six steps down from the lobby, a roofed side with a wooden ledge
 rp(R(48.9,100.8,56.1,103.4),'z',100.9,L1,103.2,0,6),f(R(46,103.35,60.1,121),0),f(R(50.75,103.35,60.1,121),0,5.9),
 # the tower over B Site, the slide and the drop room under its far end
 f(R(14.3,104.45,21.45,121.7),TW,8.4),f(R(14.3,104.4,19.55,118.3),TW,7.6),rp(R(14.3,118.3,18.95,121.8),'z',118.4,TW,121.6,0,0,7.6),f(R(14.3,121.6,27.3,126),0,5.2),f(R(21.35,119.5,24.65,121.65),0,4.4)]
WATER=[Polygon([(28.9,4.3),(36,4.3),(36,8.2),(37.8,8.2),(37.8,4.2),(49.2,4.2),(52,7),(52,16.3),(50.4,17.3),(48.1,17.3),(43.7,17.3),(43.7,12.3),(36.1,12.3),(36.1,19.6),(29.8,19.6),(29.8,14.4),(28.5,14.4),(28.5,4.3)])]
FLOORS.append(f(WATER[0].intersection(R(28.5,0,60,40)),-.12))
SURF=list(reversed([('w',WATER[0]),('g',R(28.3,12,55,55)),('g',R(73.9,30,93,54)),('g',R(74,88,86,103)),('p',R(14,20.9,28.9,55)),('p',R(12,54,33.3,80.4)),('p',R(20.9,80.3,35,91.2)),('p',R(33.3,61,48,72)),('o',R(50,43,80,88)),('o',R(22,40,43,54.4)),('o',R(14,104.4,28,126)),('o',R(95,58,118,88)),('p',R(59.7,30.5,74.6,45)),('s',R(-12,-5,120,128))]))
# ================================ boxes
B.clear();VIS=[]
def C(n,h,k='green',y0=0,g=0):
    q=bx(n);b((q[0]+g,q[1]+g,q[2]-g,q[3]-g),y0,y0+h,k)
def tall(x0,z0,x1,z1,lo,hi,k='wall'):b((x0,z0,x1,z1),Y+lo,Y+hi,k,True)     # a piece of wall between two heights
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
# ---- attacker side
C('att',1.9);b((95.4,59.95,116.5,60.35),0,1.15,'ledge');b((101.4,71.2,116.5,71.6),0,1.15,'ledge');b((116.2,62,116.6,69.6),0,1.15,'ledge')
arch((92.6,60.45),(92.6,65.55),L1+2.6,L1+5.0,L1+5.4,.3);arch((95.2,60.0),(95.2,65.1),L1+2.6,L1+5.0,L1+5.4,.3)
arch((85.8,81.2),(85.8,85.8),L1+2.7,L1+5.0,L1+5.4,.3);arch((93.95,81.2),(93.95,85.8),L1+2.7,L1+5.0,L1+5.4,.3)
# ---- A
b([(82.6,33.6),(83.5,33.2),(84.4,33.6),(84.8,34.5),(84.4,35.4),(83.5,35.8),(82.6,35.4),(82.2,34.5)],0,7.5,'wood')                 # the round pillar in the lobby
arch((75.15,34.6),(75.15,42.6),L1+1.9,L1+5.6,7.9,1.05,20)
C('a_main',2.6,'crate');C('a_main_low',.9,'wood');b((68.7,42.72,74.55,43.1),0,.5,'ledge')
arch((60.3,30.6),(60.3,34.55),2.4,5.0,6.2,1.0)
C('a_garden_bush',1.9)
g_=ROTW['garden'];m_=((g_[0][0]+g_[1][0])/2,(g_[0][1]+g_[1][1])/2);n_=((g_[2][0]+g_[3][0])/2,(g_[2][1]+g_[3][1])/2)
b(g_,0,3.8,'green')
arch((36.2,30.15),(36.2,34.45),0,0,0,.1,1) if 0 else None
arch((30.15,36.15),(34.45,36.15),3.4,5.7,7.6,.7)
C('a_site',1.9);C('a_site_back',1.9);C('a_cave',3.2,'metal');C('a_art',1.9,'crate')
arch((28.35,.6),(28.35,8.6),1.8,5.0,5.6,.5,18)
arch((17.35,20.2),(21.45,20.2),2.6,4.9,5.6,1.5)
arch((24.45,35.4),(28.45,35.4),2.8,5.0,6.9,1.5)
b((28.9,22.02,30,22.4),0,5.9,'wood');b((28.9,27.7,30,28.08),0,5.9,'wood')
# ---- A Link
C('a_link',2.0);C('a_link_small',.9,'metal')
arch((42.3,45.65),(42.3,49.55),L1+3.4,L1+5.3,7.0,1.5)
arch((22.55,48.2),(25.65,48.2),L1+2.9,L1+4.3,6.6,.7)
# ---- mid
C('mid_top',2.1,'metal');C('mid_top_small',1.15,'metal');C('mid_green',3.8);C('mid_wall',3.9,'metal');C('tiles',2.5,'metal')
C('mid_bot',2.5,'crate');C('mid_bot_small',.85,'crate')
fx_,fz_,fr_=FOUNT;ring=lambda r,n=10:[(fx_+r*math.cos(i*2*math.pi/n),fz_+r*math.sin(i*2*math.pi/n)) for i in range(n)]
b(ring(2.5),0,.14,'ledge');b(ring(1.75),.14,.95,'ledge')
tall(48.0,64.05,50.25,68.7,6.1,7.0)
tall(33.4,64.1,34.4,70.4,6.4,6.5,'wood')
b((33.4,64.1,34.4,64.5),0,5.3,'wood');b((33.4,70.0,34.4,70.4),0,5.3,'wood')
b(Point(70.6,90.4).buffer(0) if 0 else strip((73.4,85.9),(71.85,90.2),1.3),5.2,8.2,'wall')
# ---- B
C('b_lobby',1.9,'crate');C('b_link',1.9);C('b_site',1.9);C('b_far',1.9);C('b_far_small',.85,'metal');C('trophy',1.9,'crate');C('def',1.9)
b(ROTW['b_site1'],0,1.9,'green');b(ROTW['b_site2'],0,3.4,'metal')
b(R(58.05,103.4,60,120.5),0,.9,'plank')
b((46.5,111.4,49,111.9),0,6.5,'metal');b((46.5,117.1,49,117.6),0,6.5,'metal')
# the porch between B Gym and B Site
tall(21.25,94.25,30.8,97.3,4.3,4.9,'plank');tall(19.45,97.3,21.25,101.2,4.5,5.6,'wall')
# tower: frame round the drop wall and the way out to the gym
b((19.5,109.7,21.4,110.1),0,4.7,'wood');b((19.5,115.3,21.4,115.7),0,4.7,'wood');tall(19.5,109.7,21.4,115.7,7.7,8.4)
b((14.45,104.5,14.9,105.1),0,4.6,'wall')
CALLS=[['A Lobby',83.5,39],['A Main',67,38],['A Garden',44,27],['A Site',46,9],['A Cave',20,6],['A Art',22,28],['A Hall',18,42],['A Link',35,46],['Attacker Side Spawn',106,66],['B Lobby',79,95],['B Main',54,112],['B Site',36,116],['B Link',41,88],['B Gym',13,93],['B Trophy',28,87],['B Tower',17,111],['B Drop',21,123.6],['Mid Top',77,60],['Mid Fountain',62,61],['Mid Bend',50,47.5],['Mid Tiles',70,80],['Mid Bottom',42,67.5],['Mid Window',31,67.2],['Defender Side Spawn',1,63]]
# ================================ buildings: footprint, height of the eaves, rise of the roof, colour (0 green tiles, 1 dark tiles, 2 stone, 3 blue-grey, 4 planted)
BL=[];H_=lambda i:Polygon(HOLEW[i])
def bl(p,eave,rise=0,col=1,D=5,over=.7):BL.append((p.buffer(0),eave,rise,col,D,over))
U=unary_union
bl(U([H_(0),R(59.75,34.5,75.75,44.8),R(59.75,30.5,65,34.6)]).difference(R(75.7,45,83,48)),8.6,4.6,0,6)
bl(R(75.7,46.4,82.2,47.5),6.4,0,0)
bl(U([H_(1),R(85.6,81.1,94.1,85.9)]).difference(R(77.8,51.2,83,53.2)),9.2,5.2,0,7)
bl(R(77.8,51.2,83,53.2),6.4,0,0)
bl(R(92.4,60.3,95.4,65.7),8.0,0,0)
bl(H_(2).difference(R(63,74.9,67.3,76.9)).difference(R(46,107.3,51,111.5)),8.8,4.6,1,6)
bl(R(63,74.9,67.3,76.9),6.2,0,1)
bl(R(46.0,107.3,50.9,111.5),4.0,1.7,1,2.4,.5)
bl(H_(3).difference(R(25,40,41.6,52)),6.2,3.6,1,5)
bl(U([R(25.6,40.6,43.2,51.7),R(30,35.7,34.6,44.3),R(22.4,44,30.2,54.5)]),8.6,3.4,0,5)
bl(H_(4),7.6,3.6,1,5)
bl(R(12.3,54.4,34.4,80.35),11.0,2.4,3,3.4)
bl(R(13.5,61,27.5,73.6),18.0,5.6,3,6)
bl(U([R(14.6,36.3,28.6,54.45),H_(6)]),9.0,3.4,0,5)
bl(R(15,20.9,30.1,36.4),9.0,3.4,0,5)
bl(R(25.2,21.9,30.15,28.2),13.2,2.6,3,2.6)
bl(U([R(14.6,0,28.4,21)]),8.0,0,2)
bl(H_(8),9.2,0,2);bl(H_(7),8.6,0,2)
bl(U([H_(9),R(20.9,80.3,34.3,91.2)]),8.2,3.8,1,5)
bl(Polygon([(28.5,103.1),(37.2,103.1),(37.2,109.8),(28.5,109.9)]),4.7,2.2,4,3.3,.8)
bl(R(14.3,104.4,21.45,126),14.0,3.6,3,3.6);bl(R(19.45,101.15,21.35,104.5),8.0,0,1)
bl(U([R(21.4,119.5,27.3,126),R(24.5,119.5,28.4,121)]),7.0,2.2,1,3)
bl(R(50.75,103.4,60.1,120.6),7.0,3.0,1,5)
bl(R(47.9,64,50.4,68.75),7.4,0,1)
# what stands behind the outer walls, by stretch
ZN=[(R(95.2,40,140,71.8),3.5,0),(R(94.1,71.7,140,100),4.8,1),(R(75.6,10,95,31.9),4.2,2),(R(90,30,95.3,60.1),9.0,2),(R(56.5,0,76,34.7),6.2,0),(R(47.5,0,57.5,20.9),8.6,2),(R(28,-10,48,20),8.6,2),
 (R(85.1,85.5,110,101.5),4.6,1),(R(50,99.5,86,140),10.0,1),(R(28,117,49.2,140),5.6,1),(R(-5,80,15,112),10.0,1),(R(-20,71.4,6.2,90),10.0,1),(R(-5.5,30,14.8,54.6),5.4,2),(R(-30,40,-4,90),3.6,2)]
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
comp=comp.replace("tarp=6,crate=8)","tarp=6,blue=7,crate=8)").replace('assert walk.is_valid','walk=walk.buffer(0)').replace("'map.json'","'summit.json'")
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
    ln=v.boundary.difference(opn.buffer(.06));ln=ln.intersection(AL.boundary.buffer(.03))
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
GATE=[dict(n='A',a=0,x0=29.05,x1=29.65,z0=22.05,z1=28.05,y0=Y,yo=Y+5.9,hs=4.7,btn=[30.12,Y+4.9,33.0,1,0],cab=[[30.18,Y+5.5,33.0],[30.18,Y+7.9,33.0],[30.18,Y+8.35,32.55],[30.18,Y+8.35,28.1]]),
 dict(n='mid',a=0,x0=33.6,x1=34.2,z0=64.1,z1=70.4,y0=Y+L1,yo=Y+6.4,hs=4.15,btn=[44.2,Y+3.9,61.12,0,1],cab=[[44.2,Y+4.5,61.18],[44.2,Y+5.45,61.18],[43.75,Y+5.85,61.18],[35.18,Y+5.85,61.18],[35.18,Y+5.85,64.02],[34.5,Y+5.85,64.06]]),
 dict(n='B',a=0,x0=20.1,x1=20.7,z0=109.75,z1=115.65,y0=Y+TW,yo=Y+7.7,hs=3.6,btn=[21.48,Y+2.95,108.25,1,0],cab=[[21.56,Y+3.55,108.25],[21.56,Y+4.0,108.25],[21.56,Y+4.6,108.95],[21.56,Y+9.2,108.95],[21.56,Y+9.6,109.35],[21.56,Y+9.6,110.1]])]
comp=comp.replace("roof=RO,calls=CALLS)","roof=[],calls=CALLS,split=99,rf=RF,vis=[[r2(v) for v in q] for q in VIS],gate=GATE,ropes=[[16.9,104.15,Y,Y+TW+1.4,16.9,105.7]],slide=[[14.3,118.4,18.9,121.6]],surf=[[k,[r2(v) for q in p.exterior.coords[:-1] for v in q]] for k,p in SURF])")
comp=comp.replace("if g.geom_type=='LineString':","if g.geom_type=='LineString' and not g.is_empty:")
comp=comp.replace("walk=unary_union([walk,HELL.buffer(0)])","")
exec('# '+comp)
print('roof',len(RF))
