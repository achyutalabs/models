import sys, json, subprocess
from build_swoop import MODELS, profile, W
model = sys.argv[1]; view = sys.argv[2]; out = sys.argv[3]
t, lw, ld, kg = MODELS[model]
_, lap = profile('universal')
C0, u, n, tu, pad = lap
TT = tu + 2*pad + 0.6
zoff = -TT/2 + pad + t/2
open_ = 112
scad = f"""
$fn=48;
color([0.55,0.80,0.93]) rotate([90,0,0]) import("swoop_universal.stl");
multmatrix([[{u[0]},0,{n[0]},{C0[0]}],[0,1,0,{-W/2}],[{u[1]},0,{n[1]},{C0[1]}],[0,0,0,1]]) translate([0,0,{zoff}]) {{
  // laptop base (local x along laptop toward back, z = normal)
  color([0.60,0.61,0.64]) hull() for (a=[3,{ld-3}], b=[-{t/2-3},{t/2-3}]) translate([a,0,b]) rotate([90,0,0]) cylinder(r=3,h={lw},center=true);
  color([0.12,0.12,0.13]) translate([{ld*0.42},-{lw/2-24},{t/2}]) cube([{ld*0.42},{lw-48},0.3]);
  color([0.75,0.76,0.78]) translate([{ld*0.06},-{min(160,lw*0.45)/2},{t/2}]) cube([{ld*0.33},{min(160,lw*0.45)},0.3]);
  translate([{ld-t/2},0,{t/2}]) rotate([0,-(180-{open_}),0]) translate([0,-{lw/2},0]) {{
    color([0.60,0.61,0.64]) cube([{ld-4},{lw},5]);
    color([0.05,0.05,0.06]) translate([6,8,-0.2]) cube([{ld-16},{lw-16},0.3]);
  }}
}}
"""
open('_m.scad','w').write(scad)
cams = {'side': '--camera=0,0,0,90,0,0,0 --projection=o', 'hero': '--camera=0,0,0,62,0,58,0', 'back': '--camera=0,0,0,60,0,235,0'}
subprocess.run(f'xvfb-run -a openscad -o {out} --imgsize=1400,1100 {cams[view]} --viewall --autocenter --colorscheme=Tomorrow _m.scad', shell=True, capture_output=True)
