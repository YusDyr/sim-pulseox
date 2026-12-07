// sim-pulseox: training fingertip pulse oximeter (simulator), enclosure v0.3
// OpenSCAD, units mm.
// Python port with collision check and preview renders: model.py (keep in sync).
// Axes: X along the finger (0 = finger entry, L = hinge end), Y across, Z up.
// "Top frame": Z = 0 is the underside of the top cover / top plate.
//
// Export one part at a time:
//   openscad -D 'part="top_cover"' -o top_cover.stl enclosure.scad
// Parts: assembly | top_cover | top_plate | bottom_shell | button_cap | pad_top | pad_bottom
// Variants (same names as VARIANTS in model.py): pick the board and the display, e.g.
//   openscad -D 'board="xiao"' -D 'display="tft"' -D 'part="top_cover"' -o top_cover.stl enclosure.scad

part        = "assembly";
board       = "supermini";  // supermini | xiao
display     = "oled";       // oled | tft
show_parts  = true;   // ghost components in the assembly view
open_angle  = 0;      // assembly view: opening angle, 0..30 deg

$fn = 48;
eps = 0.01;

// ---------------------------------------------------------------- shell
L      = 64;    // length
W      = 36;    // width
R      = 6;     // corner radius (plan view)
wall   = 1.6;
top_t  = 1.6;   // top skin above the display
plate_t= 1.6;   // top plate (finger-chamber ceiling)
Ht     = 16;    // top cover height
Hb     = 13;    // bottom shell height
gap    = 1.0;   // closed gap between halves
clr    = 0.2;   // fit clearance
inner_y = W/2 - wall;

// ---------------------------------------------------------------- hinge
hx        = 57;                 // hinge axis X
hz_plate  = -3.5;               // axis Z in top frame
hz        = Hb + gap + hz_plate;// axis Z in bottom frame (10.5)
max_open  = 30;                 // design opening angle, deg
pin_d     = 2.0;                // steel rod, 35 mm long
knuckle_w = 14;
knuckle_r = 3;
spring_slot = 5;                // room for the torsion-spring coil
ear_t     = 3;
ear_r     = 2.75;               // < |hz_plate| so the plate clears ears at any angle
ear_clr   = 0.3;

// ---------------------------------------------------------------- finger chamber
groove_r    = 11.5;
groove_z    = 13.7;             // groove axis Z, bottom frame
groove_end  = 52;               // finger stop wall from here...
cavity_x    = 53.5;             // ...to here, then the hinge cavity
pad_t       = 1.5;              // bottom TPU pad
top_pad_t   = 3.0;              // top TPU pad
top_pad_groove = 2.5;

// ---------------------------------------------------------------- components
// MEASURE your parts and update these before printing.
oled = display == "oled";
// OLED: 0.96" SSD1306 SPI module (typical listing), headers removed; panel and active area from UG-2864HSWEG01
// TFT:  0.96" IPS ST7735S 80x160 module (lcdwiki MSP0961: PCB 30x24.04, active 21.70x10.80)
disp_pcb    = oled ? [27.3, 27.8, 1.2]   : [30, 24.04, 1.6];
disp_panel  = oled ? [26.7, 19.26, 1.45] : [24, 13.5, 1.5];
disp_active = oled ? [21.744, 10.864]    : [21.7, 10.8];
disp_c      = [30, 0];          // centre of the visible area
win_t       = 0.8;              // clear acrylic/PET window

batt        = [30, 20, 5];      // LiPo 502030 (~250 mAh); 602030 also fits
batt_pos    = [7.5, -15.5];     // min corner (x, y)

sm = board == "supermini";
// SuperMini nRF52840 (nice!nano v2 clone): over the LiPo and the MAX30102, mid-mount USB-C to the hinge end (+X).
// XIAO (nRF52840 / Plus / ESP32-S3 Plus, 21x17.8): rotated, top-mount USB-C to the right wall (+Y).
mcu         = sm ? [33.0, 18.0, 1.0] : [17.8, 21, 1.0];
mcu_pos     = sm ? [28.6, -9.0]      : [38, -4.9];
mcu_z       = sm ? 6.8 : 5.2;       // PCB underside, top frame
usb_w = 9.5; usb_h = 3.8;
usb_zc      = sm ? mcu_z + mcu.z/2 : mcu_z + mcu.z + 1.6;

max_pcb     = [13, 14, 1.0];    // MAX30102 breakout, mounted sensor-down
max_c       = [44.5, 0];
max_win     = [8, 6];

buz_d = 9; buz_h = 5.5; buz_c = [20, 11.8];   // passive magnetic buzzer 9x5.5

btn_c       = [9.5, 0];
btn_tact_h  = 4.3;              // 6x6x4.3 tact switch
cap_flange_h= 0.8;
btn_shelf_z = Ht - top_t - cap_flange_h - btn_tact_h;  // perfboard top (9.3)

sw_x        = 12;               // MSK-12C02 slide switch on the +Y wall

boss_pos    = [[4.5, 13], [4.5, -13], [59, 12], [59, -12]];
boss_d = 5; screw_pilot = 1.7; screw_clear = 2.3;   // M2x6 countersunk self-tapping

// ================================================================ helpers
module rbox(l, w, h, r) {           // x 0..l, y centred, z 0..h
    hull() for (x = [r, l - r], y = [-w/2 + r, w/2 - r])
        translate([x, y, 0]) cylinder(r = r, h = h);
}
module ycyl(d, h, center = true) {  // cylinder along Y
    translate([0, center ? -h/2 : 0, 0]) rotate([-90, 0, 0]) cylinder(d = d, h = h);
}

// ================================================================ top cover
module top_walls() {
    difference() {
        rbox(L, W, Ht, R);
        translate([wall, 0, -eps]) rbox(L - 2*wall, W - 2*wall, Ht - top_t + eps, R - wall);
        // relief behind the hinge so the cover walls clear the bottom walls at max_open
        c = (Hb - hz) / cos(max_open);
        translate([hx, -W, hz - (Hb + gap) + c])   // in top frame
            rotate([0, -max_open, 0]) translate([0, 0, -50]) cube([40, 2*W, 50]);
    }
}

module top_cover() {
    difference() {
        union() {
            top_walls();
            for (p = boss_pos) translate([p.x, p.y, plate_t])
                cylinder(d = boss_d, h = Ht - top_t - plate_t + eps);
            // rails for the button perfboard (grow from the top skin, print-friendly)
            for (y0 = [4, -5.2]) translate([wall - eps, y0, btn_shelf_z])
                cube([14 - wall, 1.2, Ht - top_t - btn_shelf_z + eps]);
        }
        // screw pilots
        for (p = boss_pos) translate([p.x, p.y, plate_t - eps])
            cylinder(d = screw_pilot, h = Ht - top_t - plate_t - 0.6);
        // display aperture and window recess
        aw = disp_active + [0.6, 0.6];
        translate([disp_c.x - aw.x/2, disp_c.y - aw.y/2, Ht - top_t - eps])
            cube([aw.x, aw.y, top_t + 2*eps]);
        rw = disp_active + [4, 4];
        translate([disp_c.x - rw.x/2, disp_c.y - rw.y/2, Ht - win_t])
            cube([rw.x, rw.y, win_t + eps]);
        // button
        translate([btn_c.x, btn_c.y, Ht - top_t - eps]) cylinder(d = 5.4, h = top_t + 2*eps);
        // USB-C (SuperMini: end wall behind the hinge; XIAO: right wall), plus an outer recess for the plug overmould
        if (sm) {
            uy = mcu_pos.y + mcu.y/2;
            translate([L - wall - eps, uy - usb_w/2, usb_zc - usb_h/2]) cube([wall + 2*eps, usb_w, usb_h]);
            translate([L - 1.0, uy - 6.25, usb_zc - 3.5]) cube([1.0 + eps, 12.5, 7]);
        } else {
            ux = mcu_pos.x + mcu.x/2;
            translate([ux - usb_w/2, inner_y - eps, usb_zc - usb_h/2]) cube([usb_w, wall + 2*eps, usb_h]);
            translate([ux - 6.25, W/2 - 1.0, usb_zc - 3.5]) cube([12.5, 1.0 + eps, 7]);
        }
        // slide-switch actuator slot
        translate([sw_x - 2, inner_y - eps, plate_t]) cube([4, wall + 2*eps, 2]);
        // buzzer sound holes (+Y wall, next to the buzzer)
        for (dx = [-2.5, 0, 2.5]) translate([buz_c.x + dx, inner_y - eps, plate_t + buz_h/2])
            ycyl(1.5, wall + 2*eps, center = false);
        // grip ribs on the press area behind the hinge
        for (i = [0 : 3]) translate([hx + 0.5 + i*1.8, -W/2, Ht - 0.4]) cube([0.9, W, 1]);
    }
}

// ================================================================ top plate
module knuckle() {
    difference() {
        hull() {
            translate([hx - knuckle_r, -knuckle_w/2, -eps]) cube([2*knuckle_r, knuckle_w, 0.5]);
            translate([hx, 0, hz_plate]) ycyl(2*knuckle_r, knuckle_w);
        }
        translate([hx, 0, hz_plate]) ycyl(pin_d + 0.3, knuckle_w + 2*eps);
        translate([hx - knuckle_r - eps, -spring_slot/2, hz_plate - knuckle_r - eps])
            cube([2*knuckle_r + 2*eps, spring_slot, knuckle_r - hz_plate + eps]);
    }
}

module top_plate() {
    difference() {
        union() {
            translate([wall + clr, 0, 0])
                rbox(L - 2*(wall + clr), W - 2*(wall + clr), plate_t, R - wall - clr);
            knuckle();
        }
        for (p = boss_pos) translate([p.x, p.y, -eps]) {
            cylinder(d = screw_clear, h = plate_t + 2*eps);
            cylinder(d1 = 4.0, d2 = screw_clear, h = 1.2);   // countersink
        }
        translate([max_c.x - max_win.x/2, max_c.y - max_win.y/2, -eps])
            cube([max_win.x, max_win.y, plate_t + 2*eps]);
        translate([max_c.x - (max_pcb.x + 0.4)/2, max_c.y - (max_pcb.y + 0.4)/2, plate_t - 0.6])
            cube([max_pcb.x + 0.4, max_pcb.y + 0.4, 1]);
    }
}

// TPU, glued under the plate; groove cradles the top of the finger
module pad_top() {
    intersection() {
        difference() {
            translate([2, -11, -top_pad_t]) cube([groove_end - 3.5, 22, top_pad_t]);
            translate([-1, 0, -top_pad_t - (10 - top_pad_groove)])
                rotate([0, 90, 0]) cylinder(r = 10, h = L);
            translate([max_c.x - max_win.x/2, max_c.y - max_win.y/2, -top_pad_t - eps])
                cube([max_win.x, max_win.y, top_pad_t + 2*eps]);
        }
        // stay inside the bottom liner's free space
        translate([0, 0, groove_z - (Hb + gap)]) rotate([0, 90, 0]) cylinder(r = groove_r - pad_t - 0.3, h = L);
    }
}

// ================================================================ bottom shell
module ear(s) {
    y0 = s > 0 ? knuckle_w/2 + ear_clr : -(knuckle_w/2 + ear_clr + ear_t);
    hull() {
        translate([hx - ear_r, y0, wall - eps]) cube([2*ear_r, ear_t, eps]);
        translate([hx, y0, hz]) ycyl(2*ear_r, ear_t, center = false);
    }
}

module bottom_shell() {
    difference() {
        union() {
            difference() {
                rbox(L, W, Hb, R);
                // hinge cavity
                intersection() {
                    translate([wall, 0, wall]) rbox(L - 2*wall, W - 2*wall, Hb, R - wall);
                    translate([cavity_x, -W/2, 0]) cube([L, W, Hb + 1]);
                }
                // notch behind the hinge: the plate swings down here when opened
                translate([hx + 2, -inner_y, 10]) cube([L, 2*inner_y, Hb]);
            }
            for (s = [-1, 1]) ear(s);
        }
        // finger groove with a flared entry
        translate([-eps, 0, groove_z]) rotate([0, 90, 0]) cylinder(r = groove_r, h = groove_end + eps);
        translate([-eps, 0, groove_z]) rotate([0, 90, 0]) cylinder(r1 = groove_r + 3, r2 = groove_r, h = 3);
        // hinge pin, through side walls and ears
        translate([hx, 0, hz]) ycyl(pin_d - 0.05, W + 2*eps);
    }
}

// TPU liner for the bottom groove
module pad_bottom() {
    intersection() {
        difference() {
            translate([0.5, 0, groove_z]) rotate([0, 90, 0]) cylinder(r = groove_r - 0.15, h = groove_end - 1);
            translate([0, 0, groove_z]) rotate([0, 90, 0]) cylinder(r = groove_r - pad_t, h = L);
        }
        translate([0, -W/2, 0]) cube([L, W, Hb - 0.3]);
    }
}

// ================================================================ small parts
module button_cap() {
    cylinder(d = 7.5, h = cap_flange_h);
    cylinder(d = 5, h = cap_flange_h + top_t + 0.5);
}

// ================================================================ ghost components (top frame)
module components() {
    // LiPo
    color("silver", 0.6) translate([batt_pos.x, batt_pos.y, plate_t]) cube(batt);
    // MCU board, parts, USB-C
    if (sm) {   // SuperMini: cut-out in the board for the mid-mount USB-C
        uy = mcu_pos.y + mcu.y/2;
        color("royalblue", 0.7) difference() {
            translate([mcu_pos.x, mcu_pos.y, mcu_z]) cube(mcu);
            translate([mcu_pos.x + mcu.x - 7.0, uy - 4.6, mcu_z - eps]) cube([7.1, 9.2, mcu.z + 2*eps]);
        }
        color("black", 0.8) translate([mcu_pos.x + 3, mcu_pos.y + 2.5, mcu_z + mcu.z]) cube([22, 13, 1.2]);
        color("gray", 0.8) translate([mcu_pos.x + mcu.x - 6.9, uy - 4.5, usb_zc - 1.6]) cube([7.5, 9, 3.2]);
    } else {    // XIAO: USB-C and RF shield on top
        ux = mcu_pos.x + mcu.x/2;
        color("royalblue", 0.7) translate([mcu_pos.x, mcu_pos.y, mcu_z]) cube(mcu);
        color("gray", 0.8) translate([ux - 4.5, mcu_pos.y + mcu.y - 7.3, mcu_z + mcu.z]) cube([9, 7.5, 3.2]);
        color("black", 0.8) translate([mcu_pos.x + 1.5, mcu_pos.y + 1, mcu_z + mcu.z]) cube([mcu.x - 3, 11, 2.2]);
    }
    // display
    color("black", 0.8) translate([disp_c.x - disp_panel.x/2, disp_c.y - disp_panel.y/2, Ht - top_t - disp_panel.z])
        cube(disp_panel);
    color("darkgreen", 0.6) translate([disp_c.x - disp_pcb.x/2, disp_c.y - disp_pcb.y/2, Ht - top_t - disp_panel.z - disp_pcb.z])
        cube(disp_pcb);
    // MAX30102 (sensor down through the plate window)
    color("purple", 0.7) translate([max_c.x - max_pcb.x/2, max_c.y - max_pcb.y/2, plate_t - 0.6]) cube(max_pcb);
    // buzzer
    color("dimgray", 0.8) translate([buz_c.x, buz_c.y, plate_t]) cylinder(d = buz_d, h = buz_h);
    // slide switch
    color("orange", 0.8) translate([sw_x - 3.35, inner_y - 2.6, plate_t]) cube([6.7, 2.6, 1.4]);
    // button perfboard + tact switch
    color("tan", 0.8) translate([wall + 0.3, -5.5, btn_shelf_z - 1.2]) cube([12, 11, 1.2]);
    color("black", 0.8) translate([btn_c.x - 3, btn_c.y - 3, btn_shelf_z]) cube([6, 6, btn_tact_h]);
    // window
    color("lightcyan", 0.4) translate([disp_c.x - (disp_active.x + 4)/2, -(disp_active.y + 4)/2, Ht - win_t])
        cube([disp_active.x + 3.8, disp_active.y + 3.8, win_t]);
}

module top_assembly() {
    color("white") top_cover();
    color("lightgray") top_plate();
    color("dimgray") pad_top();
    color("white") translate([btn_c.x, btn_c.y, Ht - top_t - cap_flange_h]) button_cap();
    if (show_parts) components();
}

module assembly() {
    color("white") bottom_shell();
    color("dimgray") pad_bottom();
    color("steelblue") translate([hx, 0, hz]) ycyl(pin_d, 35);
    translate([hx, 0, hz]) rotate([0, open_angle, 0]) translate([-hx, 0, -hz])
        translate([0, 0, Hb + gap]) top_assembly();
}

// ================================================================ dispatch
if      (part == "assembly")     assembly();
else if (part == "top_cover")    rotate([180, 0, 0]) top_cover();     // print top face down
else if (part == "top_plate")    rotate([180, 0, 0]) top_plate();     // knuckle up
else if (part == "bottom_shell") bottom_shell();
else if (part == "button_cap")   button_cap();
else if (part == "pad_top")      pad_top();
else if (part == "pad_bottom")   pad_bottom();
