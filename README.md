# Jackass: The Game — Native PC Recompilation

Native Windows PC static recompilation of **Jackass: The Game (Europe) [SLES-54663 / CRC CA3FFDCE]** built with `ps2-native-recomp`.

> **Legal Notice:** This repository contains **no copyrighted game assets or binaries**. You must provide your own legal PlayStation 2 ISO (`Jackass - The Game (Europe) (En,Fr,De,Es,It).iso`) placed as `games/jackass-pc/disc.iso`.

## Highlights

- **4x HD Keyboard & Mouse Button Prompts (`1024x512`)**: Replaces in-game PlayStation button icons at runtime via `PS2_TEX_OVERRIDE_DIR` using 100% original sculpted keycap and mouse art (`games/jackass-pc/textures/8227bc9f97747175.png`), keeping the original PS2 ISO untouched.
- **Ergonomic PC Keyboard + Mouse Layout (`games/jackass-pc/keys.ini`)**: Left hand stays on `WASD` + `Space` + `Shift` + `Ctrl` + `Q/E/R/F`, right hand controls the right stick and primary actions on the mouse.
- **Controller Support**: Prefer PlayStation button prompts with a gamepad? Launch `Play-Jackass-PC-PS2-Controller.cmd` (or set `PS2_TEX_OVERRIDES=0`).
- **Progressive Scan (No-Interlacing) Patch**: Eliminates vertical interlacing shimmer via `games/jackass-pc/patches/SLES-54663_CA3FFDCE.pnach`.
- **DX12 & Vulkan Presets**: Ready-to-use launchers for 1080p, 1080p Fullscreen, 1080p Vulkan, 1440p/4K, Widescreen, and 30 FPS lock.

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

## Launchers

Open Launch-Jackass-PC.cmd to choose a graphics or controller preset.

- **`Play-Jackass-PC-1080p.cmd`** — Recommended default (3x scale, DX12, Widescreen, 4x HD PC prompts).
- **`Play-Jackass-PC-1080p-Fullscreen.cmd`** — 1080p Fullscreen with DX12.
- **`Play-Jackass-PC-1080p-Vulkan.cmd`** — 1080p with Vulkan hardware renderer.
- **`Play-Jackass-PC-1440p-4K.cmd`** — 4x internal resolution (1440p/4K).
- **`Play-Jackass-PC-30fps-Cap.cmd`** — Locked 30 FPS pacing.
- **`Play-Jackass-PC-PS2-Controller.cmd`** — Original PlayStation button prompts for gamepad users.

## Customizing PC Button Prompts

All PC prompt icons are generated from scratch by a zero-dependency pure-Python script:

```bash
python scripts/generate_pc_prompts.py
```

Edit `scripts/generate_pc_prompts.py` to customize colors, labels, or key bindings, then re-run it to regenerate `games/jackass-pc/textures/8227bc9f97747175.png` and `textures_index.tsv`.
