<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Statywy.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Statywy"></p>

# Statywy 1.9

[Polski](README.md) · **English** · [Русский](README.ru.md)

**Folding tripods, phone holders, booms and microphone housings for 3D printing.**

The tripod legs close into a cylinder and the parts print flat. The antenna mount has a G 1/2 thread. Every part can be edited on its own, and the booms, table clamp and holders share one joint on an M5 screw.

| Version | Status | Requires | Licence |
|:---:|:---:|:---:|:---:|
| 1.9 | for testing | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Download version 1.9](https://github.com/SQ2KRR/Statywy/raw/main/wydania/Statywy-1.9.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/statyw_rozlozony.webp" alt="CAD model: heavy-duty variant unfolded, version 1.7"><br><sub>CAD model: heavy-duty variant unfolded, version 1.7</sub></td>
<td width="33%" align="center"><img src="grafiki/statyw_zlozony.webp" alt="CAD model: heavy-duty variant folded, version 1.7"><br><sub>CAD model: heavy-duty variant folded, version 1.7</sub></td>
<td width="33%" align="center"><img src="grafiki/uchwyt_przekladnia.webp" alt="CAD model: geared phone holder, version 1.7"><br><sub>CAD model: geared phone holder, version 1.7</sub></td>
</tr>
</table>

## Features

- Four tripod variants: mini, heavy duty, mech and tactical; each part is edited separately
- Knurling on legs, base, feet and knobs, and nine tread patterns for the rubber soles, including suction cups and aggressive off-road ones
- Parts on a shared M5 joint: table clamp, booms, a geared phone holder and a microphone shock mount
- Microphone housings for a ready-made capsule, in two styles
- Live preview of the selected part, and separate 3MF plates by material or colour

## Installation

**From the FreeCAD Addon Manager.** Remove any copy you installed by hand from the `Mod` folder. In the manager settings, under **Custom repositories**, add `https://github.com/SQ2KRR/Statywy` with the branch `main`. Then find the add-on in the list and install it.

**By hand from the package:**

1. Download `Statywy-1.9.zip` and extract it. It contains the `Statywy` folder.
2. Delete the whole old `Statywy` folder from `Mod` and put the new one there. Run `App.getUserAppDataDir()` in the FreeCAD Python console to find the data folder.
3. Restart FreeCAD and select the **Statywy** workbench.

## First steps

1. Choose **Nowy statyw** (new tripod) and pick a ready set of dimensions in “Wariant statywu” (tripod variant). Keep the dimensions unchanged for your first build.
2. To change one part, pick it from the list above the preview, whose first entry is “Cały statyw” (whole tripod).
3. Press **Przygotuj osobne stoły i 3MF** (prepare separate beds and 3MF) and select the part groups.
4. Get the screws: 6 × M3×25 for the mini variant or 6 × M4×35 for heavy duty, with nuts and washers.
5. Press the nuts into the knobs, screw the legs to the base and slide the soles in from the side until they stop.

## Before you use it

- The author printed tripod 0.8 in PLA: the G 1/2 thread fits and the legs fold correctly, but the wing knob did not fit at the bottom hinge and the feet came out too small. This was corrected in version 0.9. Versions 0.9 to 1.9 have not been printed: the new parts have been checked only in the program.
- Load capacity and durability have not been calculated or measured for any variant. Try the phone holder, table clamp and booms with a dummy load over a soft surface first. Do not use them on vehicles or above people.
- 96 program tests pass in FreeCAD 1.1.3 and 26.3. The windows were checked only in FreeCAD 1.1.3 without a display; they were not checked in 26.3. Known issue: in some FreeCAD 26.3 installations the 0.30 mm thread clearance with a real thread ends with an error; 0.10 and 0.20 mm work.

## Documentation

- [Test status (Polish)](STAN_PROJEKTU.md)
- [Changelog (Polish)](CHANGELOG.md)
- [Detailed description (Polish)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Report a problem](https://github.com/SQ2KRR/Statywy/issues)

## Licence

Project code and documentation: [MIT](LICENSE). Third-party libraries and materials keep their own licences.

---

<p align="center"><a href="https://github.com/SQ2KRR">All projects</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Project standard (Polish)</a></p>
