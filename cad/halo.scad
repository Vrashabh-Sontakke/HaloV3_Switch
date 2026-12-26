// Halo V3. mm. z = 0 is the top face of the plate; the stem is drawn at rest. The housing is one hollow post around a round stem;
// the stem's lower half is a tube that slides down over a boss. The boss holds the bottom magnet; the round sensor board lies on top of it, sensor facing up.
part = "housing";    // housing | base | stem_mx | stem_choc
$fn = 128;
/* ---- fit ---- */
play = 0.05;         // gap per side between the stem's neck and the nubs in the top opening
key_gap = 0.05;      // gap per side of each rib in its groove; nubs and ribs are the only guides
relief = 0.2;        // gap per side of all the round walls, which never touch
shave = 0;           // stem: take this much more off each side if the printed stem is tight
fit = 0.05;          // around the magnets, per side
orings = true;       // false: stem for use with no O-rings; a collar replaces the top one and a longer tube the bottom one, so travel and force stay the same
/* ---- magnets, O-rings, motion ---- */
mag_d = 6; mag_h = 1.5; gap = 2.3;           // two identical magnets; gap: between them when pressed (at least 2.3, or the stem magnet can hit the sensor)
travel = 3.0; ring = 1;                      // ring: O-ring thickness; the same 9 x 1 ring top and bottom
mag_top = 2.5; z_in = mag_top - mag_h;       // inside ceiling of the stem = underside of its magnet (1.0)
z_step = 1.3;  z_roof = z_step + ring;       // the top O-ring lies on the step and meets the flat ceiling (2.3)
z_low = z_in - travel - gap;                 // bottom magnet's top face (-4.3)
floor_t = 0.4; z_end = z_low - mag_h - floor_t;       // base underside (-6.2)
z_floor = z_end + floor_t;  z_base = z_floor + ring;  // floor under the bottom O-ring (-5.8); housing underside, level with the top of that O-ring (-4.8)
z_tube = z_floor + ring + travel;            // lower end of the stem tube (-1.8); it lands on the bottom O-ring
pcb_t = 0.6; z_boss = z_low + 0.1; z_pcb = z_boss + pcb_t;    // sensor board: thickness; it lies on the boss (-4.2), 0.1 mm clear of the magnet; its top face (-3.6)
z_stop = orings ? z_step : z_roof;         // what the stem stops with: the O-ring on its step, or its own collar
z_foot = orings ? z_tube : z_tube - ring;    // end of the tube: lands on the bottom O-ring, or straight on the base's floor
/* ---- radii ---- */
hub_r = 4.5;tube_r = 5.5; tube_in = 4.7; boss_r = 4.5; ring_r = 6.3;  // ring_r: pocket for the bottom O-ring, clear of the rib tips
key_a = 0.45;                                // grooves: radius of a true half circle centred on the bore wall; the ribs follow it, smaller by key_gap
key_m = 0.04;                                // rounding where a rib meets the stem
key_clear = 0.25;                            // rib gap at the top end of the grooves, where the ribs never touch
key_in = 1.5;                                // with the key up, the close-fitting grooves already cover this much of the ribs' lower end
key_at = [0, 115, 245];                      // where the three ribs sit; slightly uneven, so the stem fits only one way round
key_len = 1.5;                               // rib length, up from the tube's lower end; equal to key_in, so a rib never meets the groove taper
key_lo = z_tube; key_hi = z_tube + key_len;
key_tap = z_tube + key_in;                   // the grooves fit closely up to here (-0.3), then widen over 0.5 mm and end (0.2)
nubs = 6; nub_r = 0.5;                        // half-round nubs around the top opening
pin_d = 0.75; pins = [[-2.54,2.72],[0,3.6],[2.54,2.72]];   // holes for 0.5 to 0.6 mm wire pins: S, +, -; 2.54 mm apart for jumper wire connectors; the middle one sits further out to clear the magnet
stem_top = 6.4; body = 13.9; flange = 15; top = 3.1;

module cbox(x,y,z0,z1){ translate([-x/2,-y/2,z0]) cube([x,y,z1-z0]); }
module rbox(s,z0,z1,r=.8){ translate([0,0,z0]) linear_extrude(z1-z0) offset(r) square(s-2*r,center=true); }
module cyl(r,z0,z1){ translate([0,0,z0]) cylinder(r=r,h=z1-z0); }
module cone(r0,r1,z0,z1){ translate([0,0,z0]) cylinder(r1=r0,r2=r1,h=z1-z0); }
// seen from above: g = key_gap gives the groove, a half circle cut into the bore wall; g = 0 gives the rib that follows it
module key2d(g) translate([tube_r+relief,0]) circle(key_a-key_gap+g);
module rib2d(g) { key2d(g); translate([tube_r-.3,-(key_a-key_gap+g)]) square([relief+.3, 2*(key_a-key_gap+g)]); }   // rib: round tip, straight sides down to the stem
module keys2d(g) for (a=key_at) rotate(a) key2d(g);
module bore2d(rp,g) offset(-.005) offset(.005) { circle(rp); keys2d(g); }       // bore with its grooves (the invisible rounding keeps the mesh clean)
module post2d(rp,g) offset(-key_m) offset(key_m) { circle(rp); for (a=key_at) rotate(a) rib2d(g); }     // stem with its ribs, roots rounded
module neck() difference() { cyl(hub_r+relief, 0, 20);   // top opening; both ends of each nub slope back so nothing catches
  for (i=[0:nubs-1]) rotate(i*360/nubs) translate([hub_r+play+nub_r,0]) hull() { cylinder_z(nub_r, z_roof+.18, top-.18); cylinder_z(nub_r-.13, z_roof-.01, top+.01); } }
module cylinder_z(r,z0,z1) translate([0,0,z0]) cylinder(r=r,h=z1-z0,$fn=64);
eps = 0.003;         // keeps joined sections from sharing a surface
module slab(z0,z1) translate([0,0,z0]) linear_extrude(z1-z0) children();

module housing() difference() {
  union() { rbox(body, z_base, 1); hull(){ rbox(flange, 0, 1.6, 1); rbox(14, 0, top, 1); }
            for (s=[-1,1], y=[-3.1,3.1]) translate([s*(body/2-.2),y,0]) hull(){ cbox(.3,1,-2.2,-1.25); translate([s*.17,0,0]) cbox(.3,1,-1.6,-1.3); } } // nubs hold a 1.2 mm plate
  // the bore: one plain round hole from the underside (edge softened) up to a flat ceiling; only its grooves fit closely
  cone(tube_r+relief+.15, tube_r+relief-.02, z_base-.001, z_base+.17);
  slab(z_base-1, key_tap) bore2d(tube_r+relief, key_gap);
  cyl(tube_r+relief+eps, key_tap-.01, z_roof);                             // above the grooves the bore is plain and round, 0.2 mm clear of the O-ring
  for (a=key_at) rotate(a) hull() { slab(key_tap-.01, key_tap) key2d(key_gap+eps); slab(key_tap+.5, key_tap+.51) key2d(key_clear-eps); }   // groove taper; the groove ends here, 0.5 mm above the ribs at rest
  for (a=key_at) rotate(a) hull() { slab(z_base-.02, z_base) key2d(key_gap+.2); slab(z_base+.29, z_base+.3) key2d(key_gap-eps); }           // small flare, guides the ribs in from below
  // top opening: the nubs touch the neck, the wall between them does not
  neck();
  for (s=[-1,1]) { translate([0,s*(6.2+2),0]) cbox(4.2, 4, z_base-1, -.1);         // base's two snap tongues
                   translate([0,s*6.25,0]) cbox(3.4, .5, -1.6, -.45); }
}
module tongues(z0) for (s=[-1,1]) { translate([0,s*6.585,0]) cbox(4, .69, z0, -.3);
  translate([0,s*6.27,0]) hull() { cbox(3.2, .08, -1.52, -.42); translate([0,-s*.17,0]) cbox(3.2, .1, -1.45, -1.1); } }


module base() difference() {
  union() {
    difference() { union() { rbox(body, z_end, z_base); tongues(z_base-.5); }
                   cyl(ring_r, z_floor, z_base+.01); }                              // one round pocket for the bottom O-ring
    cyl(boss_r, z_end, z_boss);
  }
  cyl(mag_d/2+fit, z_low-mag_h, 0);                                        // magnet drops in from above
  cyl(.9, -20, 0);                                                         // to push the magnet back out
  for (p=pins) translate(p) { translate([0,0,-20]) cylinder(d=pin_d, h=30, $fn=32); translate([0,0,z_end-.01]) cylinder(d1=1.5, d2=pin_d, h=.35, $fn=32);
                           translate([0,0,z_boss-.3]) cylinder(d1=pin_d, d2=1.35, h=.31, $fn=32); }   // room for solder under the board
  translate([5.4,5.4,0]) cbox(1.3,.35,z_end-1,z_end+.2);                   // - mark underneath, on the ground pin's side; + is always the middle pin
}
module key_end(z0,z1,z2) hull() { slab(min(z1,z2), max(z1,z2)) rib2d(-shave-eps);   // softened end of a key
                                 slab(min(z0,z1), max(z0,z1)) rib2d(-shave-.15); }
module stem(choc=false) difference() {
  union() {
    cyl(hub_r-shave, z_stop-.1, stem_top-.2);  cone(hub_r-shave, hub_r-shave-.2, stem_top-.201, stem_top);
    slab(z_tube+.25, key_hi-.15) post2d(tube_r-shave, -shave);  cyl(tube_r-shave-eps, key_hi-.16, z_stop-.15);                   // tube with its three ribs
    cone(tube_r-shave-.25, tube_r-shave-eps, z_tube, z_tube+.26);  cone(tube_r-shave-eps, tube_r-shave-.15, z_stop-.16, z_stop);
    if (!orings) { cyl(tube_r-shave-eps, z_foot+.25, z_tube+.4);  cone(tube_r-shave-.25, tube_r-shave-eps, z_foot, z_foot+.26); }
    for (a=key_at) rotate(a) { key_end(key_lo, key_lo+.15, key_lo+.26);  key_end(key_hi, key_hi-.15, key_hi-.16); }
  }
  cyl(tube_in, z_foot-1, z_in-.8);  cone(tube_in, 3.3, z_in-.801, z_in);                   // hollow tube over the boss; the slope keeps the join to the neck strong
  translate([0,0,z_in-.5]) cylinder(d=mag_d+2*fit, h=mag_h+.5);
  if (choc) for (s=[-1,1]) translate([s*2.85,0,0]) cbox(1.25, 3.05, 3.1, 20);
  else difference() { cyl(5.75/2, 3.1, 12); cbox(4,1.27,3,13); cbox(1.27,4,3,13); }
}
if (part=="housing") housing(); else if (part=="base") base(); else stem(part=="stem_choc");
