# ME 360 media

Provided project photographs converted from HEIC to JPEG for browser compatibility. Original files are preserved. Image captions identify the pictured components; the page text states individual and team contributions.

| Filename | Caption |
| --- | --- |
| FullAssemblyReal.jpg | Completed fishing game: gantry, rotating fish platform, collection cup, joystick, and electronics enclosure. |
| Full-Assembly-CAD.jpg | Team CAD assembly: extrusion gantry, fish platform, joystick, and electronics enclosure. |
| BackView.jpg | Rear view of the assembled gantry and fish platform. |
| XAssemblyCloseup.jpg | X-axis drive: stepper motor, timing pulley, and belt at the corner of the gantry. |
| XAssemblyCloseupSide.jpg | Side view of the belt-driven gantry and its red printed carriage. |
| PulleyLatchMechanism.jpg | Belt attachment and pulley mechanism on the gantry carriage. |
| ZAssemblyCloseup.jpg | Vertical actuator and green mounting bracket above the magnet. |
| ZAssemblyOverall.jpg | Front view of the vertical actuator and suspended electromagnet. |
| Magnet.jpg | Electromagnet with my 3D-printed attachment on top, keeping the suspended magnet centered and vertical. |
| FishTopDown.jpg | Individual printed fish with a metal pickup target. |
| BottomOfRotationBox.jpg | Underside of the fish platform showing its rotation motor. |
| ArduinoMakerboardV1.5.jpg | MKS Base control board and motor wiring before enclosure. |
| BoxBestView.jpg | Electronics enclosure I designed in Onshape and 3D printed for the control board. |
| BoxTop.jpg | Top view of the printed Group 7 electronics enclosure. |
| BoxSlanted.jpg | Electronics enclosure and joystick beside the game. |
| BoxFarTop.jpg | Overhead view of the wired enclosure and joystick. |
| Joystick.jpg | Joystick module and wiring before installation in its housing. |
| JoystickFurther.jpg | Assembled joystick in a housing printed from an online design. |
| CNCDrawingProjectLinearStage.jpg | Basic linear-stage carriage with lead screw and bearing support. |
| CNCDrawingProjectLinearStageOverview.jpg | Basic linear stage: stepper motor, coupling, lead screw, and carriage. |
| CNCDrawingProjectMotorAttachmentHEIC.jpg | Stepper mounting and flexible coupling at the end of the linear stage. |
| ClampCloseup.jpg | Printed timing-belt clamp with a screw securing the belt. |
| CNC-Drawing-Demonstration.mp4 | 34-second CNC box drawing demonstration, converted to H.264/SDR with audio omitted. |
| CNC-Drawing-Poster.jpg | Still frame from the CNC demonstration. |

The full assembly CAD image is the team assembly. The joystick housing uses an online design; its creator/source was not provided. No authorship is claimed for that housing.

## Final beam-balance cart (December 11, 2026)

Alexander Tong confirmed authorship of all cart controller code and the wheel design. Reported final test times: 5 ft setting, 15 seconds; 10 ft setting, 18 seconds. The videos show outward and return travel with the beam upright; elapsed times are user-reported, not derived from clip lengths. Countdown inclusion and repeatability were not measured independently. Do not infer a measured endpoint tolerance from the code's tolerance setting.

| Filename | Original supplied file | Use |
| --- | --- | --- |
| Beam-Balance-Cart.jpg | IMG_8018.HEIC | Completed assembly with upright beam |
| Beam-Cart-Electronics.jpg | IMG_8014.HEIC | Underside electronics and drivetrain |
| Beam-Cart-Drivetrain.jpg | IMG_8015.HEIC | Low side view of chassis hardware |
| Beam-Cart-Wheels.jpg | IMG_8016.HEIC | Side view of custom spoked wheels |
| Beam-Cart-Chassis.jpg | IMG_8017.HEIC | Rolling chassis without beam |
| Beam-Cart-Card.jpg | IMG_8016.HEIC | Homepage crop of wheel/drivetrain view |
| Beam-Cart-5ft.mp4 | IMG_8021.mov | Shorter outward/return demonstration; full clip, H.264 720p, audio omitted |
| Beam-Cart-5ft-Poster.jpg | IMG_8021.mov | Video still at 1.5 seconds |
| Beam-Cart-10ft.mp4 | IMG_8022.mov | Longer outward/return demonstration; full clip, H.264 720p, audio omitted |
| Beam-Cart-10ft-Poster.jpg | IMG_8022.mov | Video still at 1.5 seconds |
| Beam-Cart-Acceleration-Test.png | User-supplied plot screenshot from the conversation | Initial 30 in/s^2 linear-motor test; not a completed tipping or full-cycle validation |

Photos are orientation-corrected JPEGs at a maximum of 1800 pixels with metadata omitted. Video conversions omit audio and source metadata, preserve the entire visual recording, and do not change timing. The supplied unloaded-cart clip, IMG_8019.mov, is archived locally but is not used as evidence of beam stability.

Final code is published as `Reports/ME360-Beam-Balance-Cart.ino`, copied byte-for-byte from `BalanceCode__risky_batman.ino`. Original media, source code, a checksum manifest, and pre-update source backups are preserved locally under `output/me360/final-2026-12-11/`, outside OneDrive.


## Individual CAD and motion export (December 11, 2026)

Source: user-supplied `Assembly_Alex.zip`. `Reports/ME360-Individual-CAD-Motion-Study.zip` is an exact copy of that archive, containing the individual parts and saved assemblies/study. Original ZIP SHA256: `08D83FCB529BBC1A7A75E5666A12E9CEB103EE163D0F2013667CE1FE17B7E657`.

| Filename | Derivation |
| --- | --- |
| Beam-Cart-SolidWorks.mp4 | Native SolidWorks AVI export of Motion Study 1; full 9.033-second export at 30 fps, encoded as H.264. Constant 960 x 350 viewport crop; original timing preserved, no audio. |
| Beam-Cart-SolidWorks.gif | Same complete playback, 15 fps, looping. |
| Beam-Cart-SolidWorks-Poster.jpg | Still at 0.1 seconds from the exported motion. |

The video was reviewed across the full saved interval and shows outward travel and return. Gravity and a rotary wheel motor are present. The saved model reports 41 redundant mates; playback is not evidence of unrestrained bar stability or an experimentally verified minimum cycle time. No geometry, mates, motor profile, or original ZIP was changed. The 9-second study interval includes ending rest. A separate native still export produced a blank image and was excluded. Existing physical cart photos provide the close-up assembly views.

Working copies, native AVI, full-frame MP4, GIF, and export records are preserved in `output/me360/individual-cad-2026-12-11/` outside OneDrive.


## Full-cycle support-force reconstruction

`Beam-Cart-Full-Cycle-Reactions.png` and `Beam-Cart-Full-Cycle-Motion.png` reconstruct a complete 0-9 s reference, using a 10 ft one-way distance and 30 in/s^2 acceleration. The moving cycle is 8 s, followed by 1 s rest. CAD inspection confirmed a 12 in bar edge and a 4.9380 in wheel diameter. Gravity was read as approximately 386.09 in/s^2 along Y. The footprint is the assignment model's 1 in dimension.

The curves are analytical reconstructions from force/moment balance and the selected reference, not native solver exports or extensions of individual coincident-mate samples. Their titles and captions identify the reconstruction. The existing native plot captures are preserved separately in `output/me360/reaction-force-review-2026-12-11/`. Original CAD and controller artifacts remain unchanged.

The 30 in/s^2 reference peaks at 60 in/s (232.06 wheel rpm), with minimum edge support 0.033787 W and maximum 0.966213 W. The reconstructed edge reactions assume centered mass, a level platform, no sliding or rocking, and ideal acceleration steps. They do not quantify individual mate-load sharing or settling dynamics. The exact imported rotary-motor point table was not exported; the reconstruction uses the reference previously discussed in the project.

`Reports/ME360-Full-Cycle-Reconstruction.zip` includes both overview figures, separate front/rear force figures, CSV data, a method note, numerical assumptions, and reproducible plotting source. Source and backups are stored locally under `output/me360/full-cycle-reconstruction-2026-12-11/`.


## Shared mechanism exercises and simple cart sketch (December 11, 2026)

The user confirmed shared participation in both exercises and explicit permission to reuse the images and animation without a required public credit. Original pages and downloaded source media are archived under `output/me360/design-sketches-2026-12-11/`, with URLs and checksums in `source-media-manifest.json`. Descriptions are freshly written. The 19 unique source images are preserved in the page galleries as aspect-preserving WebP conversions. Container-door animation preserves the complete 5.2 s source timing. Four-bar plots retain their original 20 rpm or 600 rpm conditions; they are modeled results, not measurements from a physical prototype.

`Beam-Cart-Layout-Sketches.png` is a new simple explanatory layout diagram, created with built-in image_gen from the actual cart photo. It is not an archived early sketch or dimensioned manufacturing drawing. The user requested the deliberately basic Google Drawings style. The earlier detailed draft is not used.


## Timing confirmation and physical wheel sizing (December 11, 2026)

The user confirmed that the 15 s (5 ft) and 18 s (10 ft) final times include the bar becoming fully still. These are confirmed test times, not inferred from clip duration. The motor maximum output RPM was not measured; 240 rpm remains the assignment assumption and code cap. The user-reported physical diameter is 4.94 in including tread, radius 2.47 in. The saved CAD playback returns at approximately 8 s and holds through 9 s. The 8 s modeled reference is compared with the 18 s physical cycle, and is explicitly distinguished from an independently verified minimum stable solver result. Original controller and CAD ZIP remain unchanged.
