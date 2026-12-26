# cut-open copies of the real parts, so the inside can be seen
import trimesh,numpy as np,sys
out=sys.argv[1]; X=trimesh.boolean; T=trimesh.transformations.translation_matrix
box=lambda x0,x1,y0,y1,z0,z1:trimesh.creation.box([x1-x0,y1-y0,z1-z0],T([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]))
wedge=box(0,20,-20,0,-20,20)                      # open quarter: x+, y-
for n in('housing','base','stem_mx'):
    m=trimesh.load(f'stl/{n}.stl'); m.export(f'{out}/{n}_full.stl'); q=X.difference([m,wedge],engine='manifold'); print(n,q.is_watertight,len(q.faces)); q.export(f'{out}/{n}_cut.stl')
for n,z in(('ring_low',-5.3),('ring_top',1.8)):
    m=trimesh.creation.torus(5,.5,major_sections=128,minor_sections=32); m.apply_translation([0,0,z]); q=X.difference([m,wedge],engine='manifold'); print(n,q.is_watertight); q.export(f'{out}/{n}.stl')
