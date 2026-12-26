// Halo V3. mm. z = 0 is the top face of the plate; the stem is drawn at rest. The housing is one hollow post around a round stem;
// the stem's lower half is a tube that slides down over a boss. The boss holds the bottom magnet, with the round sensor board on top of it.
part = "housing";    // housing | base | stem_mx | stem_choc
$fn = 128;
/* ---- fit ---- */
play = 0.05;         // gap per side where the stem touches the housing
relief = 0.2;        // gap per side in the middle of the bore
key_gap = 0.06;      // gap per side of each key
shave = 0;           // stem: take this much more off each side if the printed stem is tight
fit = 0.05;          // around the magnets, per side
/* ---- magnets, O-rings, motion ---- */
mag_d = 6; mag_h = 1.5; gap = 3.4;           // two identical magnets; gap: between them when pressed (at least 3)
travel = 2.8; ring = 1;                      // ring: O-ring thickness; the same 9 x 1 ring top and bottom
mag_top = 2.3; z_in = mag_top - mag_h;       // inside ceiling of the stem = underside of its magnet (0.8)
z_step = 1.3;  z_roof = z_step + ring;       // the top O-ring lies on the step and meets the flat ceiling (2.3)
z_low = z_in - travel - gap;                 // bottom magnet's top face (-5.4)
floor_t = 0.4; z_end = z_low - mag_h - floor_t;       // base underside (-7.3)
z_floor = z_end + floor_t;  z_base = z_floor + ring;  // floor under the bottom O-ring (-6.9); housing underside, level with the top of that O-ring (-5.9)
z_tube = z_floor + ring + travel;            // lower end of the stem tube (-3.1); it lands on the bottom O-ring
z_pcb = -2.7; pcb_t = 0.6; z_boss = z_pcb - pcb_t;    // sensor board: top face, thickness; it lies on the boss (-3.3)
/* ---- radii ---- */
hub_r = 4.5;tube_r = 5.4; tube_in = 4.7; boss_r = 4.5; ring_r = 6;     // ring_r: room for the bottom O-ring
key_a = 0.45;                                // grooves: radius of a true half circle centred on the bore wall; the ribs follow it, smaller by key_gap
key_m = 0.04;                                // rounding where a rib meets the stem
key_clear = 0.25;                            // rib gap in the upper housing, where the ribs never touch
key_in = 1.5;                                // with the key up, the close-fitting grooves already cover this much of the ribs' lower end
key_at = [0, 115, 245];                      // where the three ribs sit; slightly uneven, so the stem fits only one way round
key_len = 1.5;                               // rib length, up from the tube's lower end; equal to key_in, so a rib never meets the groove taper
key_lo = z_tube; key_hi = z_tube + key_len;
key_tap = z_tube + key_in;                   // the grooves fit closely up to here (-1.6), then taper out over 0.5 mm
pin_r = 3.7; pin_d = 0.75;                   // three holes for 0.5 mm wire pins, at 45 (+), 315 (-) and 180 (S) degrees
stem_top = 6.4; body = 13.9; flange = 15; top = 3.1;

module cbox(x,y,z0,z1){ translate([-x/2,-y/2,z0]) cube([x,y,z1-z0]); }
module rbox(s,z0,z1,r=.8){ translate([0,0,z0]) linear_extrude(z1-z0) offset(r) square(s-2*r,center=true); }
module cyl(r,z0,z1){ translate([0,0,z0]) cylinder(r=r,h=z1-z0); }
module cone(r0,r1,z0,z1){ translate([0,0,z0]) cylinder(r1=r0,r2=r1,h=z1-z0); }
// seen from above: g = key_gap gives the groove, a half circle cut into the bore wall; g = 0 gives the rib that follows it
module key2d(g) translate([tube_r+play,0]) circle(key_a-key_gap+g);
module keys2d(g) for (a=key_at) rotate(a) key2d(g);
module bore2d(rp,g) offset(-.005) offset(.005) { circle(rp); keys2d(g); }       // bore with its grooves (the invisible rounding keeps the mesh clean)
module post2d(rp,g) offset(-key_m) offset(key_m) { circle(rp); keys2d(g); }     // stem with its ribs, roots rounded
eps = 0.003;         // keeps joined sections from sharing a surface
module slab(z0,z1) translate([0,0,z0]) linear_extrude(z1-z0) children();

module housing() difference() {
  union() { rbox(body, z_base, 1); hull(){ rbox(flange, 0, 1.6, 1); rbox(14, 0, top, 1); }
            for (s=[-1,1], y=[-3.1,3.1]) translate([s*(body/2-.2),y,0]) hull(){ cbox(.3,1,-2.2,-1.25); translate([s*.17,0,0]) cbox(.3,1,-1.6,-1.3); } } // nubs hold a 1.2 mm plate
  // the bore: straight up from the flat underside (edge softened), a smooth taper, then a little room up to a flat ceiling
  cone(tube_r+play+.15, tube_r+play-.02, z_base-.001, z_base+.17);
  slab(z_base-1, -2.2) bore2d(tube_r+play, key_gap);
  cone(tube_r+play+.01, tube_r+relief-.01, -2.23, -1.7);  slab(-2.23, -1.7) keys2d(key_gap+eps);   // starts a hair wider than the close fit, so no ridge is left
  slab(-1.71, key_tap) bore2d(tube_r+relief, key_gap);
  cyl(tube_r+relief+eps, key_tap-.01, key_tap+.51);
  for (a=key_at) rotate(a) hull() { slab(key_tap-.01, key_tap) key2d(key_gap+eps); slab(key_tap+.5, key_tap+.51) key2d(key_clear-eps); }   // groove taper
  slab(key_tap+.5, z_roof) bore2d(tube_r+relief, key_clear);
  for (a=key_at) rotate(a) hull() { slab(z_base-.02, z_base) key2d(key_gap+.2); slab(z_base+.29, z_base+.3) key2d(key_gap-eps); }           // small flare, guides the ribs in from below
  // plain round top opening, both edges broken so nothing catches
  cyl(hub_r+play, 0, 20);  cone(hub_r+play, hub_r+play+.2, top-.2, top+.001);  cone(hub_r+play+.15, hub_r+play, z_roof-.001, z_roof+.15);
  for (s=[-1,1]) { translate([0,s*(6.2+2),0]) cbox(4.2, 4, z_base-1, -.1);         // base's two snap tongues
                   translate([0,s*6.2,0]) cbox(3.4, .6, -1.6, -.45); }
}
module tongues(z0) for (s=[-1,1]) { translate([0,s*6.585,0]) cbox(4, .69, z0, -.3);
  translate([0,s*6.27,0]) hull() { cbox(3.2, .08, -1.52, -.42); translate([0,-s*.17,0]) cbox(3.2, .1, -1.45, -1.1); } }


module pin(a) rotate(a) translate([pin_r,0,0]) children();
module base() difference() {
  union() {
    difference() { union() { rbox(body, z_end, z_base); tongues(z_base-.5); }
                   cyl(ring_r, z_floor, 0); }                              // one round pocket for the bottom O-ring, flush with the key slots' outer walls
    cyl(boss_r, z_end, z_boss);
  }
  cyl(mag_d/2+fit, z_low-mag_h, 0);                                        // magnet drops in from above; the sensor hangs in the same hole
  translate([2.65,0,0]) cbox(1.9, 2.6, z_boss-1.1, 0);                     // room for the capacitor
  cyl(.9, -20, 0);                                                         // to push the magnet back out
  for (a=[45,315,180]) pin(a) { translate([0,0,-20]) cylinder(d=pin_d, h=30, $fn=32); translate([0,0,z_end-.01]) cylinder(d1=1.5, d2=pin_d, h=.35, $fn=32); }
  rotate(45) translate([7.6,0,0]) { cbox(1.2,.3,z_end-1,z_end+.2); cbox(.3,1.2,z_end-1,z_end+.2); }   // + and - marks underneath
  rotate(315) translate([7.6,0,0]) cbox(.3,1.2,z_end-1,z_end+.2);
}
module key_end(z0,z1,z2) hull() { slab(min(z1,z2), max(z1,z2)) key2d(-shave-eps);   // softened end of a key
                                 slab(min(z0,z1), max(z0,z1)) key2d(-shave-.15); }
module stem(choc=false) difference() {
  union() {
    cyl(hub_r-shave, z_step-.1, stem_top-.2);  cone(hub_r-shave, hub_r-shave-.2, stem_top-.201, stem_top);
    slab(z_tube+.25, key_hi-.15) post2d(tube_r-shave, -shave);  cyl(tube_r-shave-eps, key_hi-.16, z_step-.15);                   // tube with its three ribs
    cone(tube_r-shave-.25, tube_r-shave-eps, z_tube, z_tube+.26);  cone(tube_r-shave-eps, tube_r-shave-.15, z_step-.16, z_step);
    for (a=key_at) rotate(a) { key_end(key_lo, key_lo+.15, key_lo+.26);  key_end(key_hi, key_hi-.15, key_hi-.16); }
  }
  cyl(tube_in, z_tube-1, z_in-.4);  cone(tube_in, tube_in-.35, z_in-.401, z_in);           // hollow tube over the boss
  translate([0,0,z_in-.5]) cylinder(d=mag_d+2*fit, h=mag_h+.5);
  cyl(4, z_in-.5, z_in+.25);                                               // room above the sensor board's solder joints
  if (choc) for (s=[-1,1]) translate([s*2.85,0,0]) cbox(1.25, 3.05, 3.1, 20);
  else difference() { cyl(5.75/2, 3.1, 12); cbox(4,1.27,3,13); cbox(1.27,4,3,13); }
}
if (part=="housing") housing(); else if (part=="base") base(); else stem(part=="stem_choc");
