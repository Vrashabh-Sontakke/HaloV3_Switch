"""Halo V3: two identical discs that repel; an upright Hall sensor beside the stem reads the sideways field.
Needs numpy, scipy, matplotlib. z in mm, 0 = top face of the plate. Writes docs/curves.png."""
import numpy as np, pathlib
from scipy.special import j1
MU=4e-7*np.pi; k=np.linspace(2e-3,20,2000); TRAVEL=2.8; G=9.80665e-3
STEM=(6,1.5); LOWER=(6,1.5)     # diameter, height
STEM_Z=.8; LOWER_Z=-5.4          # stem disc underside at rest; lower disc top face, plug flush
SENSOR_R=5.95; SENSOR_Z=.1       # sensing element: distance from the centre line, height
def force(gap,lower=LOWER,stem=STEM,b1=1.2,b2=1.2):
    """Upward force in gf; gap between the facing sides. The discs repel."""
    f=0
    for a,s in((0,1),(-lower[1],-1)):
        for b,t in((stem[1],1),(0,-1)):
            f-=s*t*np.trapezoid(lower[0]/2*j1(k*lower[0]/2)*stem[0]/2*j1(k*stem[0]/2)/k*np.exp(-k*(gap+b-a)),k)
    return f*np.pi*b1*b2*1e-6/MU/G
_n=60; _p=(np.arange(_n)+.5)*2*np.pi/_n
def field(m,r,z,br=1.2,radial=True):
    """Radial or vertical field in mT outside a disc at radius r, height z from its centre: direct sum over both faces."""
    dq=m[0]/2/_n; Q,P=np.meshgrid((np.arange(_n)+.5)*dq,_p); dA=Q*dq*2*np.pi/_n; b=0
    for a,s in((m[1]/2,1),(-m[1]/2,-1)):
        dx=r-Q*np.cos(P); dz=z-a; b+=s*(dA*(dx if radial else dz)/(dx**2+(Q*np.sin(P))**2+dz**2)**1.5).sum()
    return b*br*1000/4/np.pi
def field_check(m,r,z,br=1.2):
    """Same radial field from the Bessel integral (not valid level with a magnet face)."""
    return sum(s*500*br*np.trapezoid(m[0]/2*j1(k*m[0]/2)*j1(k*r)*np.exp(-k*abs(z-a)),k) for a,s in((m[1]/2,1),(-m[1]/2,-1)))
T=np.linspace(0,TRAVEL,15)
def stem_field(r,t,stem=STEM,zs=SENSOR_Z): return -field(stem,r,zs-(STEM_Z+stem[1]/2-t))
def signal(lower=LOWER,stem=STEM,drop=0,zs=SENSOR_Z):
    return field(lower,SENSOR_R,zs-(LOWER_Z-drop-lower[1]/2))+np.array([stem_field(SENSOR_R,t,stem,zs) for t in T])
bend=lambda y:100*abs(y-np.polyval(np.polyfit(T,y,1),T)).max()/abs(y[-1]-y[0])
if __name__=='__main__':
    R=lambda a,n=1:np.round(a,n).tolist(); gap=STEM_Z-LOWER_Z-T
    f=np.array([force(g) for g in gap]); s=signal()
    assert (np.diff(f)>0).all() and (np.diff(s)<0).all()
    print('force gf',R(f[::2]),'off a straight line %.1f%%'%bend(f)); print('sensor mT',R(s[::2]),'off a straight line %.1f%%'%bend(s))
    print('normalised',R((s-s[0])/(s[-1]-s[0]),3))
    print('second method, stem disc at 3 heights:',R([field(STEM,SENSOR_R,z) for z in(-1.8,.4,1.6)],2),R([field_check(STEM,SENSOR_R,z) for z in(-1.8,.4,1.6)],2))
    sw=abs(s[-1]-s[0]); mm=TRAVEL/sw
    print('sensor height sweep:',[(round(z,1),round(bend(signal(zs=z)),1),round(abs(np.ptp(signal(zs=z))),1)) for z in(-.8,-.5,-.2,.1,.4)])
    base=stem_field(SENSOR_R,TRAVEL)-stem_field(SENSOR_R,0)
    for name,ang in(('corner (as built)',45),('middle of a side',0)):
        for p in(17,19.05):
            u=np.array([np.cos(np.radians(ang)),np.sin(np.radians(ang))]); L=[]
            for i in(-1,0,1):
                for j in(-1,0,1):
                    if i or j: d=u*SENSOR_R-np.array([i*p,j*p]); D=np.hypot(*d); L.append((stem_field(D,TRAVEL)-stem_field(D,0))*(d@u)/D/base*TRAVEL)
            print(f'sensor at the {name}, {p} mm keys: worst single neighbour {max(L,key=abs):+.3f} mm, all eight pressed {sum(L):+.2f} mm')
    print('stem 0.05 mm sideways: reading error up to %.2f mm'%max(abs(stem_field(SENSOR_R+.05,t)-stem_field(SENSOR_R,t))*mm for t in T))
    m=np.pi*9*1.5e-9*1.2/MU; b=max(abs(field(LOWER,0,g+1+.75,radial=False)) for g in gap)
    print('side push: %.2f gf at 0.05 mm off centre, %.2f gf at 0.8 deg tilt (7 mm lever); work to bottom %.2f mJ'%(np.gradient(f,T).max()/2*.05,m*b*1e-3*np.radians(.8)/7e-3/G,np.trapezoid(f,T)*G))
    for w,L,i in (('top',6.65,0),('bottom',9.45,-1)): print(f'{w}: guided length {L} mm; 4 mm off centre, guide drag {2*.2*f[i]*4/L:.1f} gf of {f[i]:.0f} at friction 0.2; cannot jam below friction {L/16:.2f} even 8 mm off centre')
    print('Swaps: top/middle/bottom gf, sensor range mT')
    for st in((6,1.5),):
        for lo in((6,1),(6,1.5),(6,2),(6,3)):
            for dr in(-1,-.5,0,.5,1):
                y=np.array([force(g+dr,lo,st) for g in gap]); q=signal(lo,st,dr); print(f'  stem {st[0]}x{st[1]} lower {lo[0]}x{lo[1]} dropped {dr}: {y[0]:.0f}/{y[7]:.0f}/{y[-1]:.0f} bend {bend(y):.0f}%  {q[0]:.0f} to {q[-1]:.0f}')
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(12,4.6))
    for a,y,t,u in((ax[0],f,'Force, N35 magnets','gf'),(ax[1],s,'Field at the side sensor','mT')):
        a.plot(T,y,lw=2,label='simulated'); a.plot(T,np.polyval(np.polyfit(T,y,1),T),'k--',lw=1,label='straight line'); a.set(title=t,xlabel='press (mm)',ylabel=u,ylim=(0,None)); a.grid(alpha=.3); a.legend()
    fig.tight_layout(); fig.savefig(pathlib.Path(__file__).parent.parent/'docs/curves.png',dpi=80)
