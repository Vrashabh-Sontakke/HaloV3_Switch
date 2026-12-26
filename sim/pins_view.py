"""Writes docs/pins.png: the three pins with a jumper wire connector (3-way, 2.54 mm, about 14 mm long) under the switch."""
import numpy as np, pathlib, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; from matplotlib.path import Path; from matplotlib.patches import PathPatch, Rectangle, Circle
R=pathlib.Path(__file__).parent.parent; INK,MUTED,PIN,BLK='#1f1f1e','#6b6a66','#c9a227','#2b2b2a'; PINS=(('S',-2.54,2.72),('+',0,3.6),('\u2212',2.54,2.72))
END=-6.2; Y0=.4; L=14; T=2.54                                   # base underside; where the connector starts; its length and thickness
fig,(a,b)=plt.subplots(1,2,figsize=(11,6.2),gridspec_kw=dict(width_ratios=(1,1.25)),facecolor='white')
def cut(ax,name,o,n,cols,color,flip=1):
    v=[];c=[]
    for d in trimesh.load(R/f'stl/{name}.stl').section(plane_origin=o,plane_normal=n).discrete: v+=list(d[:,cols]*[flip,1]); c+=[Path.MOVETO]+[Path.LINETO]*(len(d)-2)+[Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(v,c),fc=color,ec=INK,lw=.8))
cut(a,'base',[0,0,END+.1],[0,0,1],[0,1],'#a9c0d2',-1)            # seen from below, so left and right swap
a.add_patch(Rectangle((-1.5*T,Y0-L),3*T,L,fc=BLK,ec=INK,zorder=4))
for t,x,y in PINS:
    a.plot([-x,-x],[y,Y0],color=PIN,lw=5,solid_capstyle='round',zorder=3); a.add_patch(Circle((-x,y),.3,fc=PIN,ec=INK,zorder=5)); a.text(-x,5.2,t,ha='center',va='center',fontsize=14,weight='bold',color=INK,zorder=6)
    a.plot([-x,-x],[Y0-L,Y0-L-2],color={'S':'#e0a100','+':'#d9483b'}.get(t,'#555'),lw=4,zorder=3)
for u,w in((-T,0),(0,T)): a.annotate('',(u,8.1),(w,8.1),arrowprops=dict(arrowstyle='<->',color=MUTED,shrinkA=0,shrinkB=0)); a.text((u+w)/2,8.5,'2.54',ha='center',fontsize=9,color=MUTED)
a.set(xlim=(-8.5,8.5),ylim=(-16.5,9.6)); a.set_title('From below: pins bent flat, 3-way connector',fontsize=11)
for n,c in(('housing','#8fb8d8'),('base','#6f94b0'),('stem_mx','#f0b04f')): cut(b,n,[1e-3,0,0],[1,0,0],[1,2],c)
for s in(-1,1): b.add_patch(Rectangle((7 if s>0 else -10.5,-1.2),3.5,1.2,fc='#c4c3bd',ec=INK,lw=.8))
for z,h,c in((-5.8,1.5,'#d9483b'),(1,1.5,'#d9483b')): b.add_patch(Rectangle((-3,z),6,h,fc=c,ec=INK,lw=.8))
b.add_patch(Rectangle((-4.45,-4.2),8.9,.6,fc='#2c7a4b',ec=INK,lw=.8)); b.add_patch(Rectangle((-1.45,-3.6),2.9,1.12,fc='#5b3a8c',ec=INK,lw=.8))
zc=END-.1-T/2; b.plot([3.6,3.6,Y0],[-3.1,zc,zc],color=PIN,lw=4,solid_joinstyle='round',zorder=5); b.add_patch(Rectangle((Y0-L,zc-T/2),L,T,fc=BLK,ec=INK,zorder=6))
b.annotate('',(9.2,0),(9.2,zc-T/2),arrowprops=dict(arrowstyle='<->',color=MUTED,shrinkA=0,shrinkB=0)); b.text(9.5,(zc-T/2)/2-1,f'{-(zc-T/2):.1f} mm',color=MUTED,fontsize=10,va='center'); b.plot([Y0,9.6],[zc-T/2]*2,color=MUTED,lw=.7,ls=':')
b.set(xlim=(-14.5,13),ylim=(-10.5,7.5)); b.set_title('From the side, cut through the middle pin',fontsize=11)
for x in(a,b): x.set_aspect('equal'); x.axis('off')
fig.tight_layout(); fig.savefig(R/'docs/pins.png',dpi=80); print(f'plate top to connector underside {-(zc-T/2):.2f} mm')
