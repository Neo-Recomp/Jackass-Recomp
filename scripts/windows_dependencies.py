from hashlib import file_digest
from pathlib import Path, PurePosixPath
import shutil
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZipFile


def install(root, url, digest, required, prefix=""):
    if all((root / name).is_file() for name in required):
        return
    root.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as directory:
        archive = Path(directory) / "download.zip"
        print(f"Downloading {url}", flush=True)
        with urlopen(Request(url, headers={"User-Agent": "Jackass-Recomp"}), timeout=60) as response:
            with archive.open("wb") as output:
                shutil.copyfileobj(response, output)
        with archive.open("rb") as source:
            if file_digest(source, "sha256").hexdigest() != digest:
                raise RuntimeError(f"Checksum mismatch: {url}")

        extracted = Path(directory) / "extracted"
        with ZipFile(archive) as package:
            for member in package.infolist():
                name = member.filename.replace("\\", "/")
                if member.is_dir() or not name.startswith(prefix):
                    continue
                relative = PurePosixPath(name[len(prefix):])
                if relative.is_absolute() or ".." in relative.parts or ":" in str(relative):
                    raise RuntimeError(f"Invalid archive path: {name}")
                target = extracted.joinpath(*relative.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with package.open(member) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output)
        if not all((extracted / name).is_file() for name in required):
            raise RuntimeError(f"Required files missing: {url}")
        shutil.copytree(extracted, root, dirs_exist_ok=True)


def ensure_graphics_dependencies(root):
    third_party = root / "third_party"
    install(
        third_party / "wgpu-native",
        "https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-windows-x86_64-gnu-release.zip",
        "d471e3614733c1d4ddd61bfd19868356477d0d37bf531bf8c6cb64a7f579bd2a",
        ("lib/libwgpu_native.a", "include/webgpu/wgpu.h", "include/webgpu/webgpu.h"),
    )
    install(
        third_party / "sdl2",
        "https://github.com/libsdl-org/SDL/releases/download/release-2.32.10/SDL2-devel-2.32.10-mingw.zip",
        "f15cff5fca62ec9381a016ef1d42a95c638cd72d2f226ba5781c76fe43dbd1ac",
        ("bin/SDL2.dll", "lib/libSDL2.dll.a", "include/SDL2/SDL.h"),
        prefix="SDL2-2.32.10/x86_64-w64-mingw32/",
    )
