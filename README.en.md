<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Statywy.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Statywy"></p>

# Statywy (Tripods and Mounts) 4.0

[Polski](README.md) · **English** · [Русский](README.ru.md)

**Folding tripods, phone holders, booms and microphone housings for 3D printing.**

The tripod legs close into a cylinder and the parts print flat. The antenna mount has a G 1/2 thread. Every part can be edited on its own, and the booms, table clamp and holders share one joint on an M5 screw.

| Version | Status | Requires | Licence |
|:---:|:---:|:---:|:---:|
| 4.0 | for testing | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Download version 4.0](https://github.com/SQ2KRR/Statywy/raw/main/wydania/Statywy-4.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/wydruk/odbiornik-antena-statyw.webp" alt="Printed tripod with a QFH antenna and an RTK receiver"><br><sub>Printed tripod with a QFH antenna and an RTK receiver</sub></td>
<td width="33%" align="center"><img src="grafiki/wydruk/nogi-statywu.webp" alt="Print: legs, wing knobs and rubber soles"><br><sub>Print: legs, wing knobs and rubber soles</sub></td>
<td width="33%" align="center"><img src="grafiki/uchwyt_przekladnia.webp" alt="CAD model: geared phone holder, version 1.7"><br><sub>CAD model: geared phone holder, version 1.7</sub></td>
</tr>
</table>

<p align="center"><img src="grafiki/statyw_arkusz_prezentacyjny.webp" width="100%" alt="Antenna tripod — design views on a Rysunek Techniczny presentation drawing"><br><sub>Antenna tripod — design views on a Rysunek Techniczny presentation drawing</sub></p>

## Features

- Four tripod variants: mini, heavy duty, mech and tactical; each part is edited separately
- Knurling on legs, base, feet and knobs, and ten tread patterns for the rubber soles, including a pin brush, suction cups and aggressive off-road ones
- Parts on a shared M5 joint: table clamp, booms, a geared phone holder and a microphone shock mount
- Microphone housings for a ready-made capsule and reference models of Soyuz 017 Tube/FET and Shure Super 55
- One side panel: project choice with pictures, dimensions with live preview, and separate 3MF plates by material or colour
- Simple and advanced mode, a description of every setting, and model documentation: an assembly drawing with numbered parts, an exploded view and a section, saved as PDF or HTML

## Installation

**From the FreeCAD Addon Manager.** Remove any copy you installed by hand from the `Mod` folder. In the manager settings, under **Custom repositories**, add `https://github.com/SQ2KRR/Statywy` with the branch `main`. Then find the add-on in the list and install it.

**By hand from the package:**

1. Download `Statywy-4.0.zip` and extract it. It contains the `Statywy` folder.
2. Delete the whole old `Statywy` folder from `Mod` and put the new one there. Run `App.getUserAppDataDir()` in the FreeCAD Python console to find the data folder.
3. Restart FreeCAD and select the **Statywy (Tripods and Mounts)** workbench.

## First steps

1. Select the **Statywy (Tripods and Mounts)** workbench. A panel opens on the right; if you close it, the **Statywy panel** icon opens it again.
2. In step “1. What are you designing” click a picture, e.g. **Mini tripod** or **With gear rack**. Keep the dimensions unchanged for your first build.
3. In step “2. Dimensions and options” change the dimensions and watch the preview. **Advanced** shows every option, and the search field finds any of them.
4. To insert a reference model, choose **Microphone models – Soyuz / Shure**.
5. Press **Create in document**, then **To print (3MF)** and select the part groups.
6. Get the screws: 6 × M3×25 for the mini variant or 6 × M4×35 for heavy duty, with nuts and washers. Press the nuts into the knobs, screw the legs to the base and slide the soles in from the side until they stop.

## Before you use it

- The author printed tripod 0.8 in PLA: the G 1/2 thread fits and the legs fold correctly, but the wing knob did not fit at the bottom hinge and the feet came out too small. This was corrected in version 0.9. The small tripod with this correction has been printed too: the wing knobs fit at the bottom hinges (see the print gallery). The other variants, holders, booms and microphone housings have been checked only in the program.
- Load capacity and durability have not been calculated or measured for any variant. Try the phone holder, table clamp and booms with a dummy load over a soft surface first. Do not use them on vehicles or above people.
- 104 program tests pass in FreeCAD 1.1.3 and 26.3. The panel was checked only in FreeCAD 1.1.3 without a display; it was not checked in 26.3 or on a real screen.
- In 3.4 the reference models use catalogue dimensions and estimated details; they are not production designs. Geometry and saving were checked in FreeCAD 1.0; physical testing and full regression after merging are pending.

## Documentation

- [Microphone models (Polish)](INSTRUKCJA_3.3.md)
- [Test status (Polish)](STAN_PROJEKTU.md)
- [Print gallery (Polish)](grafiki/wydruk/README.md)
- [Changelog (Polish)](CHANGELOG.md)
- [Detailed description (Polish)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Report a problem](https://github.com/SQ2KRR/Statywy/issues)

## Licence

Project code and documentation: [MIT](LICENSE). Third-party libraries and materials keep their own licences.

---

<p align="center"><a href="https://github.com/SQ2KRR">All projects</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Project standard (Polish)</a></p>
