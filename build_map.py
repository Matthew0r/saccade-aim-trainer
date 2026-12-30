"""Haven grey box: source data and compiler. Units are metres.
x: defender side (-11) to attacker side (113). z: A (-4) to C (107). y: height, matching Valorant's own z/100.
Outlines were traced from a straightened minimap whose walls fall on a 1 m grid.
Run: python3 build_map.py  ->  writes map.json, which index.html loads."""
import json,sys
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union,polygonize
from shapely import constrained_delaunay_triangles
from shapely.prepared import prep
CAP=9.0
OUT=[(28,-4),(46,-4),(46,.5),(55,.5),(55,-4),(63.3,-4),(63.3,5.2),(70.2,16.5),(70.2,20),(73,20),(73,29),(68.3,29),(68.3,30),(90,30),(90,48),(98,48),(98,41),(108,41),(113.3,49.2),(113.3,62.3),(108,69),(91.2,69),(91.2,89),(86,89),(86,86),(80,86),(80,87),(84,87),(84,103),(73,103),(73,102.5),(70,102.5),(70,98.6),(62,98.6),(62,99.3),(52,99.3),(52,104.6),(40,104.6),(40,107),(26,107),(26,87),(21,87),(21,73),(13,73),(13,58),(2.6,58),(2.6,53.5),(3,53),(3,46),(-2.4,46),(-10.8,36.9),(-6.3,31),(3,31),(3,24),(13,24),(13,5),(23.3,5),(23.3,-2),(28,-2)]
HOLES=[
 [(18.3,9),(28,9),(28,11),(20,11),(20,17),(22,17),(22,24),(18.3,24)],
 [(26,17),(30,17),(30,22),(44,22),(44,17),(46,17),(46,25),(43.8,25),(43.8,29),(47,29),(47,30),(43.8,30),(43.8,40),(51,40),(51,39),(52,39),(52,38),(62,38),(62,37.2),(62.6,37.2),(62.6,41),(74.4,41),(74.4,37),(75,37),(75,38.2),(78,41),(80.6,41),(80.6,42.95),(80,42.95),(80,42),(62,42),(62,47),(48,47),(48,50),(47,50),(47,41),(39,41),(39,39),(41,39),(41,24),(26,24)],
 [(49,29),(50.6,29),(50.6,25),(50,25),(50,15.3),(54.3,15.3),(54.3,7),(46,7),(46,5),(55,5),(62,16.7),(62,24),(59,24),(59,29),(64,29),(64,30),(62.5,30),(62.5,34.4),(61.9,34.4),(60.5,33),(52,33),(52,30),(49,30)],
 [(18.3,30),(33,30),(33,39),(35.2,39),(35.2,41),(30,41),(26.9,44),(26.9,47),(21,47),(21,55),(26.9,55),(26.9,58),(30,61),(31.2,61),(31.2,63),(29,63),(29,69),(18.7,69),(18.7,47),(9.2,47),(9.2,36.2),(18.3,36.2)],
 [(35,61),(47,61),(47,54),(48,54),(48,61),(54,61),(54,57),(62,57),(62,63),(58,63),(58,66),(57,66),(57,63),(37.6,63),(37.6,72.75),(37,72.75),(37,65),(35.5,65),(35.5,63),(35,63)],
 [(26,76),(30.6,76),(31,76.9),(36,76.9),(36.6,76),(37,75.45),(37.6,75.45),(37.6,76),(42,76),(42,74),(45,74),(45,84),(40,84),(40,81),(26,81)],
 [(49,74),(57,74),(57,71),(58,71),(58,74),(79.2,74),(79.2,64.6),(80,64.6),(80,69),(84,69),(84,77),(73,77),(73,86),(76,86),(76,87),(75,87),(75,89),(73,89),(73,94),(68.2,94),(68.2,89),(61,89),(61,94),(52,94),(52,84),(49,84)],
 [(76.2,46.2),(80,46.2),(80,45.45),(80.6,45.45),(80.6,48),(84,48),(84,56),(80,56),(80,60),(73,60),(73,62),(71,62),(71,58.2),(76.2,58.2)],
 [(89,51.7),(98,51.7),(98,65),(89,65)]]
HELL=box(19.2,1.0,23.31,5)
R=box
def ramp(b,ax,a0,h0,a1,h1,steps=0,ceil=None):return dict(p=b,ax=ax,a0=a0,h0=h0,a1=a1,h1=h1,steps=steps,ceil=ceil)
def flat(b,h,ceil=None):return dict(p=b,ax='x',a0=0,h0=h,a1=1,h1=h,steps=0,ceil=ceil)
# later rows paint over earlier ones
FLOORS=[
 flat(R(-20,-10,50,80),3),flat(R(20,79,52,110),2),
 # defender side to C
 ramp(R(20,75.4,26,79),'z',75.4,3,79,2,6),
 # A long, lobby, garden, spawn
 flat(R(46,-5,75,29),1),ramp(R(46,0,54,5.1),'x',46.5,3,54,1,0),flat(R(46,-5,46.01,5),3),flat(R(43,5.05,54.4,22),3),
 ramp(R(58,17.5,71,22.7),'z',17.5,1,22.7,3,7),flat(R(57,22.7,75,30),3),flat(R(71,19.9,75,22.8),3),flat(R(61.9,29,75,42),3,8.6),flat(R(74.4,29,113.4,57),3),
 # sewer
 ramp(R(53,30,62,39),'x',53,0,61,3,0,None),flat(R(43,29,53,41),0,4.2),ramp(R(45.9,17,50.1,29),'z',29,0,17.6,3,0),flat(R(43.7,25,51,30),0,None),ramp(R(45.9,17,50.1,27),'z',27,0,17.6,3,0),
 # B and courtyard
 flat(R(26.8,40.9,47.05,61.1),3,10.4),flat(R(20.9,46.9,26.9,55.1),3,7.6),flat(R(47,46,54.1,61.1),3),ramp(R(53,46,60.5,57.1),'x',53,3,60.5,1,9),flat(R(60.5,41.9,71,74),1),
 flat(R(71,41.9,80.1,58.3),3,7.8),
 # mid doors and garage
 flat(R(57,60,80,74.1),1),flat(R(68.5,60,80,74.1),1,6.6),flat(R(41.9,62.9,57.5,74.1),1,7.2),flat(R(37.5,62.9,42,76.1),3,7.6),ramp(R(44.9,74,49.1,84.1),'z',74,1,84,2,0,5.6),
 # C
 ramp(R(52,93.9,60,99.4),'x',52,2,60,1,0),flat(R(60,93.9,70,99.4),1),flat(R(69.9,86.9,84.1,103.1),1),flat(R(72.9,69,91.3,89.1),1),
 flat(R(60.9,88.9,68.3,94),2),ramp(R(66,92,68.3,94),'z',94,1,92,2,3),
 # attacker spawn stairs
 flat(R(79.9,56,91.3,70),1),ramp(R(83.9,53.4,89.1,58.6),'z',58.6,1,53.4,3,8),flat(R(98,40,114,70),3),ramp(R(91.2,64.9,96,69.1),'x',91.2,1,96,3,7),flat(R(96,64.9,98.1,69.1),3),
 # A tower and the garage under it
 ramp(R(12.9,13,18.4,23.6),'z',23.6,3,13,9,20,13.2),flat(R(12.9,4.9,18.4,13),9,13.2),flat(R(12.9,-3,28,9.02),9,13.2),flat(HELL,3,7.1),flat(R(23.3,1.0,28,7.3),3,13.2),flat(R(19.2,5,23.31,7.3),3,13.2),
 flat(R(21.9,17,26.1,24.1),3,7.2)]
# brushes: solid prisms. (polygon, bottom above floor, top above floor, kind) kind: box / wall / wood / ledge / crate (wooden, shots pass).  abs=True uses absolute heights
B=[]
def b(p,y0,y1,k='box',ab=False):B.append((p if hasattr(p,'exterior') else (R(*p) if len(p)==4 and not hasattr(p[0],'__len__') else Polygon(p)),y0,y1,k,ab))
def stack(x0,z0,x1,z1,n=2,s=2.0,k='box'):
    for i in range(n):b((x0,z0,x1,z1),i*s,(i+1)*s,k)
# doorway: header plus side posts. axis 'x' means the wall runs along z and you walk along x
def door(x0,z0,x1,z1,h,post=.06,out=.34):
    ax='x' if (x1-x0)<(z1-z0) else 'z';e=.12
    if ax=='x':
        b((x0-e,z0-out,x1+e,z0+post),0,h,'wood');b((x0-e,z1-post,x1+e,z1+out),0,h,'wood');b((x0-e,z0-out,x1+e,z1+out),h,h+.38,'wood');b((x0+.015,z0,x1-.015,z1),h+.38,99,'wall')
    else:
        b((x0-out,z0-e,x0+post,z1+e),0,h,'wood');b((x1-post,z0-e,x1+out,z1+e),0,h,'wood');b((x0-out,z0-e,x1+out,z1+e),h,h+.38,'wood');b((x0,z0+.015,x1,z1-.015),h+.38,99,'wall')
def strip(p,q,w):return LineString([p,q]).buffer(w/2,cap_style=2)
# ---- A site
half=[(34.0,4.2),(36.2,3.6),(37.35,7.45),(35.05,8.1)];rest=[(35.05,8.1),(37.35,7.45),(38.5,11.3),(36.1,12.0)]
b(half,0,2.0,'green');b([(34.7,6.8),(36.97,6.15),(37.35,7.45),(35.05,8.1)],2.0,2.6);b(rest,0,1.1,'green');b(rest,1.1,3.6,'tarp')
b((44,5,46,9),0,2,'crate');b((44,5,46,9),2,4,'crate');b((46,7,48,9),0,2,'crate');b((46,7,48,9),2,4,'crate')
stack(44,15.3,46,17,2,2.0,'crate');stack(20,11,22,13,2,2.0,'crate');b((28,-4,30,-2),0,1.1);b((28,-4,29.6,-2.6),1.1,1.8)
# tower window wall
for z0,z1 in((-2,.7),(6.1,9)):b((27.7,z0,28,z1),9,13.2,'wall',True)
# the wooden panel beside the window: bullets go through it
b((27.7,3.5,28,6.1),9,12.0,'plank',True);b((27.7,3.5,28,6.1),12.0,13.2,'wall',True)
b((27.6,.7,28,3.5),9,10.05,'wood',True);b((27.7,.7,28,3.5),12.0,13.2,'wall',True)
# the floor of A Tower, over Hell: bullets go through it
b((23.3,1.0,28,7.3),7.1,9,'deck',True);b((19.2,5,23.31,7.3),7.1,9,'deck',True)
stack(20.5,1.0,23.1,2.7,2,2.05,'green')
# ---- A long
b([(61.45,6.2),(63.48,4.78),(64.58,6.48),(62.6,7.9)],0,3.2);b((71,20,73,20.9),0,1.8);b((71,20.9,73,21.7),0,.9)
door(64,29,68.3,30,3.4);door(74.4,34,75,37,3.5);door(62,34.4,62.6,37.2,3.0);door(47,29,49,30,2.8)
b((74.4,30,75,34),0,99,'wall')
stack(72.4,30,74.4,32,2,1.6);b((72.5,30,74.4,31.6),3.2,3.75);b((68,38,70,41),0,1.95,'crate');b((67,39.4,68,41),0,.9,'crate')
b((44,38,46,40),0,1.7);b((46,38.7,47,40),0,.8)
# ---- garden
b([(75,30),(90,30),(90,41),(87,41),(87,33),(75,33)],0,1.1,'ledge');b([(75,30),(90,30),(90,40),(88,40),(88,32),(75,32)],1.1,2.0,'ledge')
stack(88,46,90,48,2,2.0,'crate')
# ---- mid window
door(80,42.95,80.6,45.45,3.1)
b((71,42,71.6,49),0,99,'wall');b((71,55,71.6,58.2),0,99,'wall');b((70.9,49,71.7,55),1,4.0,'wood',True);b((70.9,49,71.7,55),6.4,6.75,'wood',True);b((71,49,71.6,55),6.75,9,'wall',True)
b([(68,48),(71,48),(71,56),(68,56)],0,1.0,'ledge');b((69,49,71,55),1.0,2.0,'ledge')
stack(60,47,62,49,1,2.0,'crate')
# ---- mid doors
b((71,62,73,64),0,2.0,'crate');b((73,60,74,64),0,1.0);b((66,72,68,74),0,2.95,'crate');b((67,71,68,72),0,1.0,'crate');b((78.4,64.6,79.2,65.6),0,3.2,'wood');door(79.2,60,80,64.6,3.4)
b((56.9,66,58.1,66.3),0,4,'wood');b((56.9,70.7,58.1,71),0,4,'wood');b((56.9,66,58.1,71),4,4.4,'wood');b((57,66,58,71),4.4,99,'wall')
b(strip((57.6,66.3),(58.8,68.5),.2),0,3.9,'metal');b(strip((57.4,70.7),(56.1,68.6),.2),0,3.9,'metal')
# ---- garage and C window
b((50.4,63,52.4,65),0,1.4);b((50.5,63,52.3,64.9),1.4,3.7);b(Point(56.44,63.56).buffer(.56,quad_segs=3),0,1.85,'wood')
b((42,63,42.7,66.3),0,99,'wall');b((42,70.8,42.7,74),0,99,'wall');b((41.9,66.3,42.8,70.8),1,3.9,'wood',True);b((41.9,66.3,42.8,70.8),6.4,6.75,'wood',True);b((42,66.3,42.7,70.8),6.75,9,'wall',True);b((42.8,65.8,44.7,71.4),0,1.0,'ledge');b((42.8,66.6,43.8,70.6),1.0,1.95,'ledge')
door(37,72.75,37.6,75.45,3.1);door(45,83.4,49,84,3.3)
# ---- B site
b([(34,46),(39,46),(39,49.2),(41,49.2),(41,53),(39,53),(39,56),(34,56)],0,4.0,'metal')
b((45,41,47,43.3),0,1.9);b((44,41,45,42.2),0,1.1);b((38,59,40.4,61),0,3.2,'crate');b((40.4,59,42.4,61),0,3.4,'crate');b((42.4,59,44.4,61),0,3.4,'crate');b((44.4,59,47,61),0,3.4,'crate')
b((21,47,22.1,55),0,1.0,'ledge');b((26.5,49,26.9,53),0,2.9,'wood')
door(31.2,61,35,63,3.2);door(35.2,39,39,41,3.2);b((46.88,49.66,48.12,50.06),3,9.1,'wood',True);b((46.88,53.94,48.12,54.34),3,9.1,'wood',True);b((46.88,49.66,48.12,54.34),9.1,9.48,'wood',True);b((47.9,48.75,48.25,50),3,10.1,'wood',True);b((47.9,54,48.25,55.25),3,10.1,'wood',True);b((47.9,48.5,48.45,55.5),10.1,12.0,'wood',True);b((47.02,47,48.01,50.03),CAP-.02,12.6,'wall',True);b((47.02,53.97,48.01,57),CAP-.02,12.6,'wall',True);b((47.02,50.03,48,53.97),9.4,12.6,'wall',True)
# ---- links and defender side
b((28.5,28,30.5,30),0,2.0,'crate');b((27.5,29,28.5,30),0,1.0,'crate')
b((21,85,23,87),0,2.0);b((-4.5,31,-1.2,31.8),0,1.0);b([(-3,44.3),(-1.2,44.3),(-1.2,46),(-2.4,46),(-3.2,45.1)],0,1.4)
door(22,23.6,26,24.1,3.8);door(22,17,26,17.5,3.8)
# ---- C site
b((36,87,38,91),0,2.2,'green');b((36,91,38,95),0,.9,'green');b((36,91,38,95),.9,4.65,'tarp');b((36,87.4,38,91),2.2,3.4,'tarp');b((38,87,40,89),0,2.2,'green');b((34,101,40,107),0,1.75,'metal');b((32,106.1,34,107),0,.85)
stack(26,96.2,28,98.2,2,2.3,'green');stack(50,90,52,92,2,2.0,'green');b((34,81,36,83),0,.9);b((36,81,40,83),0,.9);b((36,81.3,40,82.8),.9,1.7)
# ---- C long and lobby
b([(73,89),(75,89),(73,91)],0,1.25);door(76,86,80,87,3.3);b((73,84,75,86),0,1.05,'crate');b((73,84,75,86),1.05,2.1,'crate');b((73,83,74,84),0,1.05,'crate')
stack(84,75,86,77);b((80,67,82,69),0,1.6);b((80,66,81,67),0,.8);b((61,93.6,66,94),0,.25,'ledge')
CALLS=[["A Garden",83.2,39],["A Link",22.8,27.6],["A Lobby",67.4,35.6],["A Long",61,7.9],["A Sewer",50.8,35.5],["A Site",40.5,3.5],["Attacker Side Spawn",103.6,55],["B Back",23.4,50.3],["B Site",32,51.2],["C Link",30,70.9],["C Lobby",78,82],["C Long",76,97],["C Garage",50,68.2],["C Window",40.1,70.1],["C Site",32,93.8],["C Cubby",64.4,91.2],["Defender Side Spawn",-3,38.5],["Mid Doors",67.4,68.5],["Mid Courtyard",65,52],["Mid Window",74.3,50.5],["A Tower",20.5,7.2]]

# ============================ compile ============================
def H(s,x,z):
    t=((x if s['ax']=='x' else z)-s['a0'])/(s['a1']-s['a0']);return s['h0']+(s['h1']-s['h0'])*min(1,max(0,t))
walk=Polygon(OUT,HOLES);assert walk.is_valid
walk=unary_union([walk,HELL.buffer(0)])
sectors=[];taken=None
for f in reversed(FLOORS):
    p=f['p'].intersection(walk)
    if taken is not None:p=p.difference(taken)
    taken=f['p'] if taken is None else taken.union(f['p'])
    for g in getattr(p,'geoms',[p]):
        if g.geom_type=='Polygon' and g.area>.02:
            # split ramps where they reach full height so heights stay linear
            sectors.append(dict(f,p=g))
left=walk.difference(taken)
assert left.area<.05,left.bounds
split=[]
for s in sectors:
    if s['h0']!=s['h1']:
        lo,hi=min(s['a0'],s['a1']),max(s['a0'],s['a1']);big=200
        for a,b_,k in((-big,lo,0),(lo,hi,1),(hi,big,0)):
            q=s['p'].intersection(R(a,-big,b_,big) if s['ax']=='x' else R(-big,a,big,b_))
            for g in getattr(q,'geoms',[q]):
                if g.geom_type=='Polygon' and g.area>.01:split.append(dict(s,p=g,steps=s['steps'] if k else 0))
    else:split.append(s)
sectors=split
for s in sectors:s['pp']=prep(s['p'])
def sect(x,z):
    q=Point(x,z)
    for s in sectors:
        if s['pp'].contains(q):return s
    return None
r2=lambda v:round(float(v),3)
W=[];T=[];C=[];CE=[];BR=[];TOPS=[]
KIND=dict(wall=0,box=1,wood=2,ledge=3,metal=4,green=5,tarp=6,crate=8,plank=9,deck=10)
top=lambda s:s['ceil'] if s['ceil'] else max(CAP,0)
def quad(ax,az,bx,bz,a0,b0,b1,a1,k,ba,bb,solid=1,flip=False):
    # vertex order puts the visible side on (dz,-dx)
    if flip:ax,az,bx,bz,a0,b0,b1,a1,ba,bb=bx,bz,ax,az,b0,a0,a1,b1,bb,ba
    if max(b1-b0,a1-a0)<.01:return
    W.append([r2(v) for v in(ax,az,bx,bz,a0,b0,b1,a1)]+[k,r2(ba),r2(bb),solid])
lines=unary_union([s['p'].boundary for s in sectors])
for ln in getattr(lines,'geoms',[lines]):
    c=list(ln.coords)
    for (ax,az),(bx,bz) in zip(c,c[1:]):
        L=((bx-ax)**2+(bz-az)**2)**.5
        if L<.01:continue
        nx,nz=(bz-az)/L*.012,-(bx-ax)/L*.012;mx,mz=(ax+bx)/2,(az+bz)/2
        for sg in(1,-1):
            S=sect(mx+nx*sg,mz+nz*sg);N=sect(mx-nx*sg,mz-nz*sg)
            if not S:continue
            fa,fb=H(S,ax,az),H(S,bx,bz);t=top(S)
            if not N:quad(ax,az,bx,bz,fa,fb,max(t,fb),max(t,fa),0,fa,fb,solid=2,flip=sg<0)
            else:
                na,nb=H(N,ax,az),H(N,bx,bz)
                if na>fa+.01 or nb>fb+.01:quad(ax,az,bx,bz,fa,fb,max(fb,min(nb,t)),max(fa,min(na,t)),0,fa,fb,solid=2,flip=sg<0)
                tn=top(N)
                if N['ceil'] and tn<t:quad(ax,az,bx,bz,max(tn,fa),max(tn,fb),t,t,0,fa,fb,solid=1,flip=sg<0)
# stairs are walked as a slope but drawn as flat treads: fill what is left open between the two, along the walls, the open sides and the top edge
def tread(S,x,z):
    lo,hi=min(S['a0'],S['a1']),max(S['a0'],S['a1']);n=S['steps'];w=(hi-lo)/n;up=(S['h1']-S['h0'])*(S['a1']-S['a0'])>0;i=min(n-1,max(0,int(((x if S['ax']=='x' else z)-lo)/w)));hl,hh=sorted((S['h0'],S['h1']))
    return hl+(hh-hl)*((i if up else n-1-i)+.5)/n
for ln in getattr(lines,'geoms',[lines]):
    c=list(ln.coords)
    for (ax,az),(bx,bz) in zip(c,c[1:]):
        L=((bx-ax)**2+(bz-az)**2)**.5
        if L<.01:continue
        nx,nz=(bz-az)/L*.012,-(bx-ax)/L*.012;mx,mz=(ax+bx)/2,(az+bz)/2
        for sg in(1,-1):
            S=sect(mx+nx*sg,mz+nz*sg);N=sect(mx-nx*sg,mz-nz*sg)
            if not S or not S['steps']:continue
            u0,u1=(ax,bx) if S['ax']=='x' else (az,bz);cuts=[0,1]
            if abs(u1-u0)>1e-4:
                lo,hi=min(S['a0'],S['a1']),max(S['a0'],S['a1']);h_=(hi-lo)/S['steps']/2
                cuts+=[q for q in((lo+i*h_-u0)/(u1-u0) for i in range(2*S['steps']+1)) if 1e-4<q<1-1e-4]
            cuts.sort()
            for p,q in zip(cuts,cuts[1:]):
                px,pz,qx,qz=ax+(bx-ax)*p,az+(bz-az)*p,ax+(bx-ax)*q,az+(bz-az)*q;y=tread(S,(px+qx)/2+nx*sg*.5,(pz+qz)/2+nz*sg*.5);ha,hb=H(S,px,pz),H(S,qx,qz)
                if N and N['steps']:
                    yn=tread(N,(px+qx)/2-nx*sg*.5,(pz+qz)/2-nz*sg*.5)
                    if y>yn+.004:quad(px,pz,qx,qz,yn,yn,y,y,3,yn,yn,0,flip=sg>0)
                elif ha+hb>2*y+.004:
                    if N and not(H(N,ax,az)>H(S,ax,az)+.01 or H(N,bx,bz)>H(S,bx,bz)+.01):quad(px,pz,qx,qz,y,y,max(y,hb),max(y,ha),3,y,y,0,flip=sg<0)
                elif ha+hb<2*y-.004 and (N or 'OPL' in globals() and OPL.distance(Point(mx,mz))<.03):
                    na,nb=(max(ha,H(N,px,pz)),max(hb,H(N,qx,qz))) if N else (ha,hb)
                    if na<y-.004 or nb<y-.004:quad(px,pz,qx,qz,min(y,na),min(y,nb),y,y,3,min(y,na),min(y,nb),0,flip=sg>0)
def tris(p):return [list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(p).geoms]
for s in sectors:
    for t in tris(s['p']):
        C.append([r2(v) for x,z in t for v in(x,H(s,x,z),z)])
        if s['ceil']:CE.append([r2(v) for x,z in t for v in(x,s['ceil'],z)])
    if s['steps']:
        lo,hi=min(s['a0'],s['a1']),max(s['a0'],s['a1']);n=s['steps'];w=(hi-lo)/n;up=(s['h1']-s['h0'])*(s['a1']-s['a0'])>0
        for i in range(n):
            a,b_=lo+i*w,lo+(i+1)*w;q=s['p'].intersection(R(a,-99,b_,199) if s['ax']=='x' else R(-99,a,199,b_));hl,hh=sorted((s['h0'],s['h1']));k=i if up else n-1-i;y=hl+(hh-hl)*(k+.5)/n
            for g in getattr(q,'geoms',[q]):
                if g.geom_type!='Polygon':continue
                for t in tris(g):T.append([r2(v) for x,z in t for v in(x,y,z)])
            e=a if up else b_;prev=hl+(hh-hl)*max(0,k-.5)/n if k else hl
            q=s['p'].intersection(LineString([(e+(.001 if up else -.001),-99),(e+(.001 if up else -.001),199)]) if s['ax']=='x' else LineString([(-99,e+(.001 if up else -.001)),(199,e+(.001 if up else -.001))]))
            for g in getattr(q,'geoms',[q]):
                if g.geom_type=='LineString':
                    (ax,az),(bx,bz)=g.coords[0],g.coords[-1];w_=((bz-az) if s['ax']=='x' else -(bx-ax))*(-1 if up else 1)
                    if w_<0:ax,az,bx,bz=bx,bz,ax,az
                    quad(ax,az,bx,bz,prev,prev,y,y,3,prev,prev,0)
    else:
        for t in tris(s['p']):T.append([r2(v) for x,z in t for v in(x,H(s,x,z),z)])
for p,y0,y1,k,ab in B:
    assert p.is_valid,(k,y0)
    q_=p.intersection(walk);c=q_.representative_point();s=sect(c.x,c.y) or sect(c.x+.03,c.y+.03) or sect(c.x-.03,c.y-.03)
    assert s,('brush outside map',p.bounds)
    f=0 if ab else min(H(q,x,z) for x,z in p.exterior.coords[:-1] for q in[sect(x+(c.x-x)*.02,z+(c.y-z)*.02) or s])
    base=H(s,c.x,c.y) if not ab else H(s,c.x,c.y)
    lo,hi=f+y0,min(f+y1,max(top(s),y1 if ab else 0)) if y1<90 else top(s)
    if hi-lo<.02:continue
    pts=list(p.exterior.coords)[:-1]
    if not p.exterior.is_ccw:pts=pts[::-1]
    for (ax,az),(bx,bz) in zip(pts,pts[1:]+pts[:1]):quad(ax,az,bx,bz,lo,lo,hi,hi,KIND[k],base,base)
    BR.append([r2(lo),r2(hi),KIND[k],[r2(v) for q in pts for v in q]])
    for t in tris(p):TOPS.append([KIND[k],r2(lo),r2(hi)]+[r2(v) for q in t for v in q])
outer=Polygon(OUT).buffer(5,join_style=2).difference(walk)
RO=[]
for g in getattr(outer,'geoms',[outer]):
    for t in tris(g):RO.append([r2(v) for q in t for v in q])
for s in sectors:
    if s['ceil'] and s['ceil']<CAP:
        for t in tris(s['p']):RO.append([r2(v) for q in t for v in q]+[1])
json.dump(dict(cap=CAP,walls=W,floor=T,ground=C,ceil=CE,brush=BR,tops=TOPS,roof=RO,calls=CALLS),open(sys.argv[1] if len(sys.argv)>1 else 'map.json','w'),separators=(',',':'))
import os
if os.environ.get('STAIRS'):print('STAIRS',json.dumps([[r2(v) for v in(s['p'].centroid.x,s['p'].centroid.y,s['a0'],s['h0'],s['a1'],s['h1'])]+[s['ax']] for s in sectors if s['steps'] and s['p'].area>.6]))
print('sectors',len(sectors),'walls',len(W),'floor',len(T),'ground',len(C),'brushes',len(BR),'area',round(walk.area))
