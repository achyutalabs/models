// snail_lib.scad - geometry helpers shared by the snail dispenser parts.
// Works in OpenSCAD 2021.01 and newer.

// ---------- 2D path segments ----------
// A path is a list of segments that follow each other:
//   ["L", p0, p1]                 straight line
//   ["A", c, r, p0, p1, dir]      arc around centre c, radius r, from p0 to p1,
//                                 dir = "ccw" or "cw"
// Outlines are written counter-clockwise, so ccw arcs are convex corners
// (outside = away from the centre) and cw arcs are concave.

function _ang(c, p) = atan2(p[1] - c[1], p[0] - c[0]);
function arc_angles(s) =
    let(a0 = _ang(s[1], s[3]), a1r = _ang(s[1], s[4]),
        a1 = s[5] == "ccw" ? (a1r < a0 ? a1r + 360 : a1r)
                           : (a1r > a0 ? a1r - 360 : a1r))
    [a0, a1];
function seg_steps(s, chord = 0.4) =
    let(aa = arc_angles(s))
    max(3, ceil(abs(aa[1] - aa[0]) * PI / 180 * s[2] / chord));
// points of one segment, without its last point
function seg_pts(s) =
    s[0] == "L" ? [s[1]] :
    let(aa = arc_angles(s), n = seg_steps(s))
    [for (i = [0 : n - 1]) let(a = aa[0] + (aa[1] - aa[0]) * i / n)
        s[1] + s[2] * [cos(a), sin(a)]];
function path_pts(segs) = [for (s = segs) each seg_pts(s)];

// ---------- sweeps (a 2D profile dragged along one segment) ----------
// prof: polygon in (n, z); n = distance OUTWARD from the segment (out of the
// solid), z = height. Used both for cutters (fillets, grooves) and adders.

// ---------- polyhedron helpers: always emit outward-facing (clockwise-from-outside) faces ----------
function _fan_vol(P, f) = sum_list([for (k = [1 : len(f) - 2]) P[f[0]] * cross(P[f[k]], P[f[k + 1]])]);
function sum_list(v, i = 0, acc = 0) = i >= len(v) ? acc : sum_list(v, i + 1, acc + v[i]);
function _signed_vol(P, F) = sum_list([for (f = F) _fan_vol(P, f)]) / 6;
// OpenSCAD wants faces clockwise seen from outside, which gives a negative signed volume here
function oriented_faces(P, F) = _signed_vol(P, F) < 0 ? F : [for (f = F) [for (i = [len(f) - 1 : -1 : 0]) f[i]]];
module solid_polyhedron(P, F, cv = 10) polyhedron(points = P, faces = oriented_faces(P, F), convexity = cv);

module sweep_seg(s, prof, ext = 0) {
    if (s[0] == "L") {
        d = s[2] - s[1]; L = norm(d); a = d / L; nrm = [a[1], -a[0]];
        q = s[1] - a * ext;
        multmatrix([[nrm[0], 0, a[0], q[0]],
                    [nrm[1], 0, a[1], q[1]],
                    [0,      1, 0,    0   ],
                    [0,      0, 0,    1   ]])
            linear_extrude(height = L + 2 * ext, convexity = 10) polygon(prof);
    } else {
        aa = arc_angles(s); sg = s[5] == "ccw" ? 1 : -1;
        lo = min(aa[0], aa[1]) - ext; hi = max(aa[0], aa[1]) + ext;
        translate(s[1]) rotate([0, 0, lo])
            rotate_extrude(angle = hi - lo, convexity = 10,
                           $fn = max(48, ceil(2 * PI * (s[2] + 6) / 0.5)))
                polygon([for (p = prof) [max(0.001, s[2] + sg * p[0]), p[1]]]);
    }
}
module sweep_path(segs, prof, ext = 0.02) { for (s = segs) sweep_seg(s, prof, ext); }

// ---------- edge profiles ----------
// table rows [z, inset]: how far the wall is pulled in at height z above a face.
function fillet_table(r, n = 12) =
    [for (i = [0 : n]) let(z = r * i / n) [z, r - sqrt(max(0, r * r - (r - z) * (r - z)))]];
// cutter for the bottom face (z = 0) from an inset table
function edge_cutter_bot(t, W = 6) =
    concat([for (p = t) [-p[1], p[0]]], [[W, t[len(t) - 1][0]], [W, -1], [-t[0][1], -1]]);
// same cutter for a top face at height H
function edge_cutter_top(t, H, W = 6) = [for (p = edge_cutter_bot(t, W)) [p[0], H - p[1]]];
// groove cutter: table rows [z, depth below the face]; D = depth of the floor
// line that the path follows (the path is the groove bottom).
function groove_cutter(t, D, W = 8) =
    concat([for (p = t) [D - p[1], p[0]]], [[W, t[len(t) - 1][0]], [W, t[0][0]]]);

// ---------- miter offset (for bevels) ----------
// offsets every edge i of a CCW polygon inward by d[i] (0 = edge stays put)
function _line_isect(p1, d1, p2, d2) =
    let(den = d1[0] * d2[1] - d1[1] * d2[0],
        t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den)
    p1 + t * d1;
function inset_poly(P, d) =
    let(n = len(P))
    [for (i = [0 : n - 1])
        let(a = P[(i - 1 + n) % n], b = P[i], c = P[(i + 1) % n],
            u1 = (b - a) / norm(b - a), u2 = (c - b) / norm(c - b),
            n1 = [-u1[1], u1[0]], n2 = [-u2[1], u2[0]],
            dd1 = d[(i - 1 + n) % n], dd2 = d[i])
        abs(u1[0] * u2[1] - u1[1] * u2[0]) < 1e-9 ? b + n2 * dd2
            : _line_isect(a + n1 * dd1, u1, b + n2 * dd2, u2)];
// prism from polygon P at z0 to the inset polygon at z1 (one bevel band)
module bevel_band(P, d, z0, z1) {
    Q = inset_poly(P, d); n = len(P);
    solid_polyhedron(
        concat([for (p = P) [p[0], p[1], z0]], [for (q = Q) [q[0], q[1], z1]]),
        concat([[for (i = [n - 1 : -1 : 0]) i]], [[for (i = [0 : n - 1]) n + i]],
               [for (i = [0 : n - 1]) [i, (i + 1) % n, n + (i + 1) % n, n + i]]));
}

// ---------- extrude a 2D shape with rounded top and bottom edges ----------
// Stair-step approximation: each step is thinner than a 0.16 mm print layer
// is worth worrying about at step = 0.2.
module rounded_extrude(h, r, step = 0.2) {
    n = max(1, ceil(r / step));
    t = fillet_table(r, n);
    for (i = [0 : n - 1]) {
        translate([0, 0, t[i][0]]) linear_extrude(t[i + 1][0] - t[i][0] + 0.001, convexity = 10)
            offset(delta = -(t[i][1] + t[i + 1][1]) / 2) children();
        translate([0, 0, h - t[i + 1][0] - 0.001]) linear_extrude(t[i + 1][0] - t[i][0] + 0.001, convexity = 10)
            offset(delta = -(t[i][1] + t[i + 1][1]) / 2) children();
    }
    translate([0, 0, r]) linear_extrude(h - 2 * r, convexity = 10) children();
}

// polyhedron band on an arc whose height follows a lookup table [[angle, z]]
module arc_wall(c, r_in, r_out, a0, a1, z0, htab, step = 1, a1_in = undef) {
    // a1_in lets the inner edge end at another angle (slanted end face)
    b1 = is_undef(a1_in) ? a1 : a1_in;
    n = max(2, ceil(max(abs(a1 - a0), abs(b1 - a0)) / step));
    A = [for (i = [0 : n]) a0 + (a1 - a0) * i / n];
    B = [for (i = [0 : n]) a0 + (b1 - a0) * i / n];
    P = concat(
        [for (a = B) [c[0] + r_in * cos(a),  c[1] + r_in * sin(a),  z0]],
        [for (a = A) [c[0] + r_out * cos(a), c[1] + r_out * sin(a), z0]],
        [for (a = A) [c[0] + r_out * cos(a), c[1] + r_out * sin(a), lookup(a, htab)]],
        [for (a = B) [c[0] + r_in * cos(a),  c[1] + r_in * sin(a),  lookup(a, htab)]]);
    m = n + 1;
    // ring k = 0 inner-bottom, 1 outer-bottom, 2 outer-top, 3 inner-top
    F = concat(
        [for (i = [0 : n - 1]) for (k = [0 : 3])
            let(k2 = (k + 1) % 4) [k * m + i, k2 * m + i, k2 * m + i + 1, k * m + i + 1]],
        [[0, 3 * m, 2 * m, m]],
        [[n, m + n, 2 * m + n, 3 * m + n]]);
    solid_polyhedron(P, F);
}

// loft a profile along an arc while scaling its inset (smooth fade).
// profF(k) must return a polygon in (n, z) with the same number of points for every k.
// Implemented as a polyhedron so the fade has no steps.
function _arc_station(c, R, sg, a, prof) =
    [for (p = prof) let(r = max(0.001, R + sg * p[0])) [c[0] + r * cos(a), c[1] + r * sin(a), p[1]]];
module loft_arc(c, R, sg, a0, a1, profs) {
    n = len(profs) - 1; m = len(profs[0]);
    P = [for (i = [0 : n]) each _arc_station(c, R, sg, a0 + (a1 - a0) * i / n, profs[i])];
    F = concat(
        [[for (j = [0 : m - 1]) j]],
        [[for (j = [m - 1 : -1 : 0]) n * m + j]],
        [for (i = [0 : n - 1]) for (j = [0 : m - 1])
            [i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m]]);
    solid_polyhedron(P, F);
}

// stations along a path: [[point, outward normal, segment index, fraction along segment], ...]
function _seg_len(s) = s[0] == "L" ? norm(s[2] - s[1]) : let(aa = arc_angles(s)) abs(aa[1] - aa[0]) * PI / 180 * s[2];
function _seg_station(s, f) =
    s[0] == "L" ? let(d = (s[2] - s[1]) / norm(s[2] - s[1])) [s[1] + (s[2] - s[1]) * f, [d[1], -d[0]]]
    : let(aa = arc_angles(s), a = aa[0] + (aa[1] - aa[0]) * f, sg = s[5] == "ccw" ? 1 : -1)
      [s[1] + s[2] * [cos(a), sin(a)], sg * [cos(a), sin(a)]];
function path_stations(segs, step = 0.5) =
    [for (i = [0 : len(segs) - 1])
        let(n = max(2, ceil(_seg_len(segs[i]) / step)))
        for (j = [i == 0 ? 0 : 1 : n]) concat(_seg_station(segs[i], j / n), [i, j / n])];
// loft: rings[i] is a list of 3D points (same count for every ring)
module loft_rings(rings) {
    n = len(rings) - 1; m = len(rings[0]);
    P = [for (r = rings) each r];
    F = concat(
        [[for (j = [0 : m - 1]) j]],
        [[for (j = [m - 1 : -1 : 0]) n * m + j]],
        [for (i = [0 : n - 1]) for (j = [0 : m - 1])
            [i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m]]);
    solid_polyhedron(P, F);
}

// ---------- metric-style thread (printed bolts and nuts) ----------
// Solid whose surface is r(theta, z): a 60 deg thread, crest p/8, root p/4.
// For a nut, subtract metric_thread(d + clearance, ...) from the part.
function _thr_r(u, p, rmin, rmaj) =
    u < p / 8 ? rmaj
  : u < 7 * p / 16 ? rmaj - (rmaj - rmin) * (u - p / 8) / (5 * p / 16)
  : u < 11 * p / 16 ? rmin
  : rmin + (rmaj - rmin) * (u - 11 * p / 16) / (5 * p / 16);
module metric_thread(d, p, L, n = 72, zstep = undef) {
    dz = is_undef(zstep) ? p / 16 : zstep;
    m = max(2, ceil(L / dz));
    rmaj = d / 2; rmin = d / 2 - 0.5413 * p;
    P = [for (k = [0 : m]) for (j = [0 : n - 1])
            let(z = L * k / m, th = 360 * j / n, u = (z - p * th / 360) - p * floor((z - p * th / 360) / p),
                r = _thr_r(u, p, rmin, rmaj))
            [r * cos(th), r * sin(th), z]];
    F = concat(
        [[for (j = [0 : n - 1]) j]],
        [[for (j = [n - 1 : -1 : 0]) m * n + j]],
        [for (k = [0 : m - 1]) for (j = [0 : n - 1]) each [
            [k * n + j, (k + 1) * n + j, (k + 1) * n + (j + 1) % n],
            [k * n + j, (k + 1) * n + (j + 1) % n, k * n + (j + 1) % n]]]);
    solid_polyhedron(P, F);
}
