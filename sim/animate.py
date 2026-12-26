"""Writes docs/press.gif: the real parts cut in half, pressed and released, with the simulated force and sensor reading."""
import numpy as np, pathlib, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; from matplotlib.path import Path; from matplotlib.patches import PathPatch, Rectangle, Circle
from matplotlib.transforms import Affine2D; from PIL import Image
from model import force, axis, MAG, STEM_Z, LOWER_Z, SENSOR_Z, TRAVEL
R=pathlib.Path(__file__).parent.parent; INK,MUTED,GRID,LINE='#1f1f1e','#6b6a66','#e6e5e0','#2a78d6'
plt.rcParams.update({'font.size':11,'text.color':INK,'axes.labelcolor':MUTED,'xtick.color':MUTED,'ytick.color':MUTED,'axes.edgecolor':'#c9c8c2'})
F=lambda t:force(STEM_Z-LOWER_Z-t); B=lambda t:axis(MAG,SENSOR_Z-LOWER_Z+MAG[1]/2)-axis(MAG,STEM_Z-t-SENSOR_Z+MAG[1]/2)
fig=plt.figure(figsize=(10,5.2),facecolor='white'); g=fig.add_gridspec(2,2,width_ratios=(1.45,1),left=.01,right=.975,top=.92,bottom=.1,hspace=.5,wspace=.12)
ax=fig.add_subplot(g[:,0]); ax.set(xlim=(-10.2,10.2),ylim=(-8.8,7.4),aspect='equal'); ax.axis('off'); moving=[]
def part(name,color):                                    # cut through the centre and one rib
    v=[];c=[]
    for d in trimesh.load(R/f'stl/{name}.stl').section(plane_origin=[0,1e-3,0],plane_normal=[0,1,0]).discrete:
        v+=list(d[:,[0,2]]); c+=[Path.MOVETO]+[Path.LINETO]*(len(d)-2)+[Path.CLOSEPOLY]
    return PathPatch(Path(v,c),fc=color,ec=INK,lw=.8)
def add(p,move=False,z=2):
    p.set_zorder(z); ax.add_patch(p); moving.extend([p]*move); return p
box=lambda x0,x1,z0,z1,c:Rectangle((x0,z0),x1-x0,z1-z0,fc=c,ec=INK,lw=.8)
for s in(-1,1): add(box(*sorted((s*7,s*10.5)),-1.2,0,'#c4c3bd'),z=1)
add(part('housing','#8fb8d8')); add(part('base','#6f94b0')); add(part('stem_mx','#f0b04f'),True)
add(box(-3,3,LOWER_Z-1.5,LOWER_Z,'#d9483b')); add(box(-3,3,STEM_Z,STEM_Z+1.5,'#d9483b'),True)
add(box(-4.45,4.45,-4.2,-3.6,'#2c7a4b')); add(box(-1.45,1.45,-3.6,-2.48,'#5b3a8c')); add(box(2.3,3.1,-3.6,-2.73,'#a8783a')); add(box(-3.95,-3.45,-8,-3.1,'#c9a227'),z=3)
for s in(-1,1): add(Circle((s*5,1.8),.5,fc='#2b2b2a',ec=INK),True); add(Circle((s*5,-5.3),.5,fc='#2b2b2a',ec=INK))
for t,xy,at in(('stem magnet',(-2,1.9),(-10,5.6)),('sensor',(1.2,-3),(4.2,-7.9)),('bottom magnet',(-1,-5.4),(-2.6,-7.9)),('O-ring',(5.2,-5.3),(7.6,-6.6))):
    note=ax.annotate(t,xy,at,ha='left',va='center',color=INK,fontsize=10,zorder=9,arrowprops=dict(arrowstyle='-',color=MUTED,lw=.9))
    if t=='stem magnet': follow=note
for t,z in(('N',STEM_Z+1.05),('S',STEM_Z+.4)): moving.append(ax.text(0,z,t,color='white',ha='center',va='center',fontsize=9,weight='bold',zorder=5))
for t,z in(('S',LOWER_Z-.42),('N',LOWER_Z-1.1)): ax.text(0,z,t,color='white',ha='center',va='center',fontsize=9,weight='bold',zorder=5)
head=fig.text(.045,.945,'',fontsize=14,weight='bold')
T=np.linspace(0,TRAVEL,61); dots=[]
for i,(f,t,u,lim) in enumerate(((F,'Force',' gf',(0,115)),(B,'Sensor reading',' mT',(-50,140)))):
    a=fig.add_subplot(g[i,1]); y=[f(x) for x in T]; a.plot(T,y,color=LINE,lw=2,zorder=3); a.set(xlim=(0,3.15),ylim=lim,xticks=(0,1,2,3)); a.grid(color=GRID,lw=.8); a.set_axisbelow(True)
    if lim[0]<0: a.axhline(0,color='#a9a8a2',lw=1); a.set_xlabel('press (mm)')
    for s in('top','right'): a.spines[s].set_visible(False)
    a.set_title(f'{t}, simulated ({u.strip()})',loc='left',fontsize=11,color=MUTED); val=a.text(1,1.04,'',transform=a.transAxes,ha='right',va='bottom',fontsize=14,weight='bold')
    dots.append((f,u,a.plot([],[],'o',ms=10,color=LINE,mec='white',mew=2,zorder=5,clip_on=False)[0],val))
home={id(p):p.get_position() for p in moving if hasattr(p,'get_text')}
def frame(t):
    for p in moving:
        if hasattr(p,'get_text'): x,z=home[id(p)]; p.set_position((x,z-t))
        else: p.set_transform(Affine2D().translate(0,-t)+ax.transData)
    follow.xy=(-2,1.9-t); head.set_text(f'Halo V3: pressed {t:.1f} of {TRAVEL:.1f} mm')
    for f,u,d,v in dots: d.set_data([t],[f(t)]); v.set_text(f'{f(t):.0f}{u}'.replace('-0 ','0 ').replace('-','\u2212'))
    fig.canvas.draw(); return Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[...,:3].copy())
n=26; ease=(1-np.cos(np.linspace(0,np.pi,n)))/2*TRAVEL; down=[frame(t) for t in ease]
seq=down+down[-2:0:-1]; ms=[700]+[50]*(n-2)+[700]+[50]*(n-2)
sheet=Image.new('RGB',(down[0].width,down[0].height*2)); sheet.paste(down[0],(0,0)); sheet.paste(down[-1],(0,down[0].height)); pal=sheet.quantize(128)   # one palette for all frames, so colours do not flicker
q=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in seq]; q[0].save(R/'docs/press.gif',save_all=True,append_images=q[1:],duration=ms,loop=0,optimize=False)
