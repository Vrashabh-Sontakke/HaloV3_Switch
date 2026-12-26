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
pins=X.union([moved(cyl(.5,-9,-2.4),0,0).apply_translation([3.7*np.cos(a),3.7*np.sin(a),0]) for a in np.radians([45,315,180])],engine='manifold')
P.update(lower=cyl(6,-6.9,-5.4),disc=cyl(6,.8,2.3),ring_low=oring(9,-6.9),ring_top=oring(9,1.3),board=pcb(-3.3,-2.7),pins=pins,
  sensor=box(-1.3,1.3,-1.52,1.52,-4.42,-3.3),cap=box(2.3,3.1,-.85,.85,-4.2,-3.3),plate=cut(box(-15,15,-15,15,-1.2,0),box(-7,7,-7,7,-2,1)))
def vol(A,b): return X.intersection([A,P[b]],engine='manifold').volume
def chk(a,A,b,lim=.02):
    global bad
    v=vol(A,b)
    if v>lim: bad+=1; print(f'  COLLISION {a} / {b}: {v:.3f} mm3')
def want(t,ok):
    global bad
    bad+=not ok; print(('ok    ' if ok else 'WRONG ')+t)
for a,b in (('lower','base'),('board','housing'),('board','base'),('sensor','base'),('cap','base'),('sensor','lower'),('cap','lower'),('pins','base'),('pins','lower'),('ring_low','housing'),('ring_low','base'),('ring_top','housing'),('ring_top','stem_mx'),('disc','stem_mx'),('disc','stem_choc'),('housing','plate'),('housing','base'),('base','plate')): chk(a,P[a],b)
STILL=('housing','base','lower','ring_low','board','pins')
for p in np.linspace(0,2.8,8):
    for m in('stem_mx','stem_choc','stem_mx_tight_0.02','stem_choc_tight_0.02','disc','ring_top'):
        for b in STILL: chk(f'{m}@{p:.1f}',moved(P[m],-p),b)
for b in STILL:
    if b!='ring_low': chk('stem with bottom O-ring squashed 0.3',moved(P['stem_mx'],-3.1),b)
# the stops really are the O-rings, and the keys really stop rotation
want('top O-ring touches the flat ceiling at rest',vol(moved(P['ring_top'],.1),'housing')>.05)
want('bottom O-ring touches the stem at 2.8 mm',vol(moved(P['stem_mx'],-2.9),'ring_low')>.05)
free=lambda a:max(vol(moved(P['stem_mx'],-p,a),'housing') for p in(0,1.4,2.8))
turn=next(a for a in np.arange(.1,5,.1) if free(a)>.02 or free(-a)>.02); want(f'keys stop the stem after {turn:.1f} deg of turning',turn<1.5)
for a in(-.4,.4): want(f'stem turned {a} deg still slides',free(a)<.02)
# the moving top O-ring must not rub: stem pushed 0.05 mm sideways, in eight directions, through the travel
rub=max(vol(moved(P['ring_top'],-p).apply_translation([.05*np.cos(a),.05*np.sin(a),0]),'housing') for p in(.1,1,2,2.8) for a in np.arange(8)*np.pi/4)
want('top O-ring never touches the housing walls while moving',rub<.001)
# above the close-fitting part the stem's ribs and tube stay clear, even leaning and twisted further than the guides allow
upper=X.intersection([P['housing'],box(-9,9,-9,9,-1.1,2.2)],engine='manifold'); body=X.intersection([P['stem_mx'],box(-9,9,-9,9,-4,1.29)],engine='manifold')
clash=max(X.intersection([moved(body,-p,t).apply_translation([.05*np.cos(a),.05*np.sin(a),0]),upper],engine='manifold').volume for p in(0,.5,1,2,2.8) for t in(-1.2,1.2) for a in np.arange(8)*np.pi/4)
want('ribs and tube never touch the upper housing',clash<.0005)
# with the key up, the lower end of each rib is already inside the close-fitting groove
f=P['stem_mx'].vertices; ribz=f[np.hypot(f[:,0],f[:,1])>5.6][:,2].min(); g=P['housing'].vertices; g=g[(abs(g[:,1])<.02)&(g[:,0]>5.88)&(g[:,0]<5.906)][:,2].max()   # deepest line of the groove at 0 degrees
want(f'close-fitting grooves cover the lowest {g-ribz:.2f} mm of the ribs at rest',1.4<g-ribz<1.7)
# groove = true half circle: in the close-fitting part every point is 0.45 mm from a centre on the bore wall
g=X.intersection([P['housing'],box(5,6.5,-1,1,-4,-3)],engine='manifold').vertices; e=np.hypot(g[:,0]-5.45,g[:,1]); g=g[(e<.47)&(np.hypot(g[:,0],g[:,1])>5.46)]; e=np.hypot(g[:,0]-5.45,g[:,1])
want(f'groove is a half circle: radius {e.min():.3f} to {e.max():.3f}, {np.ptp(g[:,1]):.2f} wide, {g[:,0].max()-5.45:.2f} deep',np.ptp(e)<.005)
# assembly: stem with its O-ring goes straight up into the housing; the ring squeezes only in the close-fitting part
for up in(-7,-5,-3,-2,-1): chk(f'inserting stem {up}',moved(P['stem_mx'],up),'housing'); chk(f'inserting O-ring {up} (soft: 0.05 mm squeeze per side is fine)',moved(P['ring_top'],up),'housing',.6)
# ceiling is flat: one height all round between the opening and the bore
f=P['housing'].triangles_center; n=P['housing'].face_normals; r=np.hypot(f[:,0],f[:,1]); c=P['housing'].triangles[(n[:,2]<-.99)&(abs(f[:,2]-2.3)<.4)&(r<5.55)]
want(f'ceiling flat within {np.ptp(c[:,:,2]):.3f} mm',np.ptp(c[:,:,2])<.01)
for p,z in ((0,-2.85),(2.8,-5.55)): print(f'press {p}: worst tilt {np.degrees(.10/(2.9-z)):.1f} deg')
C=dict(housing='#8fb8d8',base='#6f94b0',stem_mx='#f0b04f',lower='#d33',disc='#d33',board='#2c7a4b',pins='#c90',cap='#a70',ring_low='#222',ring_top='#222',sensor='#808',plate='#bbb')
def sec(ax,n,nr,dz=0):
    nr=np.array(nr,float); nr/=np.linalg.norm(nr); u=np.cross(nr,[0,0,1]); u=-u if u[0]+u[1]*1.001<0 else u
    s=P[n].section(plane_origin=nr*1e-3,plane_normal=nr)
    if s is None: return
    v=[];co=[]
    for d in s.discrete: q=np.c_[d@u,d[:,2]+dz]; v+=list(q); co+=[Path.MOVETO]+[Path.LINETO]*(len(q)-2)+[Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(v,co),fc=C[n],ec='k',lw=.7))
fig,axs=plt.subplots(1,3,figsize=(18,6.2))
for ax,(p,t) in zip(axs[::2],((0,'Side to side through one rib, at rest'),(2.8,'The same, pressed'))):
    for n in('plate','housing','base','board','ring_low','sensor','cap','pins','lower'): sec(ax,n,(0,-1,0))
    for n in('stem_mx','disc','ring_top'): sec(ax,n,(0,-1,0),-p)
    ax.set(xlim=(-10,10),ylim=(-10.5,7.5),aspect='equal',title=t,xlabel='mm'); ax.grid(alpha=.25)
for n in('housing','stem_mx'):                     # seen from above, cut just below the plate
    v=[];co=[]
    for q in P[n].section(plane_origin=[0,0,-2.6],plane_normal=[0,0,1]).discrete: v+=list(q[:,:2]); co+=[Path.MOVETO]+[Path.LINETO]*(len(q)-2)+[Path.CLOSEPOLY]
    axs[1].add_patch(PathPatch(Path(v,co),fc=C[n],ec='k',lw=.7))
axs[1].set(xlim=(-7.6,7.6),ylim=(-7.6,7.6),aspect='equal',title='Cut from above: three ribs in their grooves',xlabel='mm')
for i,t,a,b in ((0,'stem magnet 6 x 1.5',(-1,1.5),(-9.8,6.3)),(0,'bottom magnet 6 x 1.5',(-2,-6.2),(-9.9,-9.6)),(0,'sensor',(.5,-4.2),(2,-9.6)),(0,'sensor board',(3.9,-3.1),(5.8,-9)),(0,'top O-ring',(-4.9,1.8),(-9.8,4.6)),(0,'bottom O-ring',(5,-6.4),(5.5,-10)),(0,'pin',(-3.7,-7.8),(-6.8,-8.7)),
    (0,'rib',(5.6,-2.3),(7.8,5)),(0,'boss',(3.9,-5.5),(7.6,-8)),(1,'rib',(5.6,0),(2.2,.5))): axs[i].annotate(t,a,b,arrowprops=dict(arrowstyle='->'),zorder=9)
fig.tight_layout(); fig.savefig(R/'docs/section.png',dpi=75)
print('PASS' if not bad else f'{bad} PROBLEM(S)'); sys.exit(bool(bad))
