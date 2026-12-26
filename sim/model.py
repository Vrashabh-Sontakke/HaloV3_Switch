"""Halo V3: two identical discs that repel, with the sensor board on the bottom one. Needs numpy, scipy, matplotlib.
z in mm, 0 = top face of the plate. Prints force, side-push and sensor figures; writes docs/curves.png."""
import numpy as np, pathlib
from scipy.special import j0,j1
MU=4e-7*np.pi; k=np.linspace(2e-3,20,2000); TRAVEL=3.0; G=9.80665e-3
MAG=(6,1.5)                      # both magnets: diameter, height
STEM_Z=1.0; LOWER_Z=-4.3         # stem magnet underside at rest; bottom magnet top face
SENSOR_Z=-2.95                   # sensing element: 0.65 mm above the board's top face
LIMIT=176                        # DRV5055A4 at 3.3 V, mT
T=np.linspace(0,TRAVEL,16)
def force(gap,lower=MAG,stem=MAG,b1=1.2,b2=1.2):
    """Upward force in gf; gap between the facing sides."""
    f=0
    for a,s in((0,1),(-lower[1],-1)):
        for b,t in((stem[1],1),(0,-1)):
            f-=s*t*np.trapezoid(lower[0]/2*j1(k*lower[0]/2)*stem[0]/2*j1(k*stem[0]/2)/k*np.exp(-k*(gap+b-a)),k)
    return f*np.pi*b1*b2*1e-6/MU/G
def axis(m,z,br=1.2):
    """Exact on-axis field in mT, z from the magnet's centre."""
    g=lambda s:(z+s*m[1]/2)/np.hypot(m[0]/2,z+s*m[1]/2)
    return 500*br*(g(1)-g(-1))
def bz(r,m,z,br=1.2):
    return sum(s*np.sign(z-a)*500*br*np.trapezoid(m[0]/2*j1(k*m[0]/2)*j0(k*r)*np.exp(-k*abs(z-a)),k) for a,s in((m[1]/2,1),(-m[1]/2,-1)))
def force_check(gap):
    """Independent estimate: bottom magnet's field summed over the stem magnet's two faces."""
    R=MAG[0]/2; r=(np.arange(40)+.5)*R/40; q=lambda z:sum(bz(x,MAG,z)*2*np.pi*x*R/40 for x in r)*1e-9
    return (q(gap+MAG[1]/2)-q(gap+MAG[1]*1.5))*1.2/MU/G
def signal(drop=0): return axis(MAG,SENSOR_Z-LOWER_Z+MAG[1]/2)-np.array([axis(MAG,STEM_Z-t-SENSOR_Z+drop+MAG[1]/2) for t in T])
bend=lambda y:100*abs(y-np.polyval(np.polyfit(T,y,1),T)).max()/abs(y[-1]-y[0])
if __name__=='__main__':
    R=lambda a,n=1:np.round(a,n).tolist(); gap=STEM_Z-LOWER_Z-T
    f=np.array([force(g) for g in gap]); s=signal(); assert (np.diff(f)>0).all() and (np.diff(s)<0).all()
    print('force gf      ',R(f[::2]),'off a straight line %.1f%%'%bend(f)); print('second method ',R([force_check(g) for g in gap[::2]]))
    print('sensor mT     ',R(s[::2]),'off a straight line %.1f%%'%bend(s)); print('normalised    ',R((s-s[0])/(s[-1]-s[0]),3))
    m=np.pi*(MAG[0]/2)**2*MAG[1]*1e-9*1.2/MU; b=max(axis(MAG,g+1) for g in gap)
    print('side push: %.2f gf at 0.05 mm off centre, %.2f gf at 1 deg tilt (8 mm lever); work to bottom %.2f mJ'%(np.gradient(f,T).max()/2*.05,m*b*1e-3*np.radians(1)/8e-3/G,np.trapezoid(f,T)*G))
    for p in(17,19.05):
        x=[-bz(p,MAG,SENSOR_Z-(STEM_Z+MAG[1]/2-u)) for u in(0,TRAVEL)]; print(f'neighbour at {p} mm: pressing it moves the reading {x[1]-x[0]:+.2f} mT; at the top of the travel that reads as {abs(x[1]-x[0])/abs(s[1]-s[0])*.2:.2f} mm')
    for w,L,i in(('top',4.5,0),('bottom',7.5,-1)): print(f'{w}: guided length {L} mm; 4 mm off centre, guide drag {2*.2*f[i]*4/L:.1f} gf of {f[i]:.0f} at friction 0.2; cannot jam below friction {L/16:.2f} even 8 mm off centre')
    # saturation: magnets 5% stronger or weaker, each position off by up to 0.15 mm, and the O-ring squashed 0.3 mm by a hard press
    def field(t,a,b,dg,ds): return axis(MAG,SENSOR_Z-LOWER_Z+ds+MAG[1]/2,a)-axis(MAG,STEM_Z-t+dg-SENSOR_Z-ds+MAG[1]/2,b)
    w=[field(t,1.2*x,1.2*y,dg,ds) for t in(0,TRAVEL,TRAVEL+.3) for x in(.95,1.05) for y in(.95,1.05) for dg in(-.1,.1) for ds in(-.15,.15)]
    print(f'saturation: worst case {min(w):.0f} to {max(w):.0f} mT, limit +-{LIMIT}; bottom magnet alone (stem removed) {axis(MAG,SENSOR_Z-LOWER_Z+MAG[1]/2):.0f}; N52 magnets {field(0,1.45,1.45,0,0):.0f} to {field(TRAVEL+.3,1.45,1.45,0,0):.0f}')
    u=np.array([field(t,1.2,1.2,0,0) for t in np.linspace(0,TRAVEL+.3,67)]); assert max(map(abs,w))<LIMIT and (np.diff(u)<0).all(); print('no reversal: the signal falls all the way, even with the O-ring squashed; slowest %.0f mT per mm'%(-np.diff(u).max()*66/(TRAVEL+.3)))
    print('Other gaps: top/middle/bottom gf, sensor range mT')     # the sensor board moves with the bottom magnet
    for g in(2.3,2.6,3,3.4):
        d=g-(STEM_Z-LOWER_Z-TRAVEL); y=[force(g+t) for t in(TRAVEL,TRAVEL/2,0)]; q=signal(d); print(f'  gap {g}: {y[0]:.0f}/{y[1]:.0f}/{y[2]:.0f}  {q[0]:.0f} to {q[-1]:.0f}')
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(12,4.6))
    for a,y,t,u in((ax[0],f,'Force, N35 magnets','gf'),(ax[1],s,'Field at the sensor','mT')):
        a.plot(T,y,lw=2,label='simulated'); a.plot(T,np.polyval(np.polyfit(T,y,1),T),'k--',lw=1,label='straight line'); a.set(title=t,xlabel='press (mm)',ylabel=u,ylim=(0,None) if y.min()>0 else None); a.grid(alpha=.3); a.legend()
    fig.tight_layout(); fig.savefig(pathlib.Path(__file__).parent.parent/'docs/curves.png',dpi=80)
