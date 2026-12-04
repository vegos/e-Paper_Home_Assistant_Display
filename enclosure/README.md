# 3D-printed enclosure

This enclosure fits a Raspberry Pi Pico 2 W stacked with the Waveshare
Pico-ePaper-2.13 V4. The display is in portrait orientation and tilts back
11°. The assembled case is 42.6 mm wide, 81.6 mm high, and about 46.7 mm deep
at the base. Firmware setup is covered in the [project README](../README.md).

![CAD preview of the enclosure from the front, side, and rear](preview.png)

## Files

| File | Purpose |
| --- | --- |
| [01_body.stl](01_body.stl) | Main body with the display window and PCB seats |
| [02_back_USB-C.stl](02_back_USB-C.stl) | Rear cover with a recessed USB-C power inlet |
| [03_PCB_clips.stl](03_PCB_clips.stl) | Both PCB clips in one print |
| [fit_test_screen.stl](fit_test_screen.stl) | The first 8 mm of the main body for checking the display and PCB fit |
| [fit_test_USB-C.stl](fit_test_USB-C.stl) | Rear inlet test piece with the same thickness, recess, and holes as the cover |
| [Pico_ePaper_Enclosure.scad](Pico_ePaper_Enclosure.scad) | Parametric OpenSCAD source, in millimetres |

## Hardware and fit

| Feature | Dimensions or hardware |
| --- | --- |
| HAT PCB outline | 30.50 × 65.00 mm nominal |
| Display window | 25.05 × 49.90 mm, width × height |
| Clearance between the upper and lower PCB stops | 65.40 mm, measured between their inward faces |
| Jack mounting flange | 20.20 × 6.60 × 1.60 mm, width × height × thickness |
| Flange recess | 20.50 × 6.90 mm, 1.60 mm deep |
| Jack pass-through | 12.90 × 3.50 mm |
| Jack screw holes | Ø2.50 mm, 16.00 mm centre-to-centre. Use the jack's screws and nuts |
| PCB clip screws | 2 × M2 × 5 mm pan-head screws |
| Rear cover screws | 4 × M2.5 × 8 mm pan-head screws, with heads up to Ø5.0 mm |

The recess provides 0.15 mm clearance per edge around the measured flange.
Use the USB-C test piece to check that the flange sits flush, the two screws
pass through, and your cable plugs in fully. The screen test piece checks that
the HAT sits flat on its seats and the full active display area is visible.
Check both parts on your printer before committing to a full print.

## Printing and assembly

- The STLs are already oriented for printing. Put the display face of the body
  and the outside face of the cover against the build plate. PLA or PETG,
  a 0.4 mm nozzle, 0.20 mm layers, and three perimeters are starting settings.
- In the slicer, check the first layer above the USB-C recess and the narrow
  sections between the inlet and the screw holes. Add local supports under
  the pocket if the slicer leaves unsupported paths.
- Insert the assembled Pico and HAT from the back with the display ribbon at
  the bottom. Set the top edge of the HAT against the upper guides and lower
  the bottom edge onto the seats. The seats support the PCB and leave the
  display glass and ribbon free of pressure.
- Rotate one PCB clip 180° so both clip tips point towards the board.
  A small, soft insulating pad about 0.6–0.8 mm thick on each clip tip
  takes up the gap. Tighten the clips just enough to secure the board.
- Seat the USB-C flange in the recess from the outside and install its screws
  and nuts. Leave a little slack in the power wires for opening the cover.
  Check cable clearance before fitting the four cover screws.

## Rear USB-C power

The rear USB-C inlet is for 5 V power. Verify the jack's voltage and polarity
with the intended cable and supply before connecting it to the Pico.

| Rear jack | Pico 2 W |
| --- | --- |
| +5 V | **VSYS**, physical pin **39** |
| GND | **GND**, physical pin **38** |

If the rear inlet and the Pico's own micro-USB port may both be connected,
put a Schottky diode in series with the rear inlet's +5 V wire. Connect the
anode to the rear jack and the marked cathode to VSYS. The Pico already has
a diode from its micro-USB VBUS to VSYS.
[Raspberry Pi Pico 2 W datasheet, power supply section](https://datasheets.raspberrypi.com/picow/pico-2-w-datasheet.pdf)

For USB-C to USB-C power, the rear breakout needs the appropriate sink
pull-downs on CC1 and CC2. Verify that the jack supplies 5 V with your
intended cable and charger before closing the enclosure.
[USB Type-C Configuration Channel guide](https://www.ti.com/lit/an/sdaa284/sdaa284.pdf)

## Editing the model

Open the SCAD file in OpenSCAD, choose a `part`, render with **F6**, and
export as STL. All dimensions are in millimetres. Use `stop_spacing` for the
PCB fit, `usb_pass_w` and `usb_pass_h` for the through-opening, and
`usb_recess_depth` and `usb_recess_clearance` for the flange pocket.

See the [repository license](../LICENSE.md).
