# Jackass: The Game — Native PC Recompilation

Native Windows PC static recompilation of **Jackass: The Game (Europe) [SLES-54663 / CRC CA3FFDCE]** built with `ps2-native-recomp`.

> **Legal Notice:** This repository contains **no copyrighted game assets or binaries**. You must provide your own legal PlayStation 2 ISO (`Jackass - The Game (Europe) (En,Fr,De,Es,It).iso`) placed as `games/jackass-pc/disc.iso`.

## Project layout

This repository provides source code for the launcher and native runtime. To play, use the compiled Windows launcher and runner with your own compatible disc image. The remaining source folders, tests and build scripts support development and compilation.

## Highlights

- **4x HD Keyboard & Mouse Button Prompts (`1024x512`)**: Replaces in-game PlayStation button icons at runtime via `PS2_TEX_OVERRIDE_DIR` using 100% original sculpted keycap and mouse art (`games/jackass-pc/textures/8227bc9f97747175.png`), keeping the original PS2 ISO untouched.
- **Ergonomic PC Keyboard + Mouse Layout (`games/jackass-pc/keys.ini`)**: Left hand stays on `WASD` + `Space` + `Shift` + `Ctrl` + `Q/E/R/F`, right hand controls the right stick and primary actions on the mouse.
- **Controller Support**: Prefer PlayStation button prompts with a gamepad? Select **PS2 controller** in the graphical launcher.
- **Progressive Scan (No-Interlacing) Patch**: Eliminates vertical interlacing shimmer via `games/jackass-pc/patches/SLES-54663_CA3FFDCE.pnach`.
- **DX12 & Vulkan Presets**: Choose the renderer, internal resolution, fullscreen mode, widescreen and frame rate in the graphical launcher.

## Default Controls (`games/jackass-pc/keys.ini`)

| PS2 Control | PC Keyboard / Mouse | Action |
|---|---|---|
| Left Stick | `W` `A` `S` `D` | Move / Steer |
| Right Stick | Mouse Move (fallback `I`/`J`/`K`/`L`) | Camera / Stunt Tricks / Ragdoll |
| Cross (`X`) | `Space` / `Enter` | Confirm / Jump / Accelerate |
| Square | Left Mouse Click | Brake / Attack / Action |
| Triangle | Right Mouse Click | Trick / Bail / Camera |
| Circle | `E` / `Backspace` | Grab / Interact / Back |
| `L1` / `R1` | `Left Shift` / `F` | Boost / Modifier |
| `L2` / `R2` | `Q` / `R` | Left & Right Triggers |
| `L3` / `R3` | `Left Ctrl` / Middle Mouse (`C`) | Stick Clicks |
| `Start` / `Select` | `Esc` / `Tab` | Pause / Secondary Menu |
| D-Pad | Arrow Keys (`Up`/`Down`/`Left`/`Right`) | Menu Navigation |

Runtime hotkeys: `F1` quick menu | `F2` image filter | `F5` quick save | `F8` quick load | `F11` fullscreen.

## Graphical launcher

Open **Launcher Jackass The Game.exe** to select the PS2 ISO, display mode, renderer, internal resolution, frame rate and button prompts. The launcher defaults to English. Use **Launcher language** to switch to Brazilian Portuguese or Spanish. The launcher saves your settings locally.

Build the launcher from source on Windows with:

```powershell
powershell.exe -NoProfile -File .\Build-Launcher.ps1
```

The launcher build uses the Windows .NET Framework C# compiler. Playing requires the local PS2 recomp runner and the game executable extracted from your own Europe ISO, in addition to the ISO itself.

## Customizing PC Button Prompts

All PC prompt icons are generated from scratch by a zero-dependency pure-Python script:

```bash
python scripts/generate_pc_prompts.py
```

Edit `scripts/generate_pc_prompts.py` to customize colors, labels, or key bindings, then re-run it to regenerate `games/jackass-pc/textures/8227bc9f97747175.png` and `textures_index.tsv`.


## Recomp Launcher

Download the Windows ZIP asset from the GitHub Release through Recomp Launcher. In Easy Setup, select your own European PS2 ISO (SLES-54663). First-time setup downloads the native Windows build tools and graphics dependencies, then compiles the local runner under the launcher data directory. This uses Python, LLVM-MinGW, CMake and Ninja. Start the game after Easy Setup completes.

To assemble the release ZIP from a Git checkout, run:

```powershell
powershell.exe -NoProfile -File .\Package-RecompLauncher.ps1
```

The ZIP contains source and preparation scripts. The launcher creates local game data and saves when you run the setup.
