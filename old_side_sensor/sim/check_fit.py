"""One solid body per part, no collisions through the travel or plug range, keys, O-rings, tilt. Writes docs/section.png."""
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
P.update(lower=cyl(6,-6.9,-5.4),disc=cyl(6,.8,2.3),ring_low=oring(6.12,-3),ring_top=oring(8.32,1.3),   # rings as stretched over their seats
  board=bar(45,6.5,7.1,4.6,-7.3,2.2),sensor=bar(45,5.38,6.5,3.04,-1.4,1.3),cap=bar(45,5.6,6.5,1.8,-3.4,-2.4),plate=cut(box(-15,15,-15,15,-1.2,0),box(-7,7,-7,7,-2,1)))
def vol(A,b): return X.intersection([A,P[b]],engine='manifold').volume
def chk(a,A,b,lim=.02):
    global bad
    v=vol(A,b)
    if v>lim: bad+=1; print(f'  COLLISION {a} / {b}: {v:.3f} mm3')
def want(t,ok):
    global bad
    bad+=not ok; print(('ok    ' if ok else 'WRONG ')+t)
for a,b in (('lower','plug'),('lower','base'),('plug','base'),('board','housing'),('board','base'),('board','plate'),('sensor','housing'),('cap','housing'),('ring_low','base'),('ring_top','housing'),('ring_top','stem_mx'),('disc','stem_mx'),('disc','stem_choc'),('housing','plate'),('housing','base'),('base','plate')): chk(a,P[a],b)
STILL=('housing','base','plug','lower','ring_low','board','sensor','cap')
for p in np.linspace(0,2.8,8):
    for m in('stem_mx','stem_choc','disc','ring_top'):
        for b in STILL: chk(f'{m}@{p:.1f}',moved(P[m],-p),b)
for b in STILL:
    if b!='ring_low': chk('stem with bottom O-ring squashed 0.3',moved(P['stem_mx'],-3.1),b)
for d in(1,.5,-.5,-1):       # plug turned out (+) or in (-) by d mm
    chk(f'plug moved {d}',moved(P['plug'],-d,-360*d/.8),'base'); chk(f'magnet moved {d}',moved(P['lower'],-d),'base')
# the stops really are the O-rings, and the keys really stop rotation
want('top O-ring touches the flat ceiling at rest',vol(moved(P['ring_top'],.1),'housing')>.05)
want('bottom O-ring touches the stem at 2.8 mm',vol(moved(P['stem_mx'],-2.9),'ring_low')>.05)
free=lambda a:max(vol(moved(P['stem_mx'],-p,a),'housing') for p in(0,1.4,2.8))
turn=next(a for a in np.arange(.1,5,.1) if free(a)>.02 or free(-a)>.02); want(f'keys stop the stem after {turn:.1f} deg of turning',turn<1.5)
for a in(-.4,.4): want(f'stem turned {a} deg still slides',free(a)<.02)
# assembly: stem with its O-ring goes straight up into the housing; the ring squeezes only in the close-fitting part
for up in(-6,-4,-2,-1): chk(f'inserting stem {up}',moved(P['stem_mx'],up),'housing'); chk(f'inserting O-ring {up}',moved(P['ring_top'],up),'housing')
# ceiling is flat: one height all round between the opening and the bore
f=P['housing'].triangles_center; n=P['housing'].face_normals; r=np.hypot(f[:,0],f[:,1]); c=P['housing'].triangles[(n[:,2]<-.99)&(abs(f[:,2]-2.3)<.4)&(r<5.4)]
want(f'ceiling flat within {np.ptp(c[:,:,2]):.3f} mm',np.ptp(c[:,:,2])<.01)
for p,z in ((0,-3.35),(2.8,-6.15)): print(f'press {p}: worst tilt {np.degrees(.10/(3.0-z)):.1f} deg')
C=dict(housing='#8fb8d8',base='#6f94b0',plug='#b7a3d0',stem_mx='#f0b04f',lower='#d33',disc='#d33',board='#2c7a4b',ring_low='#222',ring_top='#222',sensor='#808',plate='#bbb')
def sec(ax,n,nr,dz=0):
    nr=np.array(nr,float); nr/=np.linalg.norm(nr); u=np.cross(nr,[0,0,1]); u=-u if u[0]+u[1]*1.001<0 else u
    s=P[n].section(plane_origin=nr*1e-3,plane_normal=nr)
    if s is None: return
    v=[];co=[]
    for d in s.discrete: q=np.c_[d@u,d[:,2]+dz]; v+=list(q); co+=[Path.MOVETO]+[Path.LINETO]*(len(q)-2)+[Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(v,co),fc=C[n],ec='k',lw=.7))
fig,axs=plt.subplots(1,3,figsize=(18,6.6))
for ax,(nr,p,d,t) in zip(axs,(((1,-1,0),0,0,'Corner to corner through the sensor, at rest'),((1,1,0),0,0,'Corner to corner through both keys, at rest'),((1,1,0),2.8,1,'Through both keys, pressed, magnet turned 1 mm down'))):
    for n in('plate','housing','base','board','ring_low','sensor'): sec(ax,n,nr)
    for n in('plug','lower'): sec(ax,n,nr,-d)
    for n in('stem_mx','disc','ring_top'): sec(ax,n,nr,-p)
    ax.set(xlim=(-10,10),ylim=(-10.5,7.5),aspect='equal',title=t,xlabel='mm'); ax.grid(alpha=.25)
for i,t,a,b in ((0,'stem magnet 6 x 1.5',(-1,1.5),(-9.8,6.3)),(0,'bottom magnet 6 x 1.5',(-2,-6.2),(-9.9,-9.3)),(0,'sensor',(5.8,-.3),(7.4,5)),(0,'sensor board',(6.8,-4),(5.2,-9)),(0,'top O-ring',(-4.7,1.8),(-9.8,4.6)),(0,'bottom O-ring',(-3.6,-2.5),(-9.9,-8.2)),
    (1,'key',(5.8,-1),(8,5)),(1,'boss',(0,-3.7),(5.5,-9.3)),(1,'screw-in plug',(2.9,-7.1),(1,-9.6)),(1,'housing = hollow post',(-5.8,1.5),(-9.8,5.6))): axs[i].annotate(t,a,b,arrowprops=dict(arrowstyle='->'),zorder=9)
fig.tight_layout(); fig.savefig(R/'docs/section.png',dpi=75)
print('PASS' if not bad else f'{bad} PROBLEM(S)'); sys.exit(bool(bad))
