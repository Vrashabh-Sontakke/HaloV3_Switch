// Halo V3. mm. z = 0 is the top face of the plate; the stem is drawn at rest. The housing is one hollow post around a round stem;
// the stem's lower half is a tube that slides down over a boss holding the bottom magnet. Upright sensor board in the +x +y corner.
part = "housing";    // housing | base | plug | stem_mx | stem_choc
low_h = 1.5;         // plug: thickness of the bottom magnet
$fn = 128;
/* ---- fit ---- */
play = 0.05;         // gap per side where the stem touches the housing
relief = 0.2;        // gap per side in the middle of the bore
key_gap = 0.06;      // gap per side of each key
shave = 0;           // stem: take this much more off each side if the printed stem is tight
fit = 0.05;          // around the magnets, per side
thr = 0.1;           // thread gap per side
/* ---- magnets, O-rings, motion ---- */
mag_d = 6; mag_h = 1.5; gap = 3.4;           // two identical magnets; gap: between them when pressed, plug flush
travel = 2.8; ring = 1;                      // ring: O-ring thickness, top and bottom
mag_top = 2.3; z_in = mag_top - mag_h;       // inside ceiling of the stem = underside of its magnet (0.8)
z_step = 1.3;  z_roof = z_step + ring;       // the top O-ring lies on the step and meets the flat ceiling (2.3)
z_boss = z_in - travel - ring;               // top of the boss = seat of the bottom O-ring (-3.0)
z_low = z_in - travel - gap;                 // bottom magnet's top face, plug flush (-5.4)
up = 1;                                      // the plug can go in this much further
floor_t = 0.4; z_end = z_low - 1.5 - floor_t;         // base underside (-7.3)
z_base = -6.5; z_floor = -6.8;               // housing underside; floor under the stem tube
z_tube = -3.6;                               // lower end of the stem tube
/* ---- radii ---- */
hub_r = 4.15; tube_r = 5.2; tube_in = 4.45; boss_r = 4.2; spigot_r = 3.05;
key_r = 6.2; key_w = 1.6; key_lo = -2.9; key_hi = 0.4;   // two keys on the stem, at 135 and 315 degrees
plug_r = 3.35; plug_t = 0.25;                // plug thread: root radius, depth
bd_r = 6.5; bd_w = 4.6; bd_top = 2.2;        // sensor board: inner face radius, width, top edge
stem_top = 6.4; body = 13.9; flange = 15; top = 3.1; pitch = 0.8;

module cbox(x,y,z0,z1){ translate([-x/2,-y/2,z0]) cube([x,y,z1-z0]); }
module rbox(s,z0,z1,r=.8){ translate([0,0,z0]) linear_extrude(z1-z0) offset(r) square(s-2*r,center=true); }
module cyl(r,z0,z1){ translate([0,0,z0]) cylinder(r=r,h=z1-z0); }
module cone(r0,r1,z0,z1){ translate([0,0,z0]) cylinder(r1=r0,r2=r1,h=z1-z0); }
module keys(r,w,z0,z1) for (a=[135,315]) rotate(a) translate([4.8,-w/2,z0]) cube([r-4.8,w,z1-z0]);
module diag(r0,r1,w,z0,z1) rotate(45) translate([r0,-w/2,z0]) cube([r1-r0,w,z1-z0]);
// thread as one twisted solid: root radius rc, crest rc+d; the phase depends only on z, so matching parts line up
module thread(rc, d, z0, z1) translate([0,0,z0]) rotate(360*z0/pitch)
  linear_extrude(z1-z0, twist=-360*(z1-z0)/pitch, slices=ceil((z1-z0)/pitch*64))
    polygon([for (i=[0:127]) let (a=i*360/128, u=abs(a-180)/180, r=rc+d*min(1,max(0,1.35-1.7*u))) [r*cos(a), r*sin(a)]]);
module board_slot() { diag(bd_r, bd_r+.65, bd_w+.1, -20, bd_top+.05);     // slot for the board, closed above the wires
                      diag(bd_r+.3, 12, 20, -20, -2.4); }                 // corner cut away: wires and solder

module housing() difference() {
  union() { rbox(body, z_base, 1); hull(){ rbox(flange, 0, 1.6, 1); rbox(14, 0, top, 1); }
            for (s=[-1,1], y=[-3.1,3.1]) translate([s*(body/2-.2),y,0]) hull(){ cbox(.3,1,-2.2,-1.25); translate([s*.17,0,0]) cbox(.3,1,-1.6,-1.3); } } // nubs hold a 1.2 mm plate
  // the bore: close fit below, a smooth taper, then a little room up to a flat ceiling
  cyl(tube_r+play, z_base-1, -2.9);  cone(tube_r+play, tube_r+relief, -2.91, -2.4);  cyl(tube_r+relief, -2.41, z_roof);
  cone(tube_r+play+.3, tube_r+play, z_base-.01, z_base+.3);
  // plain round top opening, both edges broken so nothing catches
  cyl(hub_r+play, 0, 20);  cone(hub_r+play, hub_r+play+.2, top-.2, top+.001);  cone(hub_r+play+.15, hub_r+play, z_roof-.001, z_roof+.15);
  keys(key_r+.2, key_w+2*key_gap, z_base-1, key_hi+.3);
  board_slot();  diag(4.8, bd_r+.1, 3.4, -20, 1.4);                       // board, and the sensor's window
  for (s=[-1,1]) { translate([0,s*(6.2+2),0]) cbox(4.2, 4, z_base-1, -.1);         // base's two snap tongues
                   translate([0,s*6.2,0]) cbox(3.4, .6, -1.6, -.45); }
}
module tongues(z0) for (s=[-1,1]) { translate([0,s*6.585,0]) cbox(4, .69, z0, -.3);
  translate([0,s*6.27,0]) hull() { cbox(3.2, .08, -1.52, -.42); translate([0,-s*.17,0]) cbox(3.2, .1, -1.45, -1.1); } }

module base() difference() {
  union() {
    difference() { union() { rbox(body, z_end, z_base); tongues(z_base-.5); }  cyl(tube_r+.3, z_floor, 0); }   // tongues start inside the plate
    cyl(boss_r, z_end, z_boss);  cone(spigot_r, spigot_r-.15, z_boss-.1, z_boss+.5);     // flat boss; the O-ring sits around this pip
  }
  thread(plug_r+thr, plug_t, z_end-1, z_low+up);
  board_slot();
}
module stem(choc=false) difference() {
  union() {
    cyl(hub_r-shave, z_step-.1, stem_top-.2);  cone(hub_r-shave, hub_r-shave-.2, stem_top-.201, stem_top);
    cyl(tube_r-shave, z_tube+.25, z_step-.15);  cone(tube_r-shave-.25, tube_r-shave, z_tube, z_tube+.251);
    cone(tube_r-shave, tube_r-shave-.15, z_step-.151, z_step);
    keys(key_r, key_w-2*shave, key_lo, key_hi);
  }
  cyl(tube_in, z_tube-1, z_in-.4);  cone(tube_in, boss_r-.1, z_in-.401, z_in);           // hollow tube over the boss
  translate([0,0,z_in-.5]) cylinder(d=mag_d+2*fit, h=mag_h+.5);
  if (choc) for (s=[-1,1]) translate([s*2.85,0,0]) cbox(1.25, 3.05, 3.1, 20);
  else difference() { cyl(5.75/2, 3.1, 12); cbox(4,1.27,3,13); cbox(1.27,4,3,13); }
}
module plug() difference() {                   // holds the bottom magnet; turn it to change the spacing: one turn = 0.8 mm
  thread(plug_r, plug_t, z_low-low_h-floor_t, z_low);
  cyl(mag_d/2+fit, z_low-low_h, z_low+1);
  cbox(5, 1.2, -20, 0);                                                    // screwdriver slot, also pushes the magnet out
  for (a=[0:45:315]) rotate(a) translate([2.6,-.15,z_low-low_h-floor_t-1]) cube([.6,.3,1.15]);  // 8 marks, 0.1 mm apart
}
if (part=="housing") housing(); else if (part=="base") base(); else if (part=="plug") plug(); else stem(part=="stem_choc");
