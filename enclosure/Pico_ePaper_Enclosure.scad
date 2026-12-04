// Waveshare Pico-ePaper-2.13 V4 + Raspberry Pi Pico 2 W.
// Units are millimetres. Each printable mode lies flat on the XY bed.
part = "body"; // [body,back,clips,screen_test,usb_test,assembly]

// HAT outline from Waveshare. The window matches the tested printed sample.
board_w = 30.50;
board_h = 65.00;
board_t = 1.60;
board_fit = 0.70;
lower_extension = 3.60; // extend the body and cover below their original outline
stop_spacing = 65.40; // between the inner faces of the upper and lower PCB stops
screen_y = 2.65;
screen_x = 0;
window_w = 25.05;
window_h = 49.90;
screen_to_pcb = 1.45;
screen_gap = 0.30;

// The front/window is z = 0 in print coordinates. In upright coordinates
// the rear is vertical and the bottom is horizontal.
case_w = 42.60;
original_case_h = 78.00;
case_h = original_case_h + lower_extension;
case_depth = 46.00;     // rear plane measured from the original front tip
front_tilt = 11.00;     // degrees from vertical, leaning backwards
case_radius = 5.50;
wall = 2.40;
front_t = 2.20;
back_t = 3.00;
lid_fit = 0.30;          // clearance per side
lid_lip = 1.80;
cover_pilot = 2.10;     // pilot for four M2.5 x 8 mm pan-head screws
clip_pilot = 1.70;      // pilot for two M2 x 5 mm pan-head screws
clip_pad = 0.55;        // nominal gap for small compressible pads on clip tips

// The USB-C flange seats in a pocket on the outside of the cover.
// Pitch is centre-to-centre.
usb_pitch = 16.00;
usb_screw_d = 2.50;
usb_pass_w = 12.90;
usb_pass_h = 3.50;
usb_pass_y = 0.00;     // opening's offset from the screw centreline
usb_y = -22.00;
usb_flange_w = 20.20;
usb_flange_h = 6.60;
usb_recess_depth = 1.60;
usb_recess_clearance = 0.15;  // per edge

eps = 0.02;
$fn = 48;
shell_depth = case_depth - back_t;
body_overrun = 1.00;
case_mid_y = -lower_extension/2;
front_at_center = tan(front_tilt)*(case_h/2+case_mid_y);
front_tip_z = -tan(front_tilt)*lower_extension;
inner_w = case_w - 2*wall;
inner_h = case_h - 2*wall;
inner_r = case_radius - wall;
upper_stop_y = (board_h+board_fit)/2;
lower_stop_y = upper_stop_y-stop_spacing;
seat_z = front_t + screen_gap + screen_to_pcb;
clip_land_z = seat_z + board_t + clip_pad;
case_screw_x = 16.65;
case_screw_y = 34.05;
case_boss_r = 3.10;
clip_screw_x = 17.85;
clip_screw_y = 15.00;
clip_boss_r = 2.20;
clip_t = 2.00;
guide_z = seat_z + board_t + 0.40;
usb_recess_w = usb_flange_w+2*usb_recess_clearance;
usb_recess_h = usb_flange_h+2*usb_recess_clearance;

assert(usb_pitch > usb_pass_w + usb_screw_d,
       "The jack opening overlaps its mounting holes.");
assert(usb_recess_depth > 0 && usb_recess_depth < back_t,
       "The flange recess must leave material below the flange.");
assert(abs(usb_y-case_mid_y) < case_h/2-8,
       "Move USB placement away from the back cover edge.");

module round_rect(w, h, radius) {
    hull()
        for (x = [-1, 1], y = [-1, 1])
            translate([x*(w/2-radius), y*(h/2-radius)]) circle(r=radius);
}

module short_slice(z, w, h, r) {
    translate([0, 0, z]) linear_extrude(eps) round_rect(w, h, r);
}

module eased_blank(depth, chamfer) {
    translate([0, case_mid_y, 0]) union() {
        hull() {
            short_slice(0, case_w-2*chamfer, case_h-2*chamfer, case_radius-chamfer);
            short_slice(chamfer, case_w, case_h, case_radius);
        }
        translate([0, 0, chamfer])
            linear_extrude(depth-chamfer) round_rect(case_w, case_h, case_radius);
    }
}

module screen_cut() {
    bevel = 0.90;
    translate([screen_x, screen_y, 0])
        union() {
            hull() {
                short_slice(-eps, window_w+2*bevel, window_h+2*bevel, 1.15);
                short_slice(bevel, window_w, window_h, 0.25);
            }
            translate([0, 0, bevel])
                linear_extrude(front_t-bevel+eps) round_rect(window_w, window_h, 0.25);
        }
}

module case_screw_positions() {
    for (x = [-case_screw_x, case_screw_x],
         y = [-case_screw_y-lower_extension, case_screw_y])
        translate([x, y, 0]) children();
}

module clip_positions() {
    for (side = [-1, 1])
        translate([side*clip_screw_x, side*clip_screw_y, 0])
            scale([side, 1, 1]) children();
}

module upright_to_front() {
    rotate([-front_tilt, 0, 0])
        translate([0, 0, -front_at_center]) children();
}

module above_front(z, height=100) {
    translate([-100, -100, z]) cube([200, 200, height]);
}

module upright_prism(inset, end_z) {
    translate([0, case_mid_y, front_tip_z-eps])
        linear_extrude(end_z-front_tip_z+eps)
            round_rect(case_w-2*inset, case_h-2*inset, case_radius-inset);
}

module front_prism_slice(inset, z) {
    intersection() {
        upright_to_front() upright_prism(inset, shell_depth);
        above_front(z, eps);
    }
}

module wedge_blank() {
    chamfer = 0.65;
    hull() {
        front_prism_slice(chamfer, 0);
        front_prism_slice(0, chamfer);
        upright_to_front()
            translate([0, case_mid_y, shell_depth+body_overrun-eps])
                linear_extrude(eps) round_rect(case_w, case_h, case_radius);
    }
}

module pcb_seats() {
    // At the two short edges, four shallow ledges touch only exposed PCB.
    // The central 18.4 mm of the lower edge is free for the folded FPC.
    for (sx = [-1, 1], sy = [-1, 1])
        let (ledge_extra = sy < 0 ? lower_extension : 0,
             stop_y = sy < 0 ? lower_stop_y-1.35 : upper_stop_y)
        union() {
            translate([sx*10.8-1.6, sy*(board_h/2+0.65)-2.0-ledge_extra, front_t-eps])
                cube([3.2, 4.0+ledge_extra, seat_z-front_t+eps]);
            translate([sx*10.8-1.6, stop_y, seat_z-eps])
                cube([3.2, 1.35, guide_z-seat_z+eps]);
        }
    // Side guides centre the board without touching the glass.
    for (side = [-1, 1], y = [-23, 23])
        translate([side*(board_w/2+board_fit/2)+(side<0 ? -1.4 : 0),
                   y-2.5, front_t-eps])
            cube([1.4, 5, guide_z-front_t+eps]);
}

module pcb_mounts() {
    pcb_seats();
    clip_positions()
        translate([0, 0, front_t-eps])
            cylinder(h=clip_land_z-front_t+eps, r=clip_boss_r);
}

module clip_screw_pilots() {
    clip_positions()
        translate([0, 0, clip_land_z-4.60])
            cylinder(h=4.60+eps, d=clip_pilot);
}

module cover_bosses() {
    intersection() {
        upright_to_front()
            case_screw_positions()
                translate([0, 0, -eps])
                    cylinder(h=shell_depth+body_overrun+eps, r=case_boss_r);
        above_front(front_t-eps);
    }
}

module body() {
    difference() {
        union() {
            difference() {
                wedge_blank();
                intersection() {
                    upright_to_front() upright_prism(wall, shell_depth+body_overrun+eps);
                    above_front(front_t);
                }
                screen_cut();
            }
            pcb_mounts();
            cover_bosses();
        }
        // The lowest cover bosses approach the PCB corners on the tilted front.
        // Clear its last few millimetres of insertion above the seating ledges.
        translate([0, (upper_stop_y+lower_stop_y)/2, seat_z])
            linear_extrude(6)
                round_rect(board_w+board_fit, stop_spacing, 2.40);
        clip_screw_pilots();
        upright_to_front()
            translate([-100,-100,shell_depth]) cube([200,200,body_overrun+eps]);
        upright_to_front()
            case_screw_positions()
                translate([0, 0, shell_depth-8])
                    cylinder(h=8+eps, d=cover_pilot);
    }
}

module screen_fit_test() {
    intersection() {
        body();
        above_front(-eps, 8+eps);
    }
}

module back_screw_cut() {
    // 45 degree transition accounts for the head recess when printed face down.
    translate([0, 0, -eps]) cylinder(h=1.30+eps, d=5.20);
    translate([0, 0, 1.30-eps]) cylinder(h=1.20+eps, d1=5.20, d2=2.80);
    translate([0, 0, 2.50-eps]) cylinder(h=back_t+lid_lip-2.50+2*eps, d=2.80);
}

module usb_cut(y) {
    translate([0, y, -eps])
        linear_extrude(usb_recess_depth+eps)
            round_rect(usb_recess_w, usb_recess_h, 0.25);
    translate([0, y+usb_pass_y, -eps])
        linear_extrude(back_t+2*eps) round_rect(usb_pass_w, usb_pass_h, 0.25);
    for (side = [-1, 1])
        translate([side*usb_pitch/2, y, -eps])
            cylinder(h=back_t+2*eps, d=usb_screw_d);
}

module back_plate() {
    lip_w = inner_w-2*lid_fit;
    lip_h = inner_h-2*lid_fit;
    lip_r = inner_r-lid_fit;
    lip_t = 1.45;
    difference() {
        union() {
            eased_blank(back_t, 0.40);
            translate([0, 0, back_t-eps])
                linear_extrude(lid_lip+eps)
                    difference() {
                        translate([0,case_mid_y]) round_rect(lip_w, lip_h, lip_r);
                        translate([0,case_mid_y])
                            round_rect(lip_w-2*lip_t, lip_h-2*lip_t, lip_r-lip_t);
                        case_screw_positions() circle(r=case_boss_r+0.40);
                    }
        }
        case_screw_positions() back_screw_cut();
        usb_cut(usb_y);
    }
}

module clip() {
    difference() {
        linear_extrude(clip_t)
            translate([-0.95, 0]) round_rect(6.7, 5.2, 0.85);
        translate([0, 0, -eps]) cylinder(h=clip_t+2*eps, d=2.25);
    }
}

module usb_fit_test() {
    difference() {
        linear_extrude(back_t)
            round_rect(max(27,usb_recess_w+5), max(13,usb_recess_h+5), 1.5);
        usb_cut(0);
    }
}

if (part == "body")
    body();
else if (part == "back")
    back_plate();
else if (part == "clips")
    for (x = [-5, 5]) translate([x, 0, 0]) clip();
else if (part == "screen_test")
    screen_fit_test();
else if (part == "usb_test")
    usb_fit_test();
else if (part == "assembly") {
    color("#3a403f") body();
    color("#444744") upright_to_front()
        translate([0,0,case_depth]) rotate([0,180,0]) back_plate();
    color("#666864") clip_positions() translate([0,0,clip_land_z]) clip();
}
