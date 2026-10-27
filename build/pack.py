"""Synthetic nesting toy for the EZNest landing figure.
All shapes are generic geometry in abstract units (not mm). No customer or sample data.
Outputs parts.json: per part kind/params/colour, bin home pose, row-layout pose, nested pose, lengths."""
import json, math, random
from shapely.geometry import Polygon, Point, box
from shapely import affinity
from shapely.prepared import prep
from shapely.ops import unary_union

W = 44.0        # roll width (abstract units)
GAP = 2.0       # min gap between parts (abstract units)

def rrect(w,h,r,n=3):
    pts=[]
    for cx,cy,a0 in [(w/2-r,-h/2+r,-90),(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180)]:
        for i in range(n+1):
            a=math.radians(a0+90*i/n); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts
def circle(r,n=16): return [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n)) for i in range(n)]
def ngon(r,n,rot=0): return [(r*math.cos(rot+2*math.pi*i/n), r*math.sin(rot+2*math.pi*i/n)) for i in range(n)]
def star(R,r,n=5): return [((R if i%2==0 else r)*math.cos(-math.pi/2+math.pi*i/n),(R if i%2==0 else r)*math.sin(-math.pi/2+math.pi*i/n)) for i in range(2*n)]
def semi(r,n=10): return [(r*math.cos(math.pi*i/n), -r*math.sin(math.pi*i/n)+r/2) for i in range(n+1)]
def centered(pts):
    p=Polygon(pts); c=p.centroid; return [(x-c.x,y-c.y) for x,y in pts]

SPEC=[ # kind, params, colour index (0 blue,1 ochre,2 sage,3 slate,4 wash)
 ('rrect',(20,14,3),0),('circle',(8,),1),('hex',(8,),2),('pill',(22,8),3),('tri',(18,),0),('star',(9.5,4.4),1),
 ('rrect',(12,12,2),2),('circle',(5.5,),3),('semi',(9,),0),('pill',(16,7),1),('rrect',(24,10,2),2),('hex',(6,),3),
 ('tri',(12,),1),('circle',(6.5,),0),
]
def poly_of(kind,p):
    if kind=='rrect': pts=rrect(*p)
    elif kind=='circle': pts=circle(*p)
    elif kind=='hex': pts=ngon(p[0],6,math.pi/6)
    elif kind=='pill': pts=rrect(p[0],p[1],p[1]/2,n=4)
    elif kind=='tri': pts=ngon(p[0]/math.sqrt(3),3,-math.pi/2)
    elif kind=='star': pts=star(*p)
    elif kind=='semi': pts=semi(*p)
    return centered(pts)

def placed(local,x,y,rot):
    g=Polygon(local); g=affinity.rotate(g,rot,origin=(0,0)); return affinity.translate(g,x,y)

parts=[]
for i,(k,p,c) in enumerate(SPEC):
    parts.append(dict(id=i,kind=k,params=list(p),color=c,local=[[round(a,2),round(b,2)] for a,b in poly_of(k,p)]))

# ---- row layout (baseline): input order, no rotation, columns across the roll width
def row_layout(order=None):
    order = order if order is not None else list(range(len(parts)))
    u=0.0; colw=0; v=0.0; res={}
    for i in order:
        pt=parts[i]; g=Polygon(pt['local']); minx,miny,maxx,maxy=g.bounds; w=maxx-minx; h=maxy-miny
        if v>0 and v+h>W:
            u+=colw+GAP; v=0; colw=0
        res[pt['id']]=(u-minx, v-miny, 0.0)
        v+=h+GAP; colw=max(colw,w)
    return res,u+colw
# baseline = simple row layout in a random input order; use the MEDIAN of 301 random orders (seeds 0..300) so it is typical, not a worst case
_c=[]
for _s in range(301):
    _o=list(range(len(parts))); random.Random(_s).shuffle(_o); _c.append((row_layout(_o)[1],_s,_o))
_c.sort(); ROW_ORDER=_c[150][2]; ROW_SEED=_c[150][1]
rows,Lb=row_layout(ROW_ORDER)

# ---- nested layout: biggest first, 15 deg rotations, lowest-length placement
def nest():
    order=sorted(parts,key=lambda p:-Polygon(p['local']).area)
    placedg=[]; res={}; L=0.0
    for pt in order:
        best=None
        for rot in range(0,360,15):
            g0=affinity.rotate(Polygon(pt['local']),rot,origin=(0,0)); minx,miny,maxx,maxy=g0.bounds
            for vv in [miny_ for miny_ in [i*1.5 for i in range(0,int((W-(maxy-miny))/1.5)+1)]]:
                y=vv-miny
                u=0.0
                while u<400:
                    x=u-minx
                    g=affinity.translate(g0,x,y)
                    if all(not g.buffer(GAP/2).intersects(o.buffer(GAP/2)) for o in placedg if o.bounds[2]>=g.bounds[0]-GAP-1):
                        break
                    u+=1.0
                right=u+(maxx-minx)
                score=(max(L,right), u, vv)
                if best is None or score<best[0]: best=(score,rot,x,y,g)
        _,rot,x,y,g=best; placedg.append(g); res[pt['id']]=(x,y,float(rot)); L=max(L,g.bounds[2])
    return res,L
nested,Ln=nest()

# ---- bin: scattered homes (separate region), random rotations, no overlap
rnd=random.Random(0)
BIN=(0,0,92,56)  # u,v extent of bin area in bin coords
homes={}; occ=[]
for pt in sorted(parts,key=lambda p:-Polygon(p['local']).area):
    for _ in range(2000):
        rot=rnd.uniform(0,360); g0=affinity.rotate(Polygon(pt['local']),rot,origin=(0,0)); minx,miny,maxx,maxy=g0.bounds
        x=rnd.uniform(BIN[0]-minx+1,BIN[2]-maxx-1); y=rnd.uniform(BIN[1]-miny+1,BIN[3]-maxy-1)
        g=affinity.translate(g0,x,y)
        if all(g.distance(o)>1.5 for o in occ):
            occ.append(g); homes[pt['id']]=(x,y,rot); break
    else: raise SystemExit('bin placement failed')

# verify gaps/overlaps in both layouts, and in-bounds
def check(layout,name):
    gs=[placed(pt['local'],*layout[pt['id']]) for pt in parts]
    for i in range(len(gs)):
        b=gs[i].bounds; assert b[1]>=-1e-6 and b[3]<=W+1e-6,(name,'out of width',i,b)
        for j in range(i+1,len(gs)):
            d=gs[i].distance(gs[j]); assert d>=GAP-0.05,(name,'gap',i,j,d)
    return max(g.bounds[2] for g in gs)
Lb2=check(rows,'rows'); Ln2=check(nested,'nested')
area=sum(Polygon(p['local']).area for p in parts)
out=dict(W=W,GAP=GAP,rowOrder=ROW_ORDER,rowSeed=ROW_SEED,rowMedianOf=301,Lb=round(Lb2,1),Ln=round(Ln2,1),area=round(area,1),
  fill_nested=round(area/(W*Ln2),3),fill_rows=round(area/(W*Lb2),3),
  parts=[dict(p,home=[round(v,2) for v in homes[p['id']]],row=[round(v,2) for v in rows[p['id']]],nest=[round(v,2) for v in nested[p['id']]]) for p in parts])
json.dump(out,open('parts.json','w'))
print('Lb',out['Lb'],'Ln',out['Ln'],'ratio',round(out['Ln']/out['Lb'],3),'fill',out['fill_rows'],out['fill_nested'])
