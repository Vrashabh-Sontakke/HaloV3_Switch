"""Generates the upright sensor board and the main-board footprint. Run with KiCad 9's Python.
Front = outer face (wire pads), back = inner face (sensor). Origin = sensor centre; the bottom edge is at y = 7.4."""
import pcbnew as p, pathlib, os
H=pathlib.Path(__file__).parent; STD=os.environ['KICAD9_FOOTPRINT_DIR']; mm=p.FromMM; F,B=p.F_Cu,p.B_Cu
PADS=[('1',1.6,'VCC'),('2',0,'OUT'),('3',-1.6,'GND')]
def fp(name,pads,lines,rot=0):
    o=[f'(footprint "{name}" (version 20240108) (generator "make_board") (layer "F.Cu") (attr smd)',
       '(property "Reference" "REF**" (at 0 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',f'(property "Value" "{name}" (at 0 2 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    o+=[f'(pad "{n}" smd rect (at {x:g} {y:g} {rot}) (size {w} {h}) (layers "F.Cu" "F.Mask"))' for n,x,y,w,h in pads]
    o+=[f'(fp_line (start {a} {b}) (end {c} {d}) (stroke (width 0.05) (type solid)) (layer "F.Fab"))' for a,b,c,d in lines]
    (H/'Halo.pretty'/f'{name}.kicad_mod').write_text('\n'.join(o)+')\n')
fp('Halo_Edge_Pads',[(n,x,5.95,1,2.4) for n,x,_ in PADS],[])
# switch centre at 0,0; the sensor board stands in the top right corner, turned 45 degrees, and its pads are soldered to these at a right angle
C=.5**.5; T=lambda along,out:(round((out-along)*C,3),round(-(out+along)*C,3))
fp('Halo_Main_Board',[(n,*T(x,8.25),1.9,1.1) for n,x,_ in PADS],[(-6.95,-6.95,6.95,-6.95),(6.95,-6.95,6.95,6.95),(6.95,6.95,-6.95,6.95),(-6.95,6.95,-6.95,-6.95),(*T(-2.3,7.1),*T(2.3,7.1))],45)
b=p.BOARD(); ds=b.GetDesignSettings(); ds.SetBoardThickness(mm(.6)); ds.m_CopperEdgeClearance=mm(.2); V=lambda x,y:p.VECTOR2I(mm(x+100),mm(y+100)); N={}
for n in('VCC','OUT','GND'): N[n]=p.NETINFO_ITEM(b,n); b.Add(N[n])
def put(lib,name,ref,val,x,y,pads,back=False,rot=0):
    f=p.FootprintLoad(lib,name); f.SetFPID(p.LIB_ID(pathlib.Path(lib).stem,name)); f.SetReference(ref); f.SetValue(val); b.Add(f); f.SetPosition(V(x,y))
    if back: f.Flip(V(x,y),p.FLIP_DIRECTION_LEFT_RIGHT)
    if rot: f.SetOrientationDegrees(rot)
    f.Reference().SetVisible(False)
    for q in f.Pads():
        q.SetNet(N[pads[q.GetNumber()]])
        if ref=='J1': q.SetLocalZoneConnection(p.ZONE_CONNECTION_FULL)
def tr(n,l,*pts,w=.3):
    for a,c in zip(pts,pts[1:]):
        t=p.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(l); t.SetNet(N[n]); b.Add(t)
def via(n,x,y):
    v=p.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetDrill(mm(.3)); v.SetWidth(F,mm(.6)); v.SetNet(N[n]); b.Add(v)
put(str(H/'Halo.pretty'),'Halo_Edge_Pads','J1','wires',0,0,{n:k for n,_,k in PADS})
put(STD+'/Package_TO_SOT_SMD.pretty','SOT-23','U1','DRV5055A3',0,0,{'1':'VCC','2':'OUT','3':'GND'},True,90)
put(STD+'/Capacitor_SMD.pretty','C_0603_1608Metric','C1','100nF',0,3,{'1':'VCC','2':'GND'},True,180)
tr('VCC',B,(.95,.94),(.95,2.2),(.775,3),(1.75,3)); via('VCC',1.75,3); tr('VCC',F,(1.75,3),(1.6,3.8),(1.6,5.95))
tr('OUT',B,(-.95,.94),(-.95,1.85)); via('OUT',-.95,1.85); tr('OUT',F,(-.95,1.85),(0,2.9),(0,5.95))
for x,y in((1.75,-1.4),(-1.75,-1.4),(-1.75,3),(1.75,.2)): via('GND',x,y)
for n,x,k in PADS:
    t=p.PCB_TEXT(b); t.SetText({'VCC':'+','OUT':'S','GND':'-'}[k]); t.SetPosition(V(x,.7)); t.SetLayer(p.F_SilkS); t.SetTextSize(p.VECTOR2I(mm(.9),mm(.9))); t.SetTextThickness(mm(.13)); b.Add(t)
o=[(-2.3,-2.1),(2.3,-2.1),(2.3,7.4),(-2.3,7.4)]
for a,c in zip(o,o[1:]+o[:1]):
    s=p.PCB_SHAPE(b,p.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(p.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
for L in(F,B):
    z=p.ZONE(b); z.SetLayer(L); z.SetNet(N['GND']); z.SetLocalClearance(mm(.2)); z.SetMinThickness(mm(.2)); ol=z.Outline(); ol.NewOutline()
    for x,y in((-2.1,-1.9),(2.1,-1.9),(2.1,7.2),(-2.1,7.2)): ol.Append(V(x,y))
    b.Add(z)
OUT=str(H/'halo_sensor.kicad_pcb'); p.SaveBoard(OUT,b); b=p.LoadBoard(OUT); p.ZONE_FILLER(b).Fill(b.Zones()); p.SaveBoard(OUT,b)
