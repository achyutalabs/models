// =====================================================================
//  Order no.002A - Snail tape dispenser, parametric OpenSCAD rebuild
//  Achyuta Labs. Rebuilt from the 5 uploaded STLs ("snail dispenser 20 v5").
//  Original design: TAPESY SNAIL by FunOrNothing (MakerWorld 2807284),
//  Standard Digital File License. Selling prints needs the designer's FON
//  membership.
//
//  Render one part:   openscad -D 'PART="body"' -o body.stl snail_dispenser.scad
//  PART = "body" | "logo_inlay" | "shell" | "c_ring" | "cutter_serrated"
//         | "cutter_pointed" | "assembly" | "all"
//
//  All parts are modelled in their own print orientation (flat face on the
//  bed at z = 0). Units: mm. Colours: body + C ring yellow, shell + cutters
//  + logo inlay black.
// =====================================================================
include <snail_lib.scad>
include <achyuta_logo_40mm.scad>
include <lotus_icon.scad>

PART = is_undef(PART_OVERRIDE) ? "all" : PART_OVERRIDE;
$fn = 96;

// ---------------------------------------------------------------------
//  BODY (yellow) - snail head, neck, foot and the tape hub
// ---------------------------------------------------------------------
body_h        = 24;      // body thickness (z)
plate_t       = 2;       // floor plate under the hub / tape area
edge_r        = 2;       // round-over on the back, top and head end edges

// tape hub (fits a 1 in / 25.4 mm core)
hub_c         = [35, 34.663];
hub_r_out     = 12.4;    // rigid hub: 0.3 mm loose on a 25.4 mm core, nothing flexes
hub_r_in      = 10.4;
hub_chamfer   = 1;       // 45 deg chamfer on the top outer edge of the hub
cap_knurl     = [48, 0.6];        // knurl teeth, depth
lotus_w       = 24;      // yellow lotus inlay on the cap face
lotus_depth   = 0.6;
// quarter-turn tape cap (black): two lugs ride in helical grooves inside the hub,
// the groove ceiling drops as the cap turns so it pulls itself down tight
cap_r         = 15.5;    // bigger than the core (12.7) so the roll can't slide off
cap_t         = 2;
cap_plug_r    = hub_r_in - 0.2;
lug_dr        = 1.0;     // lug sticks out this far past the plug
lug_h         = 1.5;
lug_ang       = 16;      // lug width in degrees
groove_run    = 40;      // degrees of turn to lock
groove_drop   = 0.4;     // ceiling drop along the groove: the locked lug is pinched ~0.05 mm
groove_clear  = 0.3;
// hidden bolt: a threaded post on the shell comes up through the body floor into the hub;
// a printed bolt goes in from the tape side and its head presses on a collar in the hub
bolt_d        = 10;      // M10 x 1.5, printed
bolt_p        = 1.5;
bolt_clear    = 0.25;    // per side: bolt thread is d - 2x this, nut thread d + 2x this
collar_top    = 10;      // top of the yellow collar inside the hub (bolt head seat)
shell_boss_r  = 8;       // threaded post on the shell
boss_gap      = 0.3;     // clearance round the post in the body floor + collar
bolt_head     = [18, 3]; // head diameter, height
bolt_slot     = [12, 2.2, 1.6];   // coin / screwdriver slot (length, width, depth)
bolt_tip_z    = -1.0;    // bolt end (body z); the shell keeps 1.5 mm solid under it
shell_screws  = [hub_c];  // bolt position (body xy)
shell_pegs    = [[21.3, 67.5]];       // rigid locating peg on the shell, into a hole in the neck
peg_d         = 3;
peg_h         = 4;
peg_clear     = 0.25;

// tape guard: the curved wall the tape roll sits against (TAPESY text removed, filled flush)
guard_r       = 31;

// the chin / foot "barrel" round-over: inset of the wall at height z above a face
// (measured from the original; first column z, second the inset)
roundover     = [[0,5.0],[0.05,4.92],[0.3,4.5],[0.6,4.0],[1,3.33],[1.5,2.5],[2,1.79],[2.5,1.27],
                 [3,0.88],[3.5,0.58],[4,0.35],[4.5,0.18],[5,0.07],[5.5,0.01],[5.6,0]];
// the nose fades the round-over out towards the head's end face: [start, end] scale per arc
nose_fade     = [[1.0, 0.7], [0.7, 0.1]];

// decorative groove along the back of the neck: depth below the back face at height z
back_groove_D = 3.79;
back_groove   = [[2.3,0],[2.6,0.02],[3.1,0.13],[3.6,0.36],[4.1,0.75],[4.6,1.18],[5.1,1.56],
                 [5.6,1.9],[6.1,2.21],[6.6,2.48],[7.1,2.72],[7.6,2.94],[8.1,3.12],[8.6,3.29],
                 [9.1,3.43],[9.6,3.54],[10.1,3.63],[10.6,3.71],[11.1,3.76],[11.6,3.78],[12.1,3.79],
                 [12.6,3.77],[13.1,3.74],[13.6,3.68],[14.1,3.6],[14.6,3.5],[15.1,3.37],[15.6,3.23],
                 [16.1,3.05],[16.6,2.85],[17.1,2.63],[17.6,2.37],[18.1,2.09],[18.6,1.77],
                 [19.1,1.41],[19.6,1.01],[20.1,0.57],[20.6,0.25],[21.1,0.07],[21.4,0]];

// blade slots (both take either cutter; 2 mm blade in a 2.4 mm slot)
slot_w        = 2.4;
slot_z        = [1.8, 22.2];
knob_r        = 2;       // snap knob the blade keyhole clicks onto
knob_neck     = 2;       // neck width (z)
knob_off      = 3.0;     // knob centre from the closed end of the slot
// head slot: frame origin at the closed end, along the top edge direction
head_slot_o   = [27.906, 90.061];
head_slot_dir = 18.45;   // degrees
head_slot_len = 16.84;
head_notch_r  = 8;       // round cut-back of the slot's upper wall
head_notch_s  = 15.2;    // its centre, along the slot
// foot slot (spare blade, enters from the bottom of the foot)
foot_slot_x   = [1, 3.4];
foot_slot_end = 22.863;
foot_cut_r    = 13.805;  // round cut-away under the foot that opens the slot
foot_cut_c    = [-2.337, 12];   // (y, z) of that cylinder's axis

// C ring (eyes) seat: curved slot through the jaw
ring_seat_c   = [36.73, 85.67];  // reference point
ring_seat_dir = 198.43;          // degrees, points from head into the jaw
ring_seat_ax  = 15.046;          // distance from reference point to the ring axis
ring_seat_r   = [15.928, 20.126];
ring_seat_w   = [-12, 2.659];   // from the head wall out through the chin
ring_vridge   = 1.1;             // height of the V ridge that clicks into the ring's notch

// logo (Achyuta Labs, 40 mm, black inlay on the z = 0 face, clear of the shell)
logo_depth    = 0.6;
logo_len      = 30;      // logo length (was 40)
logo_labs_h   = 3.2;     // LABS letter height, kept bold so it prints
logo_clear    = 0;       // grow the recess by this much per side if the inlay is tight

// outline of the body at mid height, counter-clockwise. Points are from the
// original model; every arc keeps its real centre and radius.
T_corner = [44.32, 99.44];
BODY_FOOT = [
    ["A", [0.792, 9.913], 10.25,  [3.4, 0],        [9.956, 5.322],  "ccw"],
    ["A", [-13.967, 15.679], 26.081, [9.956, 5.322], [11.707, 11.063], "ccw"]];
BODY_GUARD = [
    ["L", [11.707, 11.063], [10.464, 13.339]],
    ["L", [10.464, 13.339], [10.938, 15.117]],
    ["A", hub_c, guard_r, [10.938, 15.117], [25.903, 64.298], "cw"]];
BODY_CHIN = [
    ["L", [25.903, 64.298], [26.56, 66.764]],
    ["A", [50.716, 60.322], 25, [26.56, 66.764], [43.824, 84.354], "cw"]];
BODY_NOSE = [
    ["A", [43.281, 88.398], 4.055, [43.824, 84.354], [47.322, 88.122], "ccw"],
    ["A", [27.497, 87.414], 19.849, [47.322, 88.122], [46.199, 94.067], "ccw"]];
BODY_BACK = [
    ["L", [46.199, 94.067], T_corner],
    ["L", T_corner, [13.673, 89.213]],
    ["A", [20, 70.242], 20, [13.673, 89.213], [0, 70.242], "ccw"],
    ["L", [0, 70.242], [0, 0]]];
BODY_OUTLINE = concat(BODY_FOOT, BODY_GUARD, BODY_CHIN, BODY_NOSE, BODY_BACK, [["L", [0, 0], [3.4, 0]]]);
BACK_GROOVE_PATH = [
    ["A", [46.048, 38.585], 58.611, [33.582, 95.854], [21.261, 91.693], "ccw"],
    ["L", [21.261, 91.693], [11.494, 84.862]],
    ["A", [21.693, 70.146], 17.905, [11.494, 84.862], [3.788, 70.146], "ccw"],
    ["L", [3.788, 70.146], [3.788, 52.011]],
    ["A", [1.283, 52.018], 2.505, [3.788, 52.011], [2.216, 49.692], "cw"],
    ["A", [2.581, 47.09], 2.604, [2.216, 49.692], [0.14, 47.986], "ccw"]];
// floor plate that joins the hub to the body
PLATE_LOBE = [
    ["L", [11.855, 18.795], [36.7, 22.178]],
    ["A", hub_c, hub_r_out, [36.7, 22.178], [45.328, 41.881], "ccw"],
    ["L", [45.328, 41.881], [24.026, 64.439]],
    ["L", [24.026, 64.439], [25.903, 64.298]],
    ["A", hub_c, guard_r, [25.903, 64.298], [10.938, 15.117], "ccw"],
    ["L", [10.938, 15.117], [11.855, 18.795]]];

module body_outline_2d() { polygon(path_pts(BODY_OUTLINE)); }
module plate_2d() { union() { body_outline_2d(); polygon(path_pts(PLATE_LOBE)); } }

function _rot(v, a) = [v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a)];
// place children in a frame: local x along angle `a`, local y = world z, local z across
module frame_vertical(o, a) {
    u = [cos(a), sin(a)]; t = [-sin(a), cos(a)];
    multmatrix([[u[0], 0, t[0], o[0]], [u[1], 0, t[1], o[1]], [0, 1, 0, 0], [0, 0, 0, 1]]) children();
}

lug_top = body_h - 1.4;                     // lug top when the cap is seated
module hub_groove() {   // entry slot + helical run, cut into the inside of the tube
    rotate([0, 0, 0]) for (k = [0, 180]) rotate(k) {
        // straight entry from the top
        rotate(-lug_ang / 2 - 1) rotate_extrude(angle = lug_ang + 2, $fn = 120, convexity = 10)
            translate([hub_r_in - 0.5, lug_top - lug_h - groove_clear * 2]) square([0.5 + lug_dr + groove_clear, 10]);
        // helical run: ceiling goes from lug_top + clear down to lug_top - 0.05
        n = 10;
        for (i = [0 : n - 1]) hull() for (j = [i, i + 1])
            rotate(-lug_ang / 2 - 1 + (groove_run + 1.5 * lug_ang + 2) * j / n) let(zc = lug_top + groove_clear - groove_drop * j / n)
                translate([hub_r_in - 0.5, -0.01, zc - lug_h - groove_clear * 2]) cube([0.5 + lug_dr + groove_clear, 0.02, lug_h + groove_clear * 2]);
        hull() for (j = [0, 1]) rotate(-lug_ang / 2 - 1 + (groove_run + 1.5 * lug_ang + 2) * j)
            translate([hub_r_in - 0.5, -0.01, lug_top - groove_drop - lug_h - groove_clear * 2]) cube([0.5 + lug_dr + groove_clear, 0.02, 0.01]);
    }
}
module hub() {
    translate(hub_c) difference() {
        union() {
            translate([0, 0, plate_t - 0.01]) cylinder(r = hub_r_out, h = body_h - plate_t - hub_chamfer + 0.01);
            translate([0, 0, body_h - hub_chamfer - 0.001])
                cylinder(r1 = hub_r_out, r2 = hub_r_out - hub_chamfer, h = hub_chamfer + 0.001);
        }
        translate([0, 0, plate_t]) cylinder(r = hub_r_in, h = body_h);
        hub_groove();
    }
    // collar the bolt head sits on
    translate([hub_c[0], hub_c[1], plate_t - 0.01]) difference() {
        cylinder(r = hub_r_in + 0.01, h = collar_top - plate_t + 0.01);
        translate([0, 0, -1]) cylinder(r = shell_boss_r + boss_gap, h = 20);
    }
}
module knurl_2d(r, n, dd) polygon([for (i = [0 : 2 * n - 1]) let(a = 180 * i / n, rr = i % 2 ? r - dd : r) rr * [cos(a), sin(a)]]);
module hub_cap() {   // modelled in place (on top of the hub); print it face down
    translate([hub_c[0], hub_c[1], 0]) {
        difference() {
            union() {
                translate([0, 0, body_h]) linear_extrude(cap_t, convexity = 10) knurl_2d(cap_r, cap_knurl[0], cap_knurl[1]);
                translate([0, 0, lug_top - lug_h - 0.6]) cylinder(r = cap_plug_r, h = body_h - lug_top + lug_h + 0.61);
                for (k = [0, 180]) rotate(k + lug_ang / 2 + groove_run)   // locked position
                    rotate(-lug_ang / 2) rotate_extrude(angle = lug_ang, $fn = 120, convexity = 10)
                        translate([cap_plug_r - 0.5, lug_top - lug_h]) square([lug_dr + 0.5 + 0.2, lug_h]);
            }
            translate([0, 0, lug_top - lug_h - 1]) cylinder(r = cap_plug_r - 1.6, h = body_h - lug_top + lug_h);
            translate([0, 0, body_h + cap_t - lotus_depth]) linear_extrude(1, convexity = 10) lotus_icon_2d(lotus_w);
        }
    }
}
module cap_lotus() translate([hub_c[0], hub_c[1], body_h + cap_t - lotus_depth]) linear_extrude(lotus_depth, convexity = 10) lotus_icon_2d(lotus_w);

module keyhole_knob_2d(end_s, dir) {   // in (s, z): knob growing from the slot's closed end
    translate([end_s + dir * knob_off, (slot_z[0] + slot_z[1]) / 2]) circle(r = knob_r);
    translate([dir > 0 ? end_s - 0.01 : end_s - knob_off, (slot_z[0] + slot_z[1]) / 2 - knob_neck / 2])
        square([knob_off + 0.01, knob_neck]);
}

module head_slot_cut() {
    zc = (slot_z[0] + slot_z[1]) / 2;
    difference() {
        union() {
            frame_vertical(head_slot_o, head_slot_dir)   // local (x=s, y=z, z=t)
                linear_extrude(height = slot_w, convexity = 10) translate([0, slot_z[0]])
                    square([head_slot_len + 0.01, slot_z[1] - slot_z[0]]);
            // open mouth: the upper wall stops at 16.6, the lower one is chamfered
            intersection() {
                translate(head_slot_o) rotate([0, 0, head_slot_dir])
                    linear_extrude(height = body_h + 2, center = false, convexity = 10) translate([0, 0])
                        polygon([[16.6, slot_w], [30, slot_w], [30, -1.99], [18.61, -1.99], [16.84, 0], [16.6, 0]]);
                frame_vertical(head_slot_o, head_slot_dir) translate([0, 0, -3])
                    linear_extrude(height = 10, convexity = 10) polygon([[16.6, slot_z[0]], [18.975, 0.59], [30, 0.59],
                                                         [30, body_h - 0.59], [18.975, body_h - 0.59], [16.6, slot_z[1]]]);
            }
        }
        frame_vertical(head_slot_o, head_slot_dir) translate([0, 0, -0.5])
            linear_extrude(height = slot_w + 1, convexity = 10) keyhole_knob_2d(0, 1);
    }
    // the upper wall is cut back in a round notch so the blade's teeth show above the head
    frame_vertical(head_slot_o, head_slot_dir) translate([0, 0, slot_w - 0.01])
        linear_extrude(height = 5, convexity = 10) hull() {
            translate([head_notch_s, body_h / 2]) circle(r = head_notch_r);
            for (z = [1.62, body_h - 1.62]) for (sx = [17, 30]) translate([sx, z]) square(0.01);
        }
}

module foot_slot_cut() {
    zc = (slot_z[0] + slot_z[1]) / 2;
    difference() {
        translate([foot_slot_x[0], -1, slot_z[0]])
            cube([foot_slot_x[1] - foot_slot_x[0], foot_slot_end + 1, slot_z[1] - slot_z[0]]);
        // knob: local (x = y_world, y = z, z = x_world)
        multmatrix([[0, 0, 1, foot_slot_x[0] - 0.5], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
            linear_extrude(height = foot_slot_x[1] - foot_slot_x[0] + 1, convexity = 10) keyhole_knob_2d(foot_slot_end, -1);
    }
    // round cut-away under the foot (opens the slot, shapes the outer skin)
    translate([-1, foot_cut_c[0], foot_cut_c[1]]) rotate([0, 90, 0])
        cylinder(r = foot_cut_r, h = foot_slot_x[1] + 1, $fn = 180);
}

module ring_seat_cut() {
    u = [cos(ring_seat_dir), sin(ring_seat_dir)];
    multmatrix([[u[0], 0, u[1], ring_seat_c[0]], [u[1], 0, -u[0], ring_seat_c[1]], [0, 1, 0, 0], [0, 0, 0, 1]])
        translate([0, 0, ring_seat_w[0]]) linear_extrude(height = ring_seat_w[1] - ring_seat_w[0], convexity = 10)
            translate([-ring_seat_ax, body_h / 2]) difference() {
                circle(r = ring_seat_r[1], $fn = 240);
                circle(r = ring_seat_r[0], $fn = 240);
                // V ridge on the jaw that clicks into the notch inside the C ring
                polygon([[ring_seat_r[0] - 0.3, -1], [ring_seat_r[0] + ring_vridge, 0], [ring_seat_r[0] - 0.3, 1]]);
            }
}

function roundover_cutter(k, top) =
    let(t = [for (r = roundover) [r[0], r[1] * k]])
    top ? edge_cutter_top(t, body_h) : edge_cutter_bot(t);
// chin + nose round-over as one smooth loft; the nose fades it out, and on the
// small nose arc the inset is capped so the cutter never folds over itself
module chin_nose_roundover(top) {
    P = concat(BODY_CHIN, BODY_NOSE);
    kk = concat([[1, 1], [1, 1]], nose_fade);
    st = path_stations(P, 0.4);
    loft_rings([for (s = st)
        let(seg = P[s[2]], k = kk[s[2]][0] + (kk[s[2]][1] - kk[s[2]][0]) * s[3],
            cap = (seg[0] == "A" && seg[5] == "ccw") ? seg[2] - 0.3 : 99,
            t = [for (r = roundover) [r[0], min(cap, r[1] * k)]],
            prof = top ? edge_cutter_top(t, body_h, 2) : edge_cutter_bot(t, 2))
        [for (q = prof) [s[0][0] + s[1][0] * q[0], s[0][1] + s[1][1] * q[0], q[1]]]]);
}

module body_raw() {
    union() {
        linear_extrude(height = body_h, convexity = 10) body_outline_2d();
        linear_extrude(height = plate_t, convexity = 10) plate_2d();
        hub();
    }
}

module body() {
    difference() {
        body_raw();
        // rounded edges: back, top line and head end (both faces)
        sweep_path(BODY_BACK, edge_cutter_bot(fillet_table(edge_r)));
        sweep_path(BODY_BACK, edge_cutter_top(fillet_table(edge_r), body_h));
        // barrel round-over on the foot, chin and nose (the tape runs over the chin)
        for (top = [0, 1]) {
            sweep_seg(BODY_FOOT[0], roundover_cutter(1, top), 0.02);
            sweep_seg(BODY_FOOT[1], roundover_cutter(1, top), 10);   // runs on to meet the guard
            chin_nose_roundover(top);
        }
        // back groove; the S-curve where it runs out is kept local so it can't bite the wall above
        for (i = [0 : 3]) sweep_seg(BACK_GROOVE_PATH[i], groove_cutter(back_groove, back_groove_D), 0.02);
        intersection() {
            for (i = [4 : 5]) sweep_seg(BACK_GROOVE_PATH[i], groove_cutter(back_groove, back_groove_D), 0.02);
            translate([-5, 47, 0]) cube([12, BACK_GROOVE_PATH[3][2][1] - 47 + 0.01, body_h]);
        }
        // shell screws: pilot holes (the hub one runs up the boss)
        for (p = shell_screws) translate([p[0], p[1], -1]) cylinder(r = shell_boss_r + boss_gap, h = collar_top + 2);
        for (p = shell_pegs) translate([p[0], p[1], -1]) cylinder(d = peg_d + 2 * peg_clear, h = peg_h + 1.5, $fn = 32);
        head_slot_cut();
        foot_slot_cut();
        ring_seat_cut();

    }
}

module logo_inlay() { linear_extrude(height = logo_depth, convexity = 10) achyuta_logo_2d(logo_len, logo_labs_h); }

// ---------------------------------------------------------------------
//  SHELL (black) - spiral shell, glued to the body's z = 0 face
// ---------------------------------------------------------------------
shell_floor_t = 3;       // 3 mm so the countersunk M3 heads sit flush
shell_seat_t  = 2;        // ring plate that sits beside the body's floor plate
shell_h       = 24 + shell_floor_t;   // wall top level with the body top
shell_wall_t  = 1.5;
shell_edge_r  = 2;
// spiral: arcs that shrink by 5 mm each quarter turn
SPIRAL = [ // centre, radius, start angle, end angle (clockwise)
    [[25, 35.5], 35.5, 111.95, -90],
    [[25, 25],   25,   -90,   -180],
    [[20, 25],   20,   180,     90],
    [[20, 30],   15,    90,      0],   // from here on: engraved groove only
    [[25, 30],   10,     0,    -90],
    [[25, 25],    5,   -90,   -180],
    [[22.5, 25],  2.5, 180,     90]];
spiral_groove_w = 2.2;    // width of the V groove on the outer face
spiral_groove_d = 1.35;   // depth
shell_hub_c   = [26.969, 35.506];      // body hub centre in shell coordinates
// wall height around the big arc, [angle, z]; full height before -25 deg
shell_taper   = [[-90,26],[-25,26],[-20,25.93],[-15,25.71],[-10,25.32],[-5,24.71],[0,23.87],
                 [5,22.74],[10,21.29],[15,19.48],[20,17.23],[25,14.45],[30,11.07],[35,8.39],
                 [40,6.54],[45,5.3],[50,4.51],[55,4.1],[60,4.0]];
shell_wall_start = [[2.497, 14.109], [3.112, 16.445]];  // end face of the wall at the tail (outer, inner)
// the same end face as angles on the tail arc: [inner edge, outer edge]
shell_tail_a  = [for (k = [1, 0]) let(p = shell_wall_start[k] - SPIRAL[1][0]) atan2(p[1], p[0])];

function sp_seg(k) = ["A", SPIRAL[k][0], SPIRAL[k][1],
    SPIRAL[k][0] + SPIRAL[k][1] * [cos(SPIRAL[k][2]), sin(SPIRAL[k][2])],
    SPIRAL[k][0] + SPIRAL[k][1] * [cos(SPIRAL[k][3]), sin(SPIRAL[k][3])], "cw"];
SHELL_RIM = [sp_seg(0), sp_seg(1), sp_seg(2)];
module shell_floor_2d() {   // closed by a straight cut from the spiral back to the rim
    polygon(path_pts(concat(SHELL_RIM, [["L", SPIRAL[2][0] + [0, SPIRAL[2][1]], sp_seg(0)[3]]])));
}
module shell_seat_2d() {
    polygon(path_pts([
        ["L", [2.278, 19.347], [30.533, 23.421]],
        ["A", shell_hub_c, hub_r_out, [30.533, 23.421], [36.063, 44.226], "ccw"],
        ["L", [36.063, 44.226], [14.701, 66.504]],
        ["L", [14.701, 66.504], [15.587, 69.737]],
        ["A", SPIRAL[0][0], SPIRAL[0][1], [15.587, 69.737], [25, 0], "cw"],
        ["A", SPIRAL[1][0], SPIRAL[1][1], [25, 0], [1.512, 16.44], "cw"],
        ["L", [1.512, 16.44], [2.278, 19.347]]]));
}

module shell() {
    difference() {
        union() {
            for (p = shell_screws) translate([p[0] - shell_in_body[0], p[1] - shell_in_body[1], shell_floor_t - 0.01])
                cylinder(r = shell_boss_r, h = collar_top - 0.2 + 0.01);
            for (p = shell_pegs) translate([p[0] - shell_in_body[0], p[1] - shell_in_body[1], shell_floor_t - 0.01])
                cylinder(d = peg_d, h = peg_h + 0.01, $fn = 32);
            linear_extrude(height = shell_floor_t, convexity = 10) shell_floor_2d();
            translate([0, 0, shell_floor_t - 0.01]) linear_extrude(height = shell_seat_t + 0.01, convexity = 10) shell_seat_2d();
            // tail part of the wall (small arc), full height, ending at the slanted tail end face
            arc_wall(SPIRAL[1][0], SPIRAL[1][1] - shell_wall_t, SPIRAL[1][1], -90, shell_tail_a[1],
                     shell_floor_t, [[-200, shell_h], [0, shell_h]], a1_in = shell_tail_a[0]);
            // big arc: tapers down to the seat
            arc_wall(SPIRAL[0][0], SPIRAL[0][1] - shell_wall_t, SPIRAL[0][1], -90.2, 60,
                     shell_floor_t, shell_taper);
        }
        // threaded hole for the bolt (blind: the outside face stays solid)
        for (p = shell_screws) translate([p[0] - shell_in_body[0], p[1] - shell_in_body[1], shell_floor_t + bolt_tip_z + 0.8 - bolt_p]) {   // same thread phase as the bolt
            metric_thread(bolt_d + 2 * bolt_clear, bolt_p, collar_top - bolt_tip_z + 2);
            translate([0, 0, collar_top - bolt_tip_z + 0.5 - 0.8]) cylinder(r1 = bolt_d / 2 - 0.5, r2 = bolt_d / 2 + 1, h = 1.5);   // lead-in
        }
        // keep clear of the body (0.15 mm) where the seat and wall meet it
        translate([-shell_in_body[0], -shell_in_body[1], shell_floor_t - 0.01]) linear_extrude(body_h + 1, convexity = 10)
            difference() { offset(delta = 0.15) plate_2d(); translate(hub_c) circle(r = shell_boss_r + boss_gap); }
        // rounded outer edge of the floor
        for (s = SHELL_RIM) sweep_seg(["A", s[1], s[2], s[4], s[3], "ccw"], edge_cutter_bot(fillet_table(shell_edge_r)), 0);
        // engraved spiral (V groove) carrying the rim spiral on into the centre
        for (k = [3 : len(SPIRAL) - 1])
            sweep_seg(sp_seg(k), [[-spiral_groove_w / 2, -1], [spiral_groove_w / 2, -1],
                                  [spiral_groove_w / 2, 0], [0, spiral_groove_d], [-spiral_groove_w / 2, 0]], 0);
    }
}

// ---------------------------------------------------------------------
//  C RING (yellow) - the eyes: flexible C clip with an eye ring at each end
// ---------------------------------------------------------------------
ring_c        = [8.973, 26];
ring_mid_r    = 18.026;
ring_band_w   = 4;
ring_t        = 6;
ring_round    = 1.2;
eye_r         = 8;
eye_hole_r    = 4.5;
eye_angle     = 93.1;      // eyes sit on the band's centre circle at +/- this angle
ring_notch    = 1;         // V notch on the inside of the band (clicks on the jaw ridge)

module c_ring_2d() {
    difference() {
        union() {
            translate(ring_c) intersection() {
                difference() { circle(r = ring_mid_r + ring_band_w / 2, $fn = 240); circle(r = ring_mid_r - ring_band_w / 2, $fn = 240); }
                polygon([[0, 0], for (a = [-eye_angle : 5 : eye_angle]) 60 * [cos(a), sin(a)], 60 * [cos(eye_angle), sin(eye_angle)]]);
            }
            for (s = [-1, 1]) translate(ring_c + ring_mid_r * [cos(s * eye_angle), sin(s * eye_angle)]) circle(r = eye_r);
        }
        for (s = [-1, 1]) translate(ring_c + ring_mid_r * [cos(s * eye_angle), sin(s * eye_angle)]) circle(r = eye_hole_r);
        r0 = ring_mid_r - ring_band_w / 2;
        translate(ring_c) polygon([[r0 - 0.5, -ring_notch - 0.5], [r0 + ring_notch, 0], [r0 - 0.5, ring_notch + 0.5]]);
    }
}
module c_ring() { rounded_extrude(ring_t, ring_round) c_ring_2d(); }

// ---------------------------------------------------------------------
//  CUTTERS (black) - two alternative 2 mm blades, same keyhole mount
// ---------------------------------------------------------------------
cut_t         = 2;
cut_land      = 0.2;       // flat land under the bevel
cut_bevel     = 1.0;       // how far the cutting edge is pulled in at the top
cut_h         = 20;        // blade height
cut_slit_y    = [[5.5, 6.8], [13.2, 14.5]];   // flex slits beside the keyhole
cut_slit_len  = 5.1;
cut_key_neck  = 3.314;     // keyhole entry width (snaps over the 2 mm knob neck)
cut_key_r     = 2.1;
cut_key_off   = 3.0;       // keyhole centre from the back edge
cut_groove    = [1.5, 15, 1.0];   // grip groove on the underside: width, length, depth

function serrated_pts(len = 19, teeth = 5, pitch = 4, depth = 3) = concat(
    [[depth, 0], [len, 0], [len, cut_h], [depth, cut_h]],
    [for (i = [teeth - 1 : -1 : 0]) each [[0, pitch * i + pitch / 2], if (i > 0) [depth, pitch * i]]]);
function pointed_pts(len = 23) = [[4, 0], [len, 0], [len, cut_h], [4, cut_h], [2.5, 11.5], [0, 10], [2.5, 8.5]];

module cutter(P, nfixed, len, groove_x) {
    d = [for (i = [0 : len(P) - 1]) i < nfixed ? 0 : cut_bevel];
    difference() {
        union() {
            linear_extrude(height = cut_land + 0.01, convexity = 10) polygon(P);
            bevel_band(P, d, cut_land, cut_t);
        }
        translate([len - cut_key_off, cut_h / 2, -1]) cylinder(r = cut_key_r, h = cut_t + 2);
        translate([len - cut_key_off, cut_h / 2 - cut_key_neck / 2, -1]) cube([cut_key_off + 1, cut_key_neck, cut_t + 2]);
        for (y = cut_slit_y) translate([len - cut_slit_len, y[0], -1]) cube([cut_slit_len + 1, y[1] - y[0], cut_t + 2]);
        translate([groove_x, (cut_h - cut_groove[1]) / 2, -1]) cube([cut_groove[0], cut_groove[1], cut_groove[2] + 1]);
    }
}
// edge offsets: edges 0 (bottom), 1 (back), 2 (top) stay; the rest are the cutting edge
module cutter_serrated() { cutter(serrated_pts(), 3, 19, 4); }
// fine-tooth blade (v2): small sharp 60 deg V teeth, single bevel on the top face that runs
// right out to the tooth tips, so the edge is thin where it meets the tape.
fine_pitch    = 1.6;       // tooth pitch
fine_depth    = 1.39;      // tooth depth (60 deg V)
fine_bevel_w  = 4.5;       // bevel width from the tips back into the blade
fine_tip_t    = 0.4;       // blade thickness at the tips (one 0.4 mm line)
function fine_pts(len = 19) = let(n = floor(cut_h / fine_pitch), y0 = (cut_h - n * fine_pitch) / 2) concat(
    [[fine_depth, 0], [len, 0], [len, cut_h], [fine_depth, cut_h]],
    [for (i = [n - 1 : -1 : 0]) each [[fine_depth, y0 + (i + 1) * fine_pitch], [0, y0 + (i + 0.5) * fine_pitch]]],
    [[fine_depth, y0]]);
module cutter_fine(len = 19, groove_x = 6) {
    difference() {
        intersection() {
            linear_extrude(height = cut_t, convexity = 10) polygon(fine_pts(len));
            // bevel wedge: tip_t thick at x = 0, full thickness from x = bevel_w on
            rotate([90, 0, 0]) translate([0, 0, -cut_h - 1]) linear_extrude(cut_h + 2, convexity = 4)
                polygon([[-1, 0], [len + 1, 0], [len + 1, cut_t], [fine_bevel_w, cut_t], [0, fine_tip_t], [-1, fine_tip_t]]);
        }
        translate([len - cut_key_off, cut_h / 2, -1]) cylinder(r = cut_key_r, h = cut_t + 2);
        translate([len - cut_key_off, cut_h / 2 - cut_key_neck / 2, -1]) cube([cut_key_off + 1, cut_key_neck, cut_t + 2]);
        for (y = cut_slit_y) translate([len - cut_slit_len, y[0], -1]) cube([cut_slit_len + 1, y[1] - y[0], cut_t + 2]);
        translate([groove_x, (cut_h - cut_groove[1]) / 2, -1]) cube([cut_groove[0], cut_groove[1], cut_groove[2] + 1]);
    }
}
module cutter_pointed()  { cutter(pointed_pts(), 3, 23, 8); }

// ---------------------------------------------------------------------
//  ASSEMBLY / PART SELECTOR
// ---------------------------------------------------------------------
module bolt() {   // in place: head on the collar, thread down into the shell post. Print head down.
    for (p = shell_screws) translate([p[0], p[1], 0]) difference() {
        union() {
            translate([0, 0, collar_top]) cylinder(d = bolt_head[0], h = bolt_head[1]);
            translate([0, 0, bolt_tip_z + 0.8]) metric_thread(bolt_d - 2 * bolt_clear, bolt_p, collar_top - bolt_tip_z - 0.8 + 0.01);
            translate([0, 0, bolt_tip_z]) cylinder(r1 = bolt_d / 2 - bolt_clear - 1.0, r2 = bolt_d / 2 - bolt_clear - 0.5413 * bolt_p, h = 0.81);   // chamfered tip
        }
        translate([-bolt_slot[0] / 2, -bolt_slot[1] / 2, collar_top + bolt_head[1] - bolt_slot[2]]) cube([bolt_slot[0], bolt_slot[1], 5]);
    }
}
module half() render(convexity = 10) intersection() { children(); translate([-50, hub_c[1], -50]) cube([200, 100, 120]); }
shell_in_body = [8.031, -0.843, -shell_floor_t];   // shell origin in body coordinates (no rotation)

if (PART == "body") body();
else if (PART == "logo_inlay") logo_inlay();
else if (PART == "shell") shell();
else if (PART == "c_ring") c_ring();
else if (PART == "cutter_serrated") cutter_serrated();
else if (PART == "cutter_pointed") cutter_pointed();
else if (PART == "cutter_fine") cutter_fine();
else if (PART == "blades_compare") { color("#141414") cutter_serrated(); translate([0, 26, 0]) color("#141414") cutter_fine(); }
else if (PART == "hub_cap") hub_cap();
else if (PART == "bolt") bolt();
else if (PART == "cap_lotus") cap_lotus();
else if (PART == "shell_view") { color("#141414") translate(shell_in_body) shell(); color("#3a3a3a") bolt(); }
else if (PART == "section") {   // cut through the hub centre to show how the parts join
    color("#F2C200") half() body();
    color("#141414") half() translate(shell_in_body) shell();
    color("#141414") half() hub_cap();
    color("#c8e0f0") half() translate([hub_c[0], hub_c[1], plate_t + 1]) difference() { cylinder(d = 52, h = 19); translate([0, 0, -1]) cylinder(d = 25.4, h = 21); }
    color("#555555") half() bolt();
}
else if (PART == "hub_detail") {   // close-up: hub with its lock grooves, and the cap above it
    color("#F2C200") intersection() { body(); translate([hub_c[0], hub_c[1], -1]) cylinder(r = 16, h = 40); }
    color("#141414") translate([0, 0, 14]) hub_cap();
}
else if (PART == "assembly" || PART == "exploded") {
    ex = PART == "exploded" ? 1 : 0;
    color("#141414") translate([0, 0, ex * 40]) hub_cap();
    color("#F2C200") translate([0, 0, ex * 40]) cap_lotus();
    if (ex == 0) color("#c8e0f0", 0.55) translate([hub_c[0], hub_c[1], plate_t + 1]) difference() { cylinder(d = 52, h = 19); translate([0, 0, -1]) cylinder(d = 25.4, h = 21); }
    color("#3a3a3a") translate([0, 0, ex * 22]) bolt();
    color("#F2C200") body();
    color("#141414") translate(shell_in_body - [0, 0, ex * 18]) shell();
}
else if (PART == "all") {
    color("#F2C200") body();
    color("#141414") translate([60, 0, 0]) shell();
    color("#F2C200") translate([125, 0, 0]) c_ring();
    color("#141414") translate([125, 60, 0]) cutter_serrated();
    color("#141414") translate([125, 85, 0]) cutter_pointed();
}
