// Achyuta Labs - MacBook vertical-lean stand (AL000xx, experimental)
// Designed from scratch. Laptop stands on its front edge, keyboard facing you,
// leaning back on a padded backrest; the open screen tips forward above it.
// Axes: x = depth (0 back .. L front, user side), y = width, z = up.
// Prints upright on its flat bottom, no supports.

part = "body";          // "body" | "pad_back" | "pad_slot" | "logo" | "all"

L      = 220;   // depth
W      = 160;   // width
H      = 70;    // backrest top height
lean   = 70;    // laptop angle from desk (deg). 90 = vertical
slotW  = 18;    // slot width, perpendicular to laptop (16" Pro is 16.8 mm)
slotZ  = 10;    // slot floor height
lipZ   = 28;    // front lip height
slotX  = 120;   // where backrest face meets slot floor
padT   = 1.6;   // pad recess depth
padM   = 14;    // pad margin from sides
logo   = true;  // deboss icon on the right side face
logoD  = 0.8;
r_out  = 4;     // outer rounding
r_in   = 1.5;   // slot inner fillet
edge   = 2.0;   // side-face edge softening

t   = tan(90 - lean);       // horizontal run per mm of rise
sw  = slotW / sin(lean);    // horizontal slot width
$fn = 64;

function bx(z) = slotX - (z - slotZ) * t;          // backrest face x at height z
function lx(z) = slotX + sw - (z - slotZ) * t;     // lip inner face x at height z

module profile_raw() {
  polygon([
    [4,0], [L-4,0], [L,4], [L,8],
    [205,11], [185,17], [165,23], [150,27], [lx(lipZ)+4,lipZ],
    [lx(lipZ),lipZ], [lx(slotZ),slotZ], [bx(slotZ),slotZ],
    [bx(H),H], [bx(H)-10,H],
    [72,59], [50,43], [28,28], [10,19], [0,16], [0,4]
  ]);
}
module profile(o=0) {
  offset(delta=o) offset(r=-r_in) offset(r=r_in) offset(r=r_out) offset(delta=-r_out) profile_raw();
}
// extrude profile along y with softened side edges
module body_solid() {
  steps = 4;
  rotate([90,0,0]) translate([0,0,-W]) {
    translate([0,0,edge]) linear_extrude(W-2*edge) profile();
    for (i=[0:steps-1]) {
      o = -edge*(1 - cos(90*(i+1)/steps));   // quarter-round approximation
      z = edge*(1 - sin(90*(i+1)/steps));
      zz= edge*(1 - sin(90*i/steps));
      h = zz - z;
      translate([0,0,z]) linear_extrude(h+0.01) profile(o);
      translate([0,0,W-z-h-0.01]) linear_extrude(h+0.01) profile(o);
    }
  }
}
// pad strip on the backrest face (where laptop bottom rests)
module pad_back_shape(extra=0) {
  z0 = 36; z1 = H - r_out - 2;
  len = (z1 - z0) / sin(lean);
  translate([bx(z0), padM - extra, z0])
    rotate([0, -(90 - lean), 0])          // align with face, leaning back
      translate([-(padT+extra), 0, 0]) cube([padT + 0.6 + 2*extra, W - 2*padM + 2*extra, len]);
}
module pad_slot_shape(extra=0) {
  translate([bx(slotZ) + 2, padM - extra, slotZ - padT])
    cube([sw - 4, W - 2*padM + 2*extra, padT + 0.01]);
}
module logo2d() { resize([30,0], auto=true) import("achyuta-labs-icon.svg", center=true); }
module logo_cut() {
  translate([70, logoD - 0.01, 28]) rotate([90,0,0]) linear_extrude(logoD + 1) logo2d();
}
module body() {
  difference() {
    body_solid();
    pad_back_shape(0.2);
    pad_slot_shape(0.2);
    if (logo) logo_cut();
  }
}
module pad_back() { pad_back_shape(0); }
module pad_slot() { pad_slot_shape(0); }

if (part == "body") body();
if (part == "pad_back") pad_back();
if (part == "pad_slot") pad_slot();
if (part == "logo") intersection() { body_solid(); logo_cut(); }
if (part == "all") { body(); color("black") { pad_back(); pad_slot(); } }
