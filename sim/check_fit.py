"""One solid body per part, no collisions through the travel, keys, O-rings, tilt. Writes docs/section.png."""
import trimesh, numpy as np, pathlib, sys, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch
R=pathlib.Path(__file__).parent.parent; TR=trimesh.transformations; T=TR.translation_matrix; X=trimesh.boolean; bad=0
rot=lambda a:TR.rotation_matrix(np.radians(a),[0,0,1])
cyl=lambda d,z0,z1: trimesh.creation.cylinder(radius=d/2,height=z1-z0,sections=128,transform=T([0,0,(z0+z1)/2]))
def box(x0,x1,y0,y1,z0,z1): return trimesh.creation.box([x1-x0,y1-y0,z1-z0],T([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]))
def bar(a,r0,r1,w,z0,z1): m=box(r0,r1,-w/2,w/2,z0,z1); m.apply_transform(rot(a)); return m
def oring(i,z,c=1): m=trimesh.creation.torus((i+c)/2,c/2,major_sections=96,minor_sections=24); m.apply_translation([0,0,z+c/2]); return m
cut=lambda a,*b: X.difference([a,*b],engine='manifold')
def moved(m,z=0,a=0): q=m.copy(); q.apply_transform(rot(a)); q.apply_translation([0,0,z]); return q
P={p.stem:trimesh.load(p) for p in sorted((R/'stl').glob('*.stl'))}
for n,m in P.items():
    k=len(m.split(only_watertight=False)); ok=m.is_watertight and k==1; bad+=not ok; print(f'{n:20} watertight={m.is_watertight} bodies={k} size={np.round(m.extents,2)}')
def pcb(z0,z1): return cyl(8.9,z0,z1)
PIN=((-2.54,2.72),(0,3.6),(2.54,2.72)); pins=X.union([cyl(.6,-9,-3.1).apply_translation([x,y,0]) for x,y in PIN],engine='manifold')     # S, +, -
P.update(lower=cyl(6,-5.8,-4.3),disc=cyl(6,1,2.5),ring_low=oring(9,-5.8),ring_top=oring(9,1.3),board=pcb(-4.2,-3.6),pins=pins,
  sensor=box(-1.3,1.3,-1.52,1.52,-3.6,-2.48),cap=box(2.3,3.1,-.85,.85,-3.6,-2.73),plate=cut(box(-15,15,-15,15,-1.2,0),box(-7,7,-7,7,-2,1)))
def vol(A,b): return X.intersection([A,P[b]],engine='manifold').volume
def chk(a,A,b,lim=.02):
    global bad
    v=vol(A,b)
    if v>lim: bad+=1; print(f'  COLLISION {a} / {b}: {v:.3f} mm3')
def want(t,ok):
    global bad
    bad+=not ok; print(('ok    ' if ok else 'WRONG ')+t)
for a,b in (('lower','base'),('board','housing'),('board','base'),('sensor','base'),('cap','base'),('sensor','lower'),('cap','lower'),('pins','base'),('pins','lower'),('ring_low','housing'),('ring_low','base'),('ring_top','housing'),('ring_top','stem_mx'),('disc','stem_mx'),('disc','stem_choc'),('housing','plate'),('housing','base'),('base','plate')): chk(a,P[a],b)
STILL=('housing','base','lower','ring_low','board','pins','sensor','cap')
for p in np.linspace(0,3,8):
    for m in('stem_mx','stem_choc','stem_mx_tight_0.02','stem_choc_tight_0.02','disc','ring_top'):
        for b in STILL: chk(f'{m}@{p:.1f}',moved(P[m],-p),b)
for b in STILL:
    if b!='ring_low':
        for m in('stem_mx','stem_choc','disc'): chk(m+' with bottom O-ring squashed 0.3',moved(P[m],-3.3),b)
# the stops really are the O-rings, and the keys really stop rotation
want('top O-ring touches the flat ceiling at rest',vol(moved(P['ring_top'],.1),'housing')>.05)
want('bottom O-ring touches the stem at 3.0 mm',vol(moved(P['stem_mx'],-3.1),'ring_low')>.05)
free=lambda a:max(vol(moved(P['stem_mx'],-p,a),'housing') for p in(0,1.5,3))
turn=next(a for a in np.arange(.1,5,.1) if free(a)>.02 or free(-a)>.02); want(f'keys stop the stem after {turn:.1f} deg of turning',turn<1.5)
for a in(-.4,.4): want(f'stem turned {a} deg still slides',free(a)<.02)
# the moving top O-ring must not rub: stem pushed 0.05 mm sideways, in eight directions, through the travel
rub=max(vol(moved(P['ring_top'],-p).apply_translation([.05*np.cos(a),.05*np.sin(a),0]),'housing') for p in(.1,1,2,3) for a in np.arange(8)*np.pi/4)
want('top O-ring never touches the housing walls while moving',rub<.001)
# only the ribs (below) and the nubs (above) guide: push each end of the stem sideways until it touches, in 16 directions
inter=lambda a,b:X.intersection([a,b],engine='manifold').volume
H=P['housing']; low_h=X.intersection([H,box(-9,9,-9,9,-7,1)],engine='manifold'); top_h=X.intersection([H,box(-9,9,-9,9,2.31,4)],engine='manifold')
low_s=X.intersection([P['stem_mx'],box(-9,9,-9,9,-4,1)],engine='manifold'); top_s=X.intersection([P['stem_mx'],box(-9,9,-9,9,1.4,7)],engine='manifold')
def play(s,h,p):
    out=[]
    for a in np.arange(16)*np.pi/8:
        lo,hi=0,.3
        for _ in range(7):
            m=(lo+hi)/2; q=moved(s,-p).apply_translation([m*np.cos(a),m*np.sin(a),0]); lo,hi=(lo,m) if inter(q,h)>2e-5 else (m,hi)
        out.append(lo)
    return max(out)
PL={p:(play(top_s,top_h,p),play(low_s,low_h,p)) for p in(0,1.5,3)}
for p,(t,l) in PL.items(): want(f'press {p}: sideways play {t:.3f} mm at the nubs, {l:.3f} mm at the ribs',.04<t<.08 and .04<l<.08)
# the round walls must stay clear with the stem leaning as far as that play allows: ribs and nubs removed, so any contact here is wall on wall
wall_s=X.intersection([P['stem_mx'],cyl(11.01,-4,1.29)],engine='manifold')
neck_h=X.intersection([H,cut(cyl(12,2.0,3.2),*[moved(cyl(1.1,1,4)).apply_translation([5.05*np.cos(a),5.05*np.sin(a),0]) for a in np.arange(6)*np.pi/3])],engine='manifold')
def lean(m,p,a,s):
    t,l=PL[p]; L=2.7+1.55+p; ang=s*(t+l)/L; ax=[-np.sin(a),np.cos(a),0]; q=moved(m,-p); q.apply_transform(TR.rotation_matrix(ang,ax,[0,0,2.7])); return q.apply_translation([s*t*np.cos(a),s*t*np.sin(a),0])
touch=max(inter(lean(m,p,a,s),h) for m,h in((wall_s,H),(wall_s,P['base']),(top_s,neck_h)) for p in PL for a in np.arange(12)*np.pi/6 for s in(-1,1))
want('round walls never touch: only ribs and nubs do',touch<1e-5)
# O-rings are never exactly 1 mm: a 1.1 mm thick one, off centre, must still clear the bore; and rib tips must clear the bottom ring's pocket
fat=trimesh.creation.torus(5.05,.55,major_sections=96,minor_sections=24); fat.apply_translation([0,0,1.85])
want('a 1.1 mm thick top O-ring still clears the bore',max(inter(moved(fat,-p).apply_translation([.06*np.cos(a),.06*np.sin(a),0]),H) for p in(.2,1,2,3) for a in np.arange(8)*np.pi/4)<1e-5)
want('rib tips clear the bottom O-ring pocket, ring squashed 0.3 mm',max(inter(moved(P['stem_mx'],-3.3).apply_translation([.12*np.cos(a),.12*np.sin(a),0]),P['base']) for a in np.arange(8)*np.pi/4)<1e-5)
# above the close-fitting part the stem's ribs and tube stay clear, even leaning and twisted further than the guides allow
upper=X.intersection([P['housing'],box(-9,9,-9,9,.2,2.2)],engine='manifold'); body=X.intersection([P['stem_mx'],box(-9,9,-9,9,-4,1.29)],engine='manifold')
clash=max(X.intersection([moved(body,-p,t).apply_translation([.05*np.cos(a),.05*np.sin(a),0]),upper],engine='manifold').volume for p in(0,.5,1,2,3) for t in(-1.2,1.2) for a in np.arange(8)*np.pi/4)
want('ribs and tube never touch the upper housing',clash<.0005)
# the grooves end above the ribs: free space over them at rest, even with the top O-ring squashed 0.4 mm by pulling a keycap off
pose=[(0,.045,a) for a in np.arange(8)*np.pi/4]+[(t,0,0) for t in(-.4,.4)]
top_part=X.intersection([P['housing'],box(-9,9,-9,9,-.25,2.2)],engine='manifold')
def over(d): return max(X.intersection([moved(body,d,t).apply_translation([o*np.cos(a),o*np.sin(a),0]),top_part],engine='manifold').volume for t,o,a in pose)
want('top of the ribs touches nothing at rest',over(0)<1e-5); want('nor with the top O-ring squashed 0.4 mm',over(.4)<1e-5); want('the grooves do end above the ribs',over(.7)>1e-3)
# with the key up, the lower end of each rib is already inside the close-fitting groove
f=P['stem_mx'].vertices; ribz=f[np.hypot(f[:,0],f[:,1])>5.7][:,2].min(); g=P['housing'].vertices; g=g[(abs(g[:,1])<.02)&(g[:,0]>6.13)&(g[:,0]<6.156)][:,2].max()   # deepest line of the groove at 0 degrees
want(f'close-fitting grooves cover the lowest {g-ribz:.2f} mm of the ribs at rest',1.4<g-ribz<1.7)
# groove = true half circle: in the close-fitting part every point is 0.45 mm from a centre on the bore wall
w=5.7; g=X.intersection([P['housing'],box(5,6.5,-1,1,-4,-3)],engine='manifold').vertices; e=np.hypot(g[:,0]-w,g[:,1]); g=g[(e<.47)&(np.hypot(g[:,0],g[:,1])>w+.01)]; e=np.hypot(g[:,0]-w,g[:,1])
want(f'groove is a half circle: radius {e.min():.3f} to {e.max():.3f}, {np.ptp(g[:,1]):.2f} wide, {g[:,0].max()-w:.2f} deep',np.ptp(e)<.005)
# jumper wire connectors (2.54 mm wide): pins bent flat under the switch line up at that spacing, and three single ones also fit straight down
xs=sorted(x for x,_ in PIN); want('pins are 2.54 mm apart, so a 3-way connector fits once they are bent flat',np.allclose(np.diff(xs),2.54))
want('three single connectors fit straight down too',all(max(abs(a[0]-b[0]),abs(a[1]-b[1]))>=2.539 for i,a in enumerate(PIN) for b in PIN[:i]))
want(f'plastic between the middle pin hole and the magnet hole {3.6-.375-3.05:.2f} mm, outer holes stay inside the boss by {4.5-np.hypot(*PIN[0])-.375:.2f} mm',np.hypot(*PIN[0])+.375<4.3)
# assembly: stem with its O-ring goes straight up into the housing; the ring squeezes only in the close-fitting part
for up in(-7,-5,-3,-2,-1): chk(f'inserting stem {up}',moved(P['stem_mx'],up),'housing'); chk(f'inserting O-ring {up} (soft: 0.05 mm squeeze per side is fine)',moved(P['ring_top'],up),'housing',.6)
# stems for use with no O-rings: a collar stops them at the top and a longer tube at the bottom, at the same heights as the main design
NR=sorted((R/'stl/no_orings').glob('*.stl')); want('no O-rings: the same eight stems as the main design',[f.stem for f in NR]==[n for n in P if n.startswith('stem')])
def ends(m): z=m.vertices[:,2]; return z.max()
for f in NR:
    m=trimesh.load(f); o=P[f.stem]; want(f'no O-rings: {f.stem} one watertight body, same height above the plate',m.is_watertight and len(m.split(only_watertight=False))==1 and abs(ends(m)-ends(o))<1e-3)
    a,b=[X.intersection([q,cut(box(-9,9,-9,9,-1.5,7),cyl(20,1.1,2.35))],engine='manifold') for q in(m,o)]; want('  ribs, neck, magnet pocket and keycap end identical',X.difference([a,b],engine='manifold').volume+X.difference([b,a],engine='manifold').volume<.02)
    if 'shave' in f.stem: continue
    hit=max(inter(moved(m,-p),P[b]) for p in(.01,.7,1.5,2.3,2.99) for b in STILL if b!='ring_low'); want('  slides freely through the travel',hit<1e-3)
    for t,q in(('top: collar on the ceiling',X.intersection([moved(m,.1),H],engine='manifold')),('bottom: tube on the base, at 3.0 mm',X.intersection([moved(m,-3.1),P['base']],engine='manifold'))): want(f'  stops flat, {t} ({q.volume*10:.0f} mm2)',1.5<q.volume<2.6 and np.ptp(q.vertices[:,2])<.101)
    want('  nothing touches the sensor or board at that stop',max(inter(moved(q,-3.1),P[b]) for q in(m,P['disc']) for b in('sensor','cap','pins','board','lower'))<1e-6)
n=trimesh.load(R/'stl/no_orings/stem_mx.stl'); tube=X.intersection([n,cyl(11.01,-4,.9)],engine='manifold')
walls=X.intersection([P['base'],box(-9,9,-9,9,-5.6,1)],engine='manifold')     # the base without its floor, where the tube is meant to land
want('  longer tube never touches a wall, even leaning',max(inter(lean(tube,p,a,s),b) for p in PL for a in np.arange(8)*np.pi/4 for s in(-1,1) for b in(H,walls))<1e-5)
for up in(-7,-5,-3,-1): chk(f'inserting no_orings stem {up}',moved(n,up),'housing')
# ceiling is flat: one height all round between the opening and the bore
f=P['housing'].triangles_center; n=P['housing'].face_normals; r=np.hypot(f[:,0],f[:,1]); c=P['housing'].triangles[(n[:,2]<-.99)&(abs(f[:,2]-2.3)<.4)&(r>4.8)&(r<5.55)]
want(f'ceiling flat within {np.ptp(c[:,:,2]):.3f} mm',np.ptp(c[:,:,2])<.01)
for p,z in ((0,-1.55),(3,-4.55)): print(f'press {p}: worst tilt {np.degrees(sum(PL[p])/(2.7-z)):.2f} deg')
C=dict(housing='#8fb8d8',base='#6f94b0',stem_mx='#f0b04f',lower='#d33',disc='#d33',board='#2c7a4b',pins='#c90',cap='#a70',ring_low='#222',ring_top='#222',sensor='#808',plate='#bbb')
def sec(ax,n,nr,dz=0):
    nr=np.array(nr,float); nr/=np.linalg.norm(nr); u=np.cross(nr,[0,0,1]); u=-u if u[0]+u[1]*1.001<0 else u
    s=P[n].section(plane_origin=nr*1e-3,plane_normal=nr)
    if s is None: return
    v=[];co=[]
    for d in s.discrete: q=np.c_[d@u,d[:,2]+dz]; v+=list(q); co+=[Path.MOVETO]+[Path.LINETO]*(len(q)-2)+[Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(v,co),fc=C[n],ec='k',lw=.7))
fig,axs=plt.subplots(1,4,figsize=(24,6.2))
for ax,(p,t) in zip((axs[0],axs[2]),((0,'Side to side through one rib, at rest'),(3,'The same, pressed'))):
    for n in('plate','housing','base','board','ring_low','sensor','cap','pins','lower'): sec(ax,n,(0,-1,0))
    for n in('stem_mx','disc','ring_top'): sec(ax,n,(0,-1,0),-p)
    ax.set(xlim=(-10,10),ylim=(-10.5,7.5),aspect='equal',title=t,xlabel='mm'); ax.grid(alpha=.25)
for ax,z,n in((ax,z,n) for ax,z in((axs[1],-1.2),(axs[3],2.7)) for n in('housing','stem_mx')):       # seen from above, cut through the ribs and through the nubs
    v=[];co=[]
    for q in P[n].section(plane_origin=[0,0,z],plane_normal=[0,0,1]).discrete: v+=list(q[:,:2]); co+=[Path.MOVETO]+[Path.LINETO]*(len(q)-2)+[Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(v,co),fc=C[n],ec='k',lw=.7))
axs[1].set(xlim=(-7.6,7.6),ylim=(-7.6,7.6),aspect='equal',title='Cut from above: three ribs in their grooves',xlabel='mm')
for i,t,a,b in ((0,'stem magnet 6 x 1.5',(-1,1.7),(-9.8,6.3)),(0,'bottom magnet 6 x 1.5',(-2,-5.1),(-9.9,-9.6)),(0,'sensor',(.5,-3),(1.2,-9.6)),(0,'sensor board',(3.9,-3.9),(5.8,-9)),(0,'top O-ring',(-4.9,1.8),(-9.8,4.6)),(0,'bottom O-ring',(5,-5.3),(5.5,-10)),
    (0,'rib',(5.8,-1),(7.8,5)),(0,'boss',(3.9,-5),(7.6,-8)),(1,'rib',(5.6,0),(2.2,.5))): axs[i].annotate(t,a,b,arrowprops=dict(arrowstyle='->'),zorder=9)
axs[3].set(xlim=(-5.6,5.6),ylim=(-5.6,5.6),aspect='equal',title='Cut through the top opening: six nubs around the neck',xlabel='mm')
axs[3].annotate('nub',(4.62,0),(2.4,1.4),arrowprops=dict(arrowstyle='->'),zorder=9)
fig.tight_layout(); fig.savefig(R/'docs/section.png',dpi=75)
print('PASS' if not bad else f'{bad} PROBLEM(S)'); sys.exit(bool(bad))
