<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Statywy.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Statywy"></p>

# Statywy 0.8.0

[Polski](README.md) · **English** · [Русский](README.ru.md)

**A folding tripod for GNSS antennas and phone holders, for 3D printing.**

The tripod legs close into a cylinder and the parts print flat. The antenna mount has a G 1/2 thread. The tripod is called Mini QFH.

| Version | Status | Requires | Licence |
|:---:|:---:|:---:|:---:|
| 0.8.0 | for testing | FreeCAD 1.0+ | [MIT](LICENSE) |

### [⬇ Download version 0.8.0](https://github.com/SQ2KRR/Statywy/archive/refs/heads/main.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/statyw_rozlozony.webp" alt="Unfolded tripod, version 0.4"><br><sub>Unfolded tripod, version 0.4</sub></td>
<td width="33%" align="center"><img src="grafiki/statyw_zlozony.webp" alt="Folded tripod, version 0.4"><br><sub>Folded tripod, version 0.4</sub></td>
<td width="33%" align="center"><img src="grafiki/statyw_czesci.webp" alt="Parts, version 0.4"><br><sub>Parts, version 0.4</sub></td>
</tr>
</table>

## Features

- Live preview with undo and redo
- Four leg cross-sections, adjustable taper and four structural variants
- A phone holder with four clamping mechanisms
- Material and colour selection: PETG, PLA, TPU
- Separate 3MF files for each print bed, and overhang analysis

## Installation

1. Download and extract the ZIP, then rename the `Statywy-main` folder to `Statywy`.
2. Replace the old `Statywy` folder in `Mod` with the new one. Run `App.getUserAppDataDir()` in the FreeCAD Python console to find the data folder.
3. Restart FreeCAD and select the **Statywy** workbench.

## First steps

1. Choose **Nowy statyw** (new tripod). Keep the default dimensions for your first build.
2. Press **Przygotuj osobne stoły i 3MF** (prepare separate beds and 3MF) and select the part groups. The author printed the whole tripod in PLA.
3. Get the screws: 3 × M3×25 for the top hinges and 3 × M3×20 for the bottom, with M3 nuts and washers.
4. Press the nuts into the wing knobs, screw the legs to the base and slide the soles in from the side until they stop.

## Before you use it

- The author printed tripod 0.8 in PLA: the G 1/2 thread and M3 screws fit, and the legs fold correctly. Load capacity and durability have not been tested.
- The phone holder has not been printed yet. Try it with a dummy phone over a soft surface first. Do not use it on vehicles or above people.
- The engine was tested in FreeCAD 1.0. The full FreeCAD 1.1 interface has not been tested.

## Documentation

- [Test status (Polish)](STAN_PROJEKTU.md)
- [Changelog (Polish)](CHANGELOG.md)
- [Detailed description (Polish)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Report a problem](https://github.com/SQ2KRR/Statywy/issues)

## Licence

Project code and documentation: [MIT](LICENSE). Third-party libraries and materials keep their own licences.

---

<p align="center"><a href="https://github.com/SQ2KRR">All projects</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Project standard (Polish)</a></p>
