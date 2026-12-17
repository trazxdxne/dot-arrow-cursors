<p align="center">
  <img src="assets/hero.png" alt="DotArrow Cursors Hero Banner" width="100%" />
</p>

<h1 align="center">DotArrow Cursors</h1>

<p align="center">
  Minimal geometric dot-and-arrow cursor pack for Windows 10/11.<br />
  Generated from analytical signed distance fields with multi-DPI frames and smooth 30fps animations.
</p>

<p align="center">
  <a href="https://trazxdxne.github.io/dot-arrow-cursors/"><img src="https://img.shields.io/badge/Live_Demo-Try_in_Browser-38BDF8?style=for-the-badge" alt="Try Live Demo" /></a>
  <a href="https://github.com/trazxdxne/dot-arrow-cursors/releases/latest"><img src="https://img.shields.io/badge/Download-v1.0.0_ZIP-2563EB?style=for-the-badge" alt="Download Latest Release" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0284C7?style=flat-square" alt="Platform Windows 10/11" />
  <img src="https://img.shields.io/badge/Cursors-17%20Roles-14171F?style=flat-square" alt="17 Cursors" />
  <img src="https://img.shields.io/badge/HiDPI-32%20%E2%80%93%20128px-38BDF8?style=flat-square" alt="HiDPI 32-128px" />
  <img src="https://img.shields.io/badge/License-MIT-22C55E?style=flat-square" alt="MIT License" />
</p>

---

## Preview

### In Context

<p align="center">
  <img src="assets/in-context.png" alt="DotArrow Cursors in Dark and Light UI" width="100%" />
</p>

### Full 17-Cursor Set

<p align="center">
  <img src="assets/showcase.png" alt="All 17 DotArrow Cursors on Dark and Light Surfaces" width="100%" />
</p>

### Animated States

<p align="center">
  <img src="assets/animations.gif" alt="Animated AppStarting and Wait Cursors" width="720" />
</p>

---

## Highlights

- **Unified geometry**: Every pointer, resize, move, and loading state shares the same pixel-snapped dot diameter and crisp white contrast outline.
- **Standard Windows hotspots**: Pointer states click at the arrow tip; resize, move, I-beam, crosshair, and busy states click at geometric center so window edges grab accurately.
- **Native HiDPI bitmaps**: Multi-size 32-bit BGRA DIB frames (`32`, `48`, `64`, `96`, `128px` for `.cur`; `32`–`96px` for `.ani`).
- **Dark-first legibility**: Matte `#14171F` fill, white contrast stroke, subtle drop shadow, and `#38BDF8` accent core for link hover and loading arcs.
- **Zero admin required**: PowerShell installer copies to `%LOCALAPPDATA%\Cursors\DotArrow` and applies immediately via `SPI_SETCURSORS`.

---

## Installation

### Option 1: Download Release ZIP (Easiest, No Git or Admin)

1. Download `DotArrow-Cursors-v1.0.0.zip` from [GitHub Releases](https://github.com/trazxdxne/dot-arrow-cursors/releases/latest) and extract it.
2. Right-click `Apply-Cursor.ps1` -> **Run with PowerShell**, or run:

```powershell
powershell -ExecutionPolicy Bypass -File .\Apply-Cursor.ps1
```

### Option 2: PowerShell via Git (No Admin)

```powershell
git clone https://github.com/trazxdxne/dot-arrow-cursors.git
cd dot-arrow-cursors
powershell -ExecutionPolicy Bypass -File .\cursors\Apply-Cursor.ps1
```

This copies the `.cur` and `.ani` files into `%LOCALAPPDATA%\Cursors\DotArrow`, registers the `DotArrow` scheme, and reloads system cursors immediately.

### Option 3: `Install.inf`

1. Open the `cursors/` folder.
2. Right-click `Install.inf` and choose **Install**.
3. Open `Win + R` -> `main.cpl` -> **Pointers** tab -> select **DotArrow** -> **Apply**.

---

## Restore Windows Default

```powershell
powershell -ExecutionPolicy Bypass -File .\cursors\Restore-Default.ps1
```

---

## Customize & Rebuild from Source

All cursors and README previews are procedurally generated with Python:

```powershell
pip install pillow numpy
python .\scripts\generate_cursors.py
python .\scripts\render_showcase.py
powershell -ExecutionPolicy Bypass -File .\cursors\Apply-Cursor.ps1
```

Key geometry constants (`DOT_R`, `TIP`, `STROKE`, palette colors) are defined at the top of `scripts/generate_cursors.py`.

---

## Repository Layout

```text
dot-arrow-cursors/
├── assets/          # README banners, grid previews, and animated GIF
├── cursors/         # Prebuilt .cur/.ani files, Install.inf, Apply & Restore scripts
├── scripts/
│   ├── generate_cursors.py   # Analytical SDF cursor generator
│   └── render_showcase.py    # Showcase image and GIF generator
├── LICENSE
└── README.md
```

---

## License

[MIT](LICENSE)
