"""Quick verifier: extract RT_ICON resources from dist/WARP.exe and check sizes."""
import struct
from pathlib import Path

data = Path("dist/WARP.exe").read_bytes()
rsrc_raw = 277504

sections = [
    (0x1000,   181392, 1024,    181760),
    (0x2e000,  80744,  182784,  80896),
    (0x42000,  20656,  263680,  3584),
    (0x48000,  9228,   267264,  9728),
    (0x4b000,  256,    276992,  512),
    (0x4c000,  49068,  277504,  49152),
    (0x58000,  1908,   326656,  2048),
]


def rva_to_offset(rva):
    for va, vs, rp, rs in sections:
        if va <= rva < va + max(vs, rs):
            return rp + (rva - va)
    return None


def read_dir(rva_in_rsrc):
    off = rsrc_raw + rva_in_rsrc
    named_n, id_n = struct.unpack_from("<HH", data, off + 12)
    out = []
    for k in range(named_n + id_n):
        e_off = off + 16 + k * 8
        name_field, data_field = struct.unpack_from("<II", data, e_off)
        is_named = bool(name_field & 0x80000000)
        is_subdir = bool(data_field & 0x80000000)
        out.append((name_field, data_field & 0x7FFFFFFF, is_subdir, is_named))
    return out


RT_ICON = 3
extracted = []
for tname_field, t_off, is_sub, _ in read_dir(0):
    if (tname_field & 0x7FFFFFFF) == RT_ICON and is_sub:
        for nname, n_off, n_sub, _ in read_dir(t_off):
            for lname, l_off, l_sub, _ in read_dir(n_off):
                entry_off = rsrc_raw + l_off
                rva, size, _cp, _rs = struct.unpack_from("<IIII", data, entry_off)
                file_off = rva_to_offset(rva)
                if file_off is None:
                    continue
                icon_data = data[file_off:file_off + size]
                bi_w = struct.unpack_from("<I", icon_data, 4)[0]
                bi_h = struct.unpack_from("<I", icon_data, 8)[0]
                real_h = bi_h // 2
                extracted.append((nname & 0xFFFF, bi_w, real_h, size))
                break
        break

print(f"Total icons in EXE: {len(extracted)}")
expected = [(1, 16, 16), (2, 24, 24), (3, 32, 32), (4, 48, 48), (5, 64, 64), (6, 128, 128), (7, 256, 256)]
all_ok = True
for (eid, ew, eh, es), (xid, xw, xh) in zip(extracted, expected):
    ok = (eid == xid and ew == xw and eh == xh)
    status = "OK" if ok else f"MISMATCH (expected {xw}x{xh})"
    print(f"  id={eid}  {ew}x{eh}  {es:>6} bytes  {status}")
    if not ok:
        all_ok = False

print()
print("RESULT:", "ALL ICONS MATCH" if all_ok else "MISMATCH DETECTED")
