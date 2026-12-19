import os
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Users\MathP\Desktop\Recomps\The Jackass\recomp-pc-20261219")
TOOLCHAIN = Path(r"C:\Users\MathP\Desktop\Recomps\The Godfather\Projeto\ps2-native-recomp\tools\portable")
NAME = "jackass-pc"

PYTHON = TOOLCHAIN / "python" / "python.exe"
NINJA = TOOLCHAIN / "ninja" / "ninja.exe"

ENV = os.environ.copy()
ENV["PATH"] = ";".join([
    str(TOOLCHAIN / "llvm-mingw" / "bin"),
    str(TOOLCHAIN / "cmake" / "bin"),
    str(TOOLCHAIN / "ninja"),
    str(TOOLCHAIN / "python"),
    os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32"),
])


def run(cmd, capture=False):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    res = subprocess.run([str(c) for c in cmd], cwd=str(ROOT), env=ENV, text=True, capture_output=capture)
    if res.returncode != 0:
        if capture:
            print(res.stdout)
            print(res.stderr)
        raise RuntimeError(f"Failed ({res.returncode}): {cmd}")
    return res


def main():
    game_dir = ROOT / "games" / NAME
    patched_dir = game_dir / "patched"
    patched_dir.mkdir(parents=True, exist_ok=True)
    elf_in = game_dir / "disc" / "SLES_546.63"
    elf_out = patched_dir / "SLES_546.63"
    patches_txt = game_dir / "patches.txt"
    pnach_file = game_dir / "patches" / "SLES-54663_CA3FFDCE.pnach"

    print("== [1] Applying No-Interlacing .pnach", flush=True)
    run([
        PYTHON, "-I", ROOT / "scripts" / "pnach.py", "apply",
        elf_in, elf_out, patches_txt,
        "--section", "No-Interlacing",
        "--crc", "CA3FFDCE",
        pnach_file,
    ])

    print("== [2] Re-translating patched ELF with eerecomp", flush=True)
    run([
        ROOT / "build" / "tools" / "eerecomp.exe", elf_out,
        "--entries", game_dir / "entries.txt",
        "--out", ROOT / "generated" / NAME,
    ])

    print("== [3] Incremental rebuild of ps2run.exe", flush=True)
    run([NINJA, "-C", ROOT / "build" / f"native-{NAME}", "ps2run"])

    print("== [4] Verifying No-Interlacing boot (--pal, 120 frames)", flush=True)
    res_pal = run([
        ROOT / "build" / f"native-{NAME}" / "ps2run.exe", elf_out,
        "--disc", game_dir / "disc.iso",
        "--memcard", game_dir / "explore.ps2",
        "--pal", "--frames", "120",
    ], capture=True)
    for ln in (res_pal.stdout + "\n" + res_pal.stderr).splitlines():
        if any(k in ln for k in ("[gs] SetGsCrt", "[ee] stopped", "[ee] halted", "[vu] compiled")):
            print("  PAL:", ln, flush=True)

    print("== [5] Verifying 60 Hz boot (--ntsc, 120 frames)", flush=True)
    res_ntsc = run([
        ROOT / "build" / f"native-{NAME}" / "ps2run.exe", elf_out,
        "--disc", game_dir / "disc.iso",
        "--memcard", game_dir / "explore.ps2",
        "--ntsc", "--frames", "120",
    ], capture=True)
    for ln in (res_ntsc.stdout + "\n" + res_ntsc.stderr).splitlines():
        if any(k in ln for k in ("[gs] SetGsCrt", "[ee] stopped", "[ee] halted", "[vu] compiled")):
            print("  NTSC:", ln, flush=True)


if __name__ == "__main__":
    main()
