import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\MathP\Desktop\Recomps\The Jackass\recomp-pc-20261219")
TOOLCHAIN = Path(r"C:\Users\MathP\Desktop\Recomps\The Godfather\Projeto\ps2-native-recomp\tools\portable")
NAME = "jackass-pc"

NINJA = TOOLCHAIN / "ninja" / "ninja.exe"
ENV = os.environ.copy()
ENV["PATH"] = ";".join([
    str(TOOLCHAIN / "llvm-mingw" / "bin"),
    str(TOOLCHAIN / "cmake" / "bin"),
    str(TOOLCHAIN / "ninja"),
    str(TOOLCHAIN / "python"),
    os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32"),
])


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    res = subprocess.run([str(c) for c in cmd], cwd=str(ROOT), env=ENV)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed with exit code {res.returncode}")


def main():
    tools_dir = ROOT / "build" / "tools"
    game_dir = ROOT / "games" / NAME
    generated_dir = ROOT / "generated" / NAME
    native_dir = ROOT / "build" / f"native-{NAME}"

    vu1_dir = game_dir / "vu1"
    vu0_dir = game_dir / "vu0"
    vu1_bins = list(vu1_dir.glob("*.bin")) if vu1_dir.exists() else []
    vu0_bins = list(vu0_dir.glob("*.bin")) if vu0_dir.exists() else []

    print(f"Encontrados {len(vu1_bins)} arquivos VU1 e {len(vu0_bins)} arquivos VU0.", flush=True)
    if vu1_bins or vu0_bins:
        run([
            tools_dir / "vurecomp.exe", vu1_dir, generated_dir,
            "--vu0-dir", vu0_dir,
        ])
    else:
        print("Nenhum programa VU gravado ainda. Jogue algumas fases primeiro!", flush=True)
        return

    print("Recompilando runtime (libps2runtime.a)...", flush=True)
    run([NINJA, "-C", ROOT / "build" / "runtime-native", "ps2runtime"])

    print("Recompilando ps2run.exe com os novos programas VU...", flush=True)
    run([NINJA, "-C", native_dir, "ps2run"])
    print("Concluido! ps2run.exe atualizado com o runtime e os programas VU de gameplay.", flush=True)


if __name__ == "__main__":
    main()
