import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows_dependencies import ensure_graphics_dependencies

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description="Build a native Windows runner from a PS2 disc image.")
parser.add_argument("iso", type=Path)
parser.add_argument("--toolchain", type=Path, default=ROOT / "tools" / "portable")
parser.add_argument("--pnach", type=Path)
parser.add_argument("--no-explore", action="store_true")
args = parser.parse_args()
TOOLCHAIN = args.toolchain.resolve()
ISO_SRC = args.iso.resolve()

NAME = "jackass-pc"
FRAMES = 3600
MAX_ROUNDS = 60

CLANGXX = TOOLCHAIN / "llvm-mingw" / "bin" / "clang++.exe"
CMAKE = TOOLCHAIN / "cmake" / "bin" / "cmake.exe"
NINJA = TOOLCHAIN / "ninja" / "ninja.exe"
PYTHON = TOOLCHAIN / "python" / "python.exe"

ENV = os.environ.copy()
ENV["PATH"] = ";".join([
    str(TOOLCHAIN / "llvm-mingw" / "bin"),
    str(TOOLCHAIN / "cmake" / "bin"),
    str(TOOLCHAIN / "ninja"),
    str(TOOLCHAIN / "python"),
    os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32"),
])


def run(cmd, cwd=ROOT, env=None, capture=False, check=True):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    res = subprocess.run(
        [str(c) for c in cmd],
        cwd=str(cwd),
        env=env or ENV,
        text=True,
        capture_output=capture,
    )
    if check and res.returncode != 0:
        if capture:
            if res.stdout:
                print(res.stdout, flush=True)
            if res.stderr:
                print(res.stderr, file=sys.stderr, flush=True)
        raise RuntimeError(f"Command failed with exit code {res.returncode}: {cmd}")
    return res


def detect_avx2():
    res = subprocess.run(
        [str(CLANGXX), "-march=native", "-dM", "-E", "-x", "c++", "-"],
        input="",
        text=True,
        capture_output=True,
        env=ENV,
    )
    if "#define __AVX2__ 1" in res.stdout:
        print("avx2: on (this PC has it): -mavx2 -ffp-contract=off", flush=True)
        return "-mavx2 -ffp-contract=off"
    print("avx2: off", flush=True)
    return ""


def parse_boot2(system_cnf_path: Path) -> str:
    text = system_cnf_path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        m = re.match(r"^\s*BOOT2\s*=\s*(.+?)\s*$", line, re.IGNORECASE)
        if m:
            boot = m.group(1).strip()
            prog = boot.split(":", 1)[-1].lstrip("\\/").split(";", 1)[0]
            return prog
    raise RuntimeError("SYSTEM.CNF has no BOOT2 line")


def normalize_token(t: str) -> str:
    if ":" in t:
        name, at = t.rsplit(":", 1)
        return f"{name}:{int(at, 16):x}"
    return f"{int(t, 16):x}"


def main():
    tools_dir = ROOT / "build" / "tools"
    game_dir = ROOT / "games" / NAME
    generated_dir = ROOT / "generated" / NAME
    runtime_dir = ROOT / "build" / "runtime-native"
    native_dir = ROOT / "build" / f"native-{NAME}"
    scripts_dir = ROOT / "scripts"

    ensure_graphics_dependencies(ROOT)
    print("== [0/6] building translator tools (eerecomp, vurecomp)", flush=True)
    run([
        CMAKE, "-S", ROOT, "-B", tools_dir, "-G", "Ninja",
        "-DCMAKE_BUILD_TYPE=Release",
        f"-DCMAKE_CXX_COMPILER={CLANGXX.as_posix()}",
        f"-DCMAKE_MAKE_PROGRAM={NINJA.as_posix()}",
        "-DCMAKE_CXX_FLAGS=",
    ])
    run([NINJA, "-C", tools_dir, "eerecomp", "vurecomp"])

    for d in [game_dir / "disc", game_dir / "vu1", game_dir / "vu0", game_dir / "shots", generated_dir]:
        d.mkdir(parents=True, exist_ok=True)

    print("== [1/6] disc", flush=True)
    iso = ISO_SRC
    run([PYTHON, "-I", scripts_dir / "disc.py", "extract", iso, game_dir / "disc", "SYSTEM.CNF"])
    program = parse_boot2(game_dir / "disc" / "SYSTEM.CNF")
    if program.upper() != "SLES_546.63":
        raise RuntimeError(f"Expected SLES_546.63, found {program}")
    run([PYTHON, "-I", scripts_dir / "disc.py", "extract", iso, game_dir / "disc", program])
    print(f"boots {program}", flush=True)

    crc_res = run([PYTHON, "-I", scripts_dir / "pnach.py", "crc", game_dir / "disc" / program], capture=True)
    print(f"CRC: {crc_res.stdout.strip()}", flush=True)

    print("== [2/6] executable", flush=True)
    elf = game_dir / "disc" / program
    if args.pnach:
        patched = game_dir / "patched" / program
        patched.parent.mkdir(parents=True, exist_ok=True)
        run([PYTHON, "-I", scripts_dir / "pnach.py", "apply", elf, patched, game_dir / "patches.txt",
             "--crc", crc_res.stdout.strip(), args.pnach.resolve()])
        elf = patched
    elf_bytes = elf.read_bytes()
    modules_args = []
    if b"SNR2" in elf_bytes or b"xff2" in elf_bytes:
        run([PYTHON, "-I", scripts_dir / "disc.py", "modules", iso, game_dir / "modules"])
        modules_args = ["--modules", str(game_dir / "modules")]

    overlays_args = []
    win_res = run([PYTHON, "-I", scripts_dir / "windows.py", "list", elf], capture=True, check=False)
    if win_res.returncode == 0 and win_res.stdout.strip():
        (game_dir / "overlays").mkdir(parents=True, exist_ok=True)
        overlays_args = ["--overlays", str(game_dir / "overlays")]
        print("code windows:", " ".join(win_res.stdout.split()), flush=True)

    entries_file = game_dir / "entries.txt"
    entries_file.touch()

    def translate():
        prog_args = []
        if (game_dir / "programs").is_dir():
            prog_args = ["--programs", str(game_dir / "programs")]
        res = run([
            tools_dir / "eerecomp.exe", elf,
            "--entries", entries_file,
            *modules_args, *overlays_args, *prog_args,
            "--out", generated_dir,
        ], capture=True)
        lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
        if lines:
            print(lines[-1], flush=True)

    print("== [3/6] machine code to C++", flush=True)
    translate()

    cxx_extra = detect_avx2()

    print("== building shared ps2runtime", flush=True)
    run([
        CMAKE, "-S", ROOT, "-B", runtime_dir, "-G", "Ninja",
        "-DCMAKE_BUILD_TYPE=Release",
        f"-DCMAKE_CXX_COMPILER={CLANGXX.as_posix()}",
        f"-DCMAKE_MAKE_PROGRAM={NINJA.as_posix()}",
        f"-DCMAKE_CXX_FLAGS={cxx_extra}",
    ])
    run([NINJA, "-C", runtime_dir, "ps2runtime"])
    runtime_lib = runtime_dir / "libps2runtime.a"

    def build_native():
        if not (native_dir / "build.ninja").exists():
            run([
                CMAKE, "-S", ROOT, "-B", native_dir, "-G", "Ninja",
                "-DCMAKE_BUILD_TYPE=Release",
                f"-DCMAKE_CXX_COMPILER={CLANGXX.as_posix()}",
                f"-DCMAKE_MAKE_PROGRAM={NINJA.as_posix()}",
                f"-DCMAKE_CXX_FLAGS={cxx_extra}",
                f"-DPS2_GENERATED={generated_dir.as_posix()}",
                f"-DPS2_RUNTIME_LIB={runtime_lib.as_posix()}",
            ])
        run([NINJA, "-C", native_dir, "ps2run"])

    if args.no_explore:
        build_native()
        print("DONE! Built:", native_dir / "ps2run.exe", flush=True)
        return

    print("== [4/6] exploring", flush=True)
    presses = ["--press", "300:start"]
    for f in range(600, FRAMES, 300):
        presses.extend(["--press", f"{f}:cross"])

    for rnd in range(1, MAX_ROUNDS + 1):
        build_native()
        print(f"[port] testing round {rnd} of at most {MAX_ROUNDS}", flush=True)
        for p in [game_dir / "misses.txt", game_dir / "explore.ps2", game_dir / "explore_ram.bin"]:
            if p.exists():
                p.unlink()

        prog_dir = game_dir / "programs"
        progs_before = sum(1 for _ in prog_dir.rglob("*") if _.is_file()) if prog_dir.is_dir() else 0

        run_env = ENV.copy()
        run_env["PS2_DUMP"] = str(game_dir / "explore_ram.bin")
        run_env["PS2_VU0_RECORD"] = str(game_dir / "vu0")
        run_env["PS2_VU_RECORD"] = str(game_dir / "vu1")

        log_path = game_dir / "explore.log"
        cmd = [
            str(native_dir / "ps2run.exe"), str(elf),
            "--disc", str(iso),
            "--misses", str(game_dir / "misses.txt"),
            "--memcard", str(game_dir / "explore.ps2"),
            "--pal",
            "--frames", str(FRAMES),
            *presses,
            "--frames-dir", str(game_dir / "shots"),
            "--frame-every", "300",
        ]
        with log_path.open("w", encoding="utf-8", errors="replace") as lf:
            proc = subprocess.run(cmd, cwd=str(ROOT), env=run_env, stdout=lf, stderr=subprocess.STDOUT)
        if proc.returncode != 0:
            print(f"[port] ps2run exited with code {proc.returncode}", flush=True)

        captured = 0
        if overlays_args and (game_dir / "explore_ram.bin").exists():
            cap_res = run([
                PYTHON, "-I", scripts_dir / "windows.py", "capture",
                elf, game_dir / "explore_ram.bin", game_dir / "overlays", game_dir / "misses.txt",
            ], capture=True, check=False)
            captured = sum(1 for ln in cap_res.stdout.splitlines() if ln.startswith("captured"))

        fetch_res = run([
            PYTHON, "-I", scripts_dir / "programs.py", "fetch",
            iso, game_dir, log_path, game_dir / "misses.txt",
        ], capture=True, check=False)
        if fetch_res.stdout.strip():
            print(fetch_res.stdout.strip(), flush=True)

        progs_after = sum(1 for _ in prog_dir.rglob("*") if _.is_file()) if prog_dir.is_dir() else 0
        started = progs_after - progs_before

        known = {normalize_token(t) for t in entries_file.read_text(encoding="utf-8").split()}
        misses_path = game_dir / "misses.txt"
        found = [normalize_token(t) for t in misses_path.read_text(encoding="utf-8").split()] if misses_path.exists() else []
        new_entries = sorted({t for t in found if t not in known})
        if new_entries:
            with entries_file.open("a", encoding="utf-8") as ef:
                for t in new_entries:
                    ef.write(t + "\n")

        reason = "ran to the end"
        for ln in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
            if ln.startswith("[ee] halted: "):
                reason = ln[len("[ee] halted: "):]
                break

        print(f"round {rnd}: {reason}, {len(new_entries)} new entry points, {captured} new window images, {started} new programs", flush=True)
        if len(new_entries) == 0 and captured == 0 and started == 0:
            break
        translate()

    print("== [5/6] vector unit programs", flush=True)
    vu1_bins = list((game_dir / "vu1").glob("*.bin"))
    vu0_bins = list((game_dir / "vu0").glob("*.bin"))
    if vu1_bins or vu0_bins:
        res = run([
            tools_dir / "vurecomp.exe", game_dir / "vu1", generated_dir,
            "--vu0-dir", game_dir / "vu0",
        ], capture=True)
        lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
        if lines:
            print(lines[-1], flush=True)
    else:
        print("none recorded", flush=True)

    print("== [6/6] final native build", flush=True)
    build_native()
    print("DONE! Built:", native_dir / "ps2run.exe", flush=True)


if __name__ == "__main__":
    main()
