"""The debug range: a flat test room built by the same compiler as Haven. Units are metres.
Run: python3 build_range.py  ->  writes range.json. Needs build_map.py beside it."""
import sys
src=open('build_map.py').read();head,comp=src.split('# ============================ compile')
exec(head)
CAP=8.0
OUT=[(0,0),(64,0),(64,42),(0,42)];HOLES=[];HELL=box(1,1,2,2)
FLOORS=[flat(R(-1,-1,65,43),1),ramp(R(46,1,54,5),'x',46,1,54,3.2),flat(R(54,0,60,8),3.2)]
B.clear()
# wall penetration lane: green crates 1, 2, 3 and 4 m thick, one under a tarp, one plain
for i,t in enumerate((1,2,3,4)):b((26,24+i*3,26+t,26+i*3),0,2.2,'green')
b((26,36,27,38),0,2.2,'tarp');b((26,39,27,41),0,2.2,'box')
# corner and doorway for swings
b((30,3,30.6,10),0,99,'wall');b((30,13,30.6,17),0,99,'wall');door(30,10,30.6,13,3.2)
# crates to jump on: 0.9, 1.1 and 2.0 m
b((38,2,40,4),0,.9);b((41,2,43,4),0,1.1);b((38,6,40,8),0,2.0)
b((57,20,59,22),0,2.0);b((57,20,59,22),2.0,4.0)
CALLS=[['%d m'%d,6+d,20.5] for d in(10,20,30,40,50)]+[['Start',6,20.5],['1 m',28.5,25],['2 m',29.6,28],['3 m',30.6,31],['4 m',31.6,34],['Tarp',28.6,37],['Crate',28.6,40],['Door',28,11.5],['Models',44,36]]
exec('# '+comp.replace("'map.json'","'range.json'"))
