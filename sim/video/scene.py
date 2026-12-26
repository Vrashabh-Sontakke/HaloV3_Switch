import bpy,sys,math,os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; MESH,OUT,mode,W,H,SPP=a[0],a[1],a[2],int(a[3]),int(a[4]),int(a[5]); frames=a[6]
K=.1; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def mat(n,c,rough=.4,metal=0,coat=0,sss=0,bevel=.012):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.1,.07,.05); b.inputs['Subsurface Scale'].default_value=.3
    if bevel: v=nt.nodes.new('ShaderNodeBevel'); v.samples=4; v.inputs['Radius'].default_value=bevel; nt.links.new(v.outputs[0],b.inputs['Normal'])
    return m
M=dict(housing=mat('h',(.36,.48,.60),.36,sss=.15),base=mat('b',(.045,.06,.08),.42),stem=mat('s',(.88,.40,.07),.36,sss=.15),mag=mat('m',(.80,.79,.76),.16,1),pcb=mat('p',(.01,.13,.06),.28,coat=.6),chip=mat('c',(.012,.012,.014),.45),
  rubber=mat('r',(.02,.02,.022),.62,bevel=0),gold=mat('g',(.95,.67,.27),.22,1,bevel=0),tin=mat('t',(.75,.75,.76),.25,1,bevel=0),cap=mat('k',(.42,.26,.13),.45),white=mat('w',(.85,.85,.85),.6,bevel=0))
def fin(o,m,smooth=True):
    o.data.materials.clear(); o.data.materials.append(M[m])
    if smooth: bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    return o
def stl(n,m):
    bpy.ops.wm.stl_import(filepath=f'{MESH}/{n}.stl',global_scale=K); o=bpy.context.object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT'); return fin(o,m)
def cyl(r,z0,z1,m,x=0,y=0,v=96): bpy.ops.mesh.primitive_cylinder_add(radius=r*K,depth=(z1-z0)*K,location=(x*K,y*K,(z0+z1)/2*K),vertices=v); return fin(bpy.context.object,m)
def box(x0,x1,y0,y1,z0,z1,m): bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2*K,(y0+y1)/2*K,(z0+z1)/2*K)); o=bpy.context.object; o.scale=((x1-x0)*K,(y1-y0)*K,(z1-z0)*K); bpy.ops.object.transform_apply(location=False,scale=True); return fin(o,m,False)
def ring(z,): bpy.ops.mesh.primitive_torus_add(major_radius=5*K,minor_radius=.5*K,major_segments=128,minor_segments=32,location=(0,0,z*K)); return fin(bpy.context.object,'rubber')
def group(name,obs):
    e=bpy.data.objects.new(name,None); col.objects.link(e)
    for o in obs: o.parent=e
    return e
def text(s,x,y,z,h):
    c=bpy.data.curves.new(s,'FONT'); c.body=s; c.size=h*K; c.align_x=c.align_y='CENTER'; o=bpy.data.objects.new(s,c); o.location=(x*K,y*K,z*K); col.objects.link(o); c.materials.append(M['white']); return o
board=[cyl(4.45,-4.2,-3.6,'pcb'),box(-.65,.65,-1.46,1.46,-3.5,-2.48,'chip'),box(2.35,3.05,-.45,.45,-3.58,-2.75,'cap')]
board+=[box(2.3,3.1,s*.45 if s>0 else -.85,.85 if s>0 else -.45,-3.59,-2.73,'tin') for s in(1,-1)]
board+=[box(x-.62 if x<0 else x-.1,x+.1 if x<0 else x+.62,y-.2,y+.2,-3.59,-3.42,'tin') for x,y in((-.9,-.95),(-.9,.95),(.9,0))]
board+=[text(t,x,y,-3.595,.9) for t,x,y in(('S',-3.55,1.4),('+',-1.1,3.3),('-',3.6,1.7))]
for x,y in((-2.54,2.72),(0,3.6),(2.54,2.72)): board+=[cyl(.5,-3.6,-3.57,'gold',x,y,48),cyl(.3,-9.6,-3.2,'gold',x,y,32)]; bpy.ops.mesh.primitive_uv_sphere_add(radius=.45*K,location=(x*K,y*K,-3.57*K)); o=bpy.context.object; o.scale=(1,1,.6); board.append(fin(o,'tin'))
G=dict(base=group('base',[stl('base_cut','base')]),mlow=group('mlow',[cyl(2.98,-5.8,-4.3,'mag')]),board=group('board',board),rlow=group('rlow',[stl('ring_low','rubber')]),mtop=group('mtop',[cyl(2.98,1,2.5,'mag')]),stem=group('stem',[stl('stem_mx_cut','stem')]),rtop=group('rtop',[stl('ring_top','rubber')]),housing=group('housing',[stl('housing_cut','housing')]))
# explode offset in mm, start and end of its move (share of the assembly)
EX=dict(base=(-9,.0,.0),mlow=(-4.5,.0,.38),board=(1.5,.10,.50),rlow=(-.5,.04,.44),mtop=(4.5,.18,.52),stem=(12,.22,.66),rtop=(18.5,.16,.58),housing=(25,.38,.92))
EX['base']=(-9,.1,.6)
ease=lambda t:(lambda u:u*u*u*(u*(6*u-15)+10))(min(1,max(0,t)))
NA,NP=72,13
bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,-2.1)); fl=bpy.context.object; fm=mat('floor',(.90,.90,.91),.5,bevel=0); fl.data.materials.append(fm)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.84,.90,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
def light(loc,tgt,size,e,c=(1,1,1)):
    d=bpy.data.lights.new('l','AREA'); d.size=size; d.energy=e; d.color=c; o=bpy.data.objects.new('l',d); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); col.objects.link(o)
light((4.5,-3.2,5.5),(0,0,0),2.5,260,(1,.96,.9)); light((-5,-4,3),(0,0,0),4,110,(.85,.92,1)); light((-1.5,5,4),(0,0,.3),2,240)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); col.objects.link(co); sc.camera=co; cam.lens=70; cam.dof.use_dof=True; cam.dof.aperture_fstop=5.6
def setf(i):
    s=min(1,i/(NA-1)); p=0 if i<NA else 3*(1-math.cos(math.pi*(i-NA+1)/NP))/2
    for n,(off,t0,t1) in EX.items(): G[n].location.z=off*K*(1-ease((s-t0)/max(1e-6,t1-t0)))
    for n in('stem','mtop','rtop'): G[n].location.z-=p*K
    q=ease(s); az=math.radians(-88+43*q); el=math.radians(21+7*q); q=ease((s-.34)/.66); d=14.2-7.9*q; tz=.60*(1-q)-.17*q; t=Vector((0,0,tz)); co.location=t+Vector((d*math.cos(el)*math.cos(az),d*math.cos(el)*math.sin(az),d*math.sin(el))); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); cam.dof.focus_distance=d-.3
r=sc.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=H; r.image_settings.file_format='PNG'; r.use_persistent_data=True; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=6; cy.caustics_reflective=cy.caustics_refractive=False; cy.seed=3
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.12
r.threads_mode='FIXED'; r.threads=4
L=range(NA+NP) if frames=='all' else [int(x) for x in frames.split(',')]
for i in L:
    f=f'{OUT}/f{i:03d}.png'
    if mode!='test' and os.path.exists(f): continue
    setf(i); r.filepath=f; bpy.ops.render.render(write_still=True); print('FRAME',i,flush=True)
