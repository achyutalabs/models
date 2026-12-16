include <macbook_stand.scad>
part="none";
open = 135;   // lid opening angle
lw=304; ld=215; lt=11.3; lidT=4.5; lidH=206;
module laptop() {
  // base: front edge at slot floor, bottom face on backrest
  translate([bx(slotZ)+0.6, W/2 - lw/2, slotZ]) rotate([0,-(90-lean),0]) {
    color([0.75,0.76,0.78]) translate([0,0,0]) cube([lt, lw, ld]);
    color([0.15,0.15,0.16]) translate([lt-0.1, 20, 30]) cube([0.4, lw-40, 110]);   // keyboard
    // lid hinged at top-front edge
    translate([lt, 0, ld]) rotate([0, (180-open), 0]) {
      color([0.75,0.76,0.78]) translate([-lidT,0,0]) cube([lidT, lw, lidH]);
    }
  }
}
color([0.98,0.80,0.86]) body();
color([0.12,0.12,0.12]) { pad_back(); pad_slot(); }
if (show_laptop) laptop();
show_laptop = true;
