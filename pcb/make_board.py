"""Generates the sensor board and the optional main-board footprint. Run with KiCad 9's Python."""
import pcbnew as p, pathlib, os, math
H=pathlib.Path(__file__).parent; STD=os.environ['KICAD9_FOOTPRINT_DIR']; mm=p.FromMM; F,B=p.F_Cu,p.B_Cu
PINS=[('1',0,-3.6,'VCC'),('2',-2.54,-2.72,'OUT'),('3',2.54,-2.72,'GND')]     # wire pins 2.54 mm apart: S, +, -
def fp(name,holes,pad=1.0,drill=.7):
    o=[f'(footprint "{name}" (version 20240108) (generator "make_board") (layer "F.Cu") (attr through_hole)',
       '(property "Reference" "REF**" (at 0 -8.5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',f'(property "Value" "{name}" (at 0 8.5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    for n,x,y,_ in PINS: o.append(f'(pad "{n}" thru_hole circle (at {x} {y}) (size {pad} {pad}) (drill {drill}) (layers "*.Cu" "*.Mask"))')
    for x,y,d,c in holes: o.append(f'(pad "" np_thru_hole circle (at {x} {y}) (size {d} {d}) (drill {d}) (layers "*.Cu" "*.Mask") (clearance {c}))')
    for a,b in(((-7,-7),(7,-7)),((7,-7),(7,7)),((7,7),(-7,7)),((-7,7),(-7,-7))): o.append(f'(fp_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width 0.05) (type solid)) (layer "F.Fab"))')
    (H/'Halo.pretty'/f'{name}.kicad_mod').write_text('\n'.join(o)+')\n')
C=[]
fp('Halo_Sensor_Pins',[(x,y,1.6,.7) for x,y in C])
fp('Halo_Main_Board',[],1.5,.8)       # optional: plugs the finished switch into a custom keyboard board
b=p.BOARD(); b.GetDesignSettings().SetBoardThickness(mm(.6)); b.GetDesignSettings().m_CopperEdgeClearance=mm(.2); V=lambda x,y:p.VECTOR2I(mm(x+100),mm(y+100)); N={}
for n in('VCC','OUT','GND'): N[n]=p.NETINFO_ITEM(b,n); b.Add(N[n])
def put(lib,name,ref,val,x,y,pads,back=False,rot=0):
    f=p.FootprintLoad(lib,name); f.SetFPID(p.LIB_ID(pathlib.Path(lib).stem,name)); f.SetReference(ref); f.SetValue(val); b.Add(f); f.SetPosition(V(x,y))
    if back: f.Flip(V(x,y),p.FLIP_DIRECTION_LEFT_RIGHT)
    if rot: f.SetOrientationDegrees(rot)
    f.Reference().SetVisible(False)
    for q in f.Pads():
        if q.GetNumber() in pads: q.SetNet(N[pads[q.GetNumber()]])
        if ref=='J1' and q.GetNumber()=='3': q.SetLocalZoneConnection(p.ZONE_CONNECTION_FULL)
def tr(n,l,*pts,w=.3):
    for a,c in zip(pts,pts[1:]):
        t=p.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(l); t.SetNet(N[n]); b.Add(t)
def via(n,x,y):
    v=p.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetDrill(mm(.3)); v.SetWidth(F,mm(.6)); v.SetNet(N[n]); b.Add(v)
put(str(H/'Halo.pretty'),'Halo_Sensor_Pins','J1','pins',0,0,{n:k for n,_,_,k in PINS})
put(STD+'/Package_TO_SOT_SMD.pretty','SOT-23','U1','DRV5055A4',0,0,{'1':'VCC','2':'OUT','3':'GND'})
put(STD+'/Capacitor_SMD.pretty','C_0603_1608Metric','C1','100nF',2.7,0,{'1':'VCC','2':'GND'},rot=270)
tr('VCC',F,(-.94,-.95),(-.94,-1.1),(0,-2.04),(0,-3.6)); tr('VCC',F,(0,-2.04),(.6,-1.6),(1.7,-1.6),(2.7,-.8))      # all parts on the top face, sensor facing the stem magnet
tr('OUT',F,(-.94,.95),(-2.2,.95),(-2.54,.61),(-2.54,-2.72))
for x,y in ((.5,1.25),(-.3,2.8),(-2.6,2.2),(3.6,.6)): via('GND',x,y)
def text(s,x,y,h=.8):
    t=p.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetLayer(p.F_SilkS); t.SetTextSize(p.VECTOR2I(mm(h),mm(h))); t.SetTextThickness(mm(.12)); b.Add(t)
for t_,x,y in(('+',-1.1,-3.3),('-',3.6,-1.7),('S',-3.55,-1.4)): text(t_,x,y)
c=p.PCB_SHAPE(b,p.SHAPE_T_CIRCLE); c.SetCenter(V(0,0)); c.SetEnd(V(4.45,0)); c.SetLayer(p.Edge_Cuts); c.SetWidth(mm(.1)); b.Add(c)
for L in(F,B):
    z=p.ZONE(b); z.SetLayer(L); z.SetNet(N['GND']); z.SetLocalClearance(mm(.2)); z.SetMinThickness(mm(.2)); ol=z.Outline(); ol.NewOutline()
    for i in range(72): ol.Append(V(4.2*math.cos(i*math.pi/36),4.2*math.sin(i*math.pi/36)))
    b.Add(z)
OUT=str(H/'halo_sensor.kicad_pcb'); p.SaveBoard(OUT,b); b=p.LoadBoard(OUT); p.ZONE_FILLER(b).Fill(b.Zones()); p.SaveBoard(OUT,b)
