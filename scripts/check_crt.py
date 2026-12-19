import struct
from pathlib import Path

data = Path(r"C:\Users\MathP\Desktop\Recomps\The Jackass\recomp-pc-20261219\games\jackass-pc\disc\SLES_546.63").read_bytes()
base = 0x100000
foff = 0x80

for start, end in [(0x1B3DF0, 0x1B3E18), (0x1B3E38, 0x1B3E90)]:
    print(f"--- {start:08X}..{end:08X} ---")
    for addr in range(start, end, 4):
        word, = struct.unpack_from("<I", data, foff + (addr - base))
        print(f"  {addr:08X}: {word:08X}")
