#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Remplace l'icone d'un .exe Windows par un .ico, via les APIs Win32
(BeginUpdateResource / UpdateResource / EndUpdateResource) appelees avec
ctypes. Pure Python, sans dependance externe.

Usage:
  python build_scripts/replace_exe_icon.py [exe_path] [ico_path]

Defaults:
  exe_path = dist/WARP.exe
  ico_path = assets/icon.ico
"""

from __future__ import annotations

import ctypes
import struct
import sys
from ctypes import wintypes
from pathlib import Path

# ---------------------------------------------------------------------------
# Constantes Win32
# ---------------------------------------------------------------------------
RT_ICON = 3
RT_GROUP_ICON = 14
LANG_NEUTRAL = 0

# Win32 API
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

# BeginUpdateResourceW
kernel32.BeginUpdateResourceW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL]
kernel32.BeginUpdateResourceW.restype = wintypes.HANDLE

# UpdateResourceW
kernel32.UpdateResourceW.argtypes = [
    wintypes.HANDLE,
    wintypes.LPCWSTR,  # lpType
    wintypes.LPCWSTR,  # lpName
    wintypes.WORD,     # wLanguage
    ctypes.c_void_p,   # lpData
    wintypes.DWORD,    # cbData
]
kernel32.UpdateResourceW.restype = wintypes.BOOL

# EndUpdateResourceW
kernel32.EndUpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.BOOL]
kernel32.EndUpdateResourceW.restype = wintypes.BOOL

def MAKEINTRESOURCE(i: int):
    """Convertit un entier en LPCWSTR pour Win32 API (MAKEINTRESOURCEW)."""
    return ctypes.cast(ctypes.c_void_p(i & 0xFFFF), wintypes.LPCWSTR)


# ---------------------------------------------------------------------------
# Parsing manuel de la table de ressources d'un PE (sans callback ctypes,
# qui crashe sous Python 3.14 avec WINFUNCTYPE).
# ---------------------------------------------------------------------------
def _parse_pe_resources(exe_bytes: bytes):
    """Retourne {RT_TYPE: [name_or_id, ...]} pour les ressources de l'EXE.
    name_or_id est soit un str (nom string) soit un int (ID).
    Si la section .rsrc est absente, retourne {}.
    """
    # DOS header
    if len(exe_bytes) < 0x40 or exe_bytes[:2] != b"MZ":
        return {}
    e_lfanew = struct.unpack_from("<I", exe_bytes, 0x3C)[0]
    if e_lfanew + 24 > len(exe_bytes) or exe_bytes[e_lfanew : e_lfanew + 4] != b"PE\0\0":
        return {}

    # COFF header (4 bytes signature already consumed)
    coff_off = e_lfanew + 4
    (machine, num_sections, _ts, _sym_off, _num_sym, opt_size, _chars) = (
        struct.unpack_from("<HHIIIHH", exe_bytes, coff_off)
    )
    opt_off = coff_off + 20
    sections_off = opt_off + opt_size

    # Lire les sections, trouver .rsrc
    rsrc_va = rsrc_raw = rsrc_size = None
    for i in range(num_sections):
        s_off = sections_off + i * 40
        name = exe_bytes[s_off : s_off + 8].rstrip(b"\x00").decode("ascii", "replace")
        v_size, v_addr, raw_size, raw_ptr = struct.unpack_from(
            "<IIII", exe_bytes, s_off + 8
        )
        if name == ".rsrc":
            rsrc_va = v_addr
            rsrc_raw = raw_ptr
            rsrc_size = raw_size
            break
    if rsrc_va is None:
        return {}

    # Helpers de traversee de IMAGE_RESOURCE_DIRECTORY
    def read_dir(rva: int):
        """Lit un IMAGE_RESOURCE_DIRECTORY a un offset relatif au debut de .rsrc.
        Retourne (named_entries, id_entries) sous forme de listes de
        (name_or_id, entry_data_offset, is_subdir).
        """
        off = rsrc_raw + rva
        # Header: 12 bytes deja, puis 4 bytes (NumberOfNamedEntries, NumberOfIdEntries)
        named_n, id_n = struct.unpack_from("<HH", exe_bytes, off + 12)
        entries = []
        e_off = off + 16
        for _ in range(named_n + id_n):
            name_field, data_field = struct.unpack_from("<II", exe_bytes, e_off)
            is_named = bool(name_field & 0x80000000)
            is_subdir = bool(data_field & 0x80000000)
            entry_data = data_field & 0x7FFFFFFF
            if is_named:
                # Lire la string a (name_field & 0x7FFFFFFF) dans .rsrc
                s_off = rsrc_raw + (name_field & 0x7FFFFFFF)
                length = struct.unpack_from("<H", exe_bytes, s_off)[0]
                name_bytes = exe_bytes[s_off + 2 : s_off + 2 + length * 2]
                name = name_bytes.decode("utf-16-le", errors="replace")
                entries.append((name, entry_data, is_subdir))
            else:
                entries.append((int(name_field), entry_data, is_subdir))
            e_off += 8
        return entries

    # Niveau 1: types
    types_entries = read_dir(0)
    result: dict = {}
    for type_name, data_off, is_subdir in types_entries:
        if not is_subdir:
            continue
        # Niveau 2: noms (des ressources de ce type)
        names_entries = read_dir(data_off)
        names: list = []
        for name, _d, _is_sub in names_entries:
            names.append(name)
        result[type_name] = names
    return result


def get_existing_icon_resources(exe_path: str) -> tuple[list, list]:
    """Retourne (group_icon_names, icon_names) - sans utiliser de callback ctypes."""
    data = Path(exe_path).read_bytes()
    table = _parse_pe_resources(data)
    return table.get(RT_GROUP_ICON, []), table.get(RT_ICON, [])


def _compute_pe_overlay_offset(exe_bytes: bytes) -> int | None:
    """Retourne l'offset de fin de la derniere section PE (debut de l'overlay).

    Pour les EXE PyInstaller --onefile, le payload (CArchive avec tous les
    fichiers Python) est colle en overlay APRES les sections PE. UpdateResource
    tronque cet overlay; il faut le sauvegarder et le reappliquer.

    Retourne None si l'EXE n'est pas un PE valide.
    """
    if len(exe_bytes) < 0x40 or exe_bytes[:2] != b"MZ":
        return None
    e_lfanew = struct.unpack_from("<I", exe_bytes, 0x3C)[0]
    if e_lfanew + 24 > len(exe_bytes) or exe_bytes[e_lfanew : e_lfanew + 4] != b"PE\0\0":
        return None
    coff_off = e_lfanew + 4
    (_machine, num_sections, _ts, _sym_off, _num_sym, opt_size, _chars) = (
        struct.unpack_from("<HHIIIHH", exe_bytes, coff_off)
    )
    sections_off = coff_off + 20 + opt_size
    end_of_pe = 0
    for i in range(num_sections):
        s_off = sections_off + i * 40
        _v_size, _v_addr, raw_size, raw_ptr = struct.unpack_from(
            "<IIII", exe_bytes, s_off + 8
        )
        if raw_size and raw_ptr:
            end = raw_ptr + raw_size
            if end > end_of_pe:
                end_of_pe = end
    return end_of_pe


# ---------------------------------------------------------------------------
# Parsing du fichier .ico
# ---------------------------------------------------------------------------
def parse_ico(ico_bytes: bytes) -> list:
    """Parse un fichier .ico et retourne la liste des entrees:
    [{width, height, colors, reserved, planes, bitcount, data: bytes}, ...]
    """
    if len(ico_bytes) < 6:
        raise ValueError("ICO file too small")
    reserved, type_, count = struct.unpack("<HHH", ico_bytes[0:6])
    if reserved != 0 or type_ != 1:
        raise ValueError("Not a valid ICO file")
    if count == 0:
        raise ValueError("ICO file contains no images")

    entries = []
    for i in range(count):
        off = 6 + i * 16
        e = ico_bytes[off : off + 16]
        # ICONDIRENTRY: BYTE w, BYTE h, BYTE colorCount, BYTE reserved,
        #               WORD planes, WORD bitCount, DWORD bytesInRes, DWORD imageOffset
        w, h, cc, rsv, planes, bc, bytes_in_res, img_offset = struct.unpack(
            "<BBBBHHII", e
        )
        data = ico_bytes[img_offset : img_offset + bytes_in_res]
        if len(data) != bytes_in_res:
            raise ValueError(
                f"Truncated ICO entry {i}: expected {bytes_in_res} bytes, got {len(data)}"
            )
        entries.append(
            dict(
                width=w,
                height=h,
                colors=cc,
                reserved=rsv,
                planes=planes,
                bitcount=bc,
                data=data,
            )
        )
    return entries


def build_group_icon(entries: list) -> bytes:
    """Construit un blob RT_GROUP_ICON (GRPICONDIR + GRPICONDIRENTRY[]).
    Les entrees doivent avoir un 'id' WORD pour pointer vers les RT_ICON.
    """
    out = bytearray()
    out += struct.pack("<HHH", 0, 1, len(entries))
    for e in entries:
        # GRPICONDIRENTRY = 14 bytes: w, h, cc, rsv, planes, bc, bytesInRes, id (WORD)
        out += struct.pack(
            "<BBBBHHIH",
            e["width"],
            e["height"],
            e["colors"],
            e["reserved"],
            e["planes"],
            e["bitcount"],
            len(e["data"]),
            e["id"],
        )
    return bytes(out)


# ---------------------------------------------------------------------------
# Helpers UpdateResource
# ---------------------------------------------------------------------------
def _name_arg(name):
    """Convertit un nom (int ou str) en LPCWSTR pour UpdateResourceW."""
    if isinstance(name, int):
        return MAKEINTRESOURCE(name)
    return ctypes.c_wchar_p(name)


def update_resource(handle, res_type, name, data: bytes | None) -> None:
    """Wrapper UpdateResourceW. data=None efface la ressource."""
    type_arg = MAKEINTRESOURCE(res_type) if isinstance(res_type, int) else res_type
    name_arg = _name_arg(name)
    if data is None:
        ok = kernel32.UpdateResourceW(handle, type_arg, name_arg, LANG_NEUTRAL, None, 0)
    else:
        buf = ctypes.create_string_buffer(data, len(data))
        ok = kernel32.UpdateResourceW(
            handle,
            type_arg,
            name_arg,
            LANG_NEUTRAL,
            ctypes.cast(buf, ctypes.c_void_p),
            len(data),
        )
    if not ok:
        err = ctypes.get_last_error()
        kind = "delete" if data is None else "update"
        raise OSError(
            f"UpdateResourceW {kind} failed (type={res_type}, name={name!r}): "
            f"WinError {err}"
        )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def replace_exe_icon(exe_path: str, ico_path: str) -> None:
    exe_path = str(Path(exe_path).resolve())
    ico_path = str(Path(ico_path).resolve())

    print(f"[*] Cible : {exe_path}")
    print(f"[*] Source: {ico_path}")

    ico_bytes = Path(ico_path).read_bytes()
    entries = parse_ico(ico_bytes)
    print(f"[*] {len(entries)} images dans le .ico:")
    for e in entries:
        w = e["width"] or 256
        h = e["height"] or 256
        print(f"      - {w:>3}x{h:<3} {e['bitcount']:>2}bpp  {len(e['data']):>6} bytes")

    # Lister les ressources existantes en parsant directement le PE
    # (les callbacks ctypes crashent sous Python 3.14)
    print("[*] Enumeration des ressources d'icone existantes (parsing PE)...")
    try:
        existing_groups, existing_icons = get_existing_icon_resources(exe_path)
    except Exception as exc:
        print(f"    ! Avertissement: {exc}")
        existing_groups, existing_icons = [], []
    print(f"      RT_GROUP_ICON existants: {existing_groups}")
    print(f"      RT_ICON existants      : {existing_icons}")

    # Choisir un nom de groupe: reutiliser le premier existant (souvent 1 ou
    # "MAINICON"); sinon utiliser ID=1.
    if existing_groups:
        group_name = existing_groups[0]
    else:
        group_name = 1
    print(f"[*] Nom du RT_GROUP_ICON cible: {group_name!r}")

    # IDs sequentiels pour les nouvelles RT_ICON: 1..N
    for i, e in enumerate(entries, start=1):
        e["id"] = i
    new_icon_ids = {e["id"] for e in entries}

    # Calculer les IDs a effacer (ceux de l'exe qu'on n'utilisera pas)
    icons_to_delete = []
    for name in existing_icons:
        if isinstance(name, int):
            if name not in new_icon_ids:
                icons_to_delete.append(name)
        else:
            icons_to_delete.append(name)
    print(f"[*] Anciennes RT_ICON a supprimer: {icons_to_delete}")

    # Anciens groupes a supprimer (ceux qu'on ne reecrit pas)
    groups_to_delete = [g for g in existing_groups if g != group_name]
    print(f"[*] Anciens RT_GROUP_ICON a supprimer: {groups_to_delete}")

    print("[*] BeginUpdateResource (preserve les autres ressources)...")
    handle = kernel32.BeginUpdateResourceW(exe_path, False)
    if not handle:
        err = ctypes.get_last_error()
        raise OSError(f"BeginUpdateResourceW failed: WinError {err}")

    try:
        # 1) Supprimer les anciens RT_ICON inutiles
        for name in icons_to_delete:
            update_resource(handle, RT_ICON, name, None)
            print(f"    - RT_ICON {name!r}: supprime")

        # 2) Supprimer les anciens groupes en trop
        for g in groups_to_delete:
            update_resource(handle, RT_GROUP_ICON, g, None)
            print(f"    - RT_GROUP_ICON {g!r}: supprime")

        # 3) Ecrire les nouveaux RT_ICON (IDs 1..N)
        for e in entries:
            update_resource(handle, RT_ICON, e["id"], e["data"])
            w = e["width"] or 256
            h = e["height"] or 256
            print(f"    + RT_ICON id={e['id']:>2}  {w:>3}x{h:<3}  ecrit")

        # 4) Ecrire le RT_GROUP_ICON (sous le nom existant ou ID=1)
        group_blob = build_group_icon(entries)
        update_resource(handle, RT_GROUP_ICON, group_name, group_blob)
        print(f"    + RT_GROUP_ICON {group_name!r}: ecrit ({len(group_blob)} bytes)")

        # 5) Commit
        print("[*] EndUpdateResource (commit)...")
        ok = kernel32.EndUpdateResourceW(handle, False)
        if not ok:
            err = ctypes.get_last_error()
            raise OSError(f"EndUpdateResourceW failed: WinError {err}")
    except Exception:
        # Annuler les changements
        kernel32.EndUpdateResourceW(handle, True)
        raise

    print("[OK] Icone remplacee avec succes.")


def replace_exe_icon_safely(exe_path: Path, ico_path: Path) -> None:
    """Travaille sur une copie temporaire, puis swappe l'original.

    Contourne deux problemes:
      1) Verrous de lecture (Defender / indexeur) sur l'EXE original ->
         BeginUpdateResource peut echouer avec ERROR_OPEN_FAILED. On travaille
         sur une copie pour ne pas s'y heurter.
      2) PyInstaller --onefile colle un payload (CArchive Python) en overlay
         APRES les sections PE. UpdateResource tronque cet overlay et casse
         l'EXE. On extrait l'overlay AVANT, et on le re-attache APRES.
    """
    import os
    import shutil
    import time

    exe_path = exe_path.resolve()
    tmp_path = exe_path.with_name(exe_path.stem + ".__icontmp__" + exe_path.suffix)
    old_path = exe_path.with_name(exe_path.stem + ".__iconold__" + exe_path.suffix)

    if tmp_path.exists():
        tmp_path.unlink()
    if old_path.exists():
        old_path.unlink()

    # 1) Lire l'EXE original et extraire l'overlay (s'il existe)
    print("[*] Lecture de l'EXE et extraction de l'overlay PyInstaller...")
    original_bytes = exe_path.read_bytes()
    overlay_offset = _compute_pe_overlay_offset(original_bytes)
    if overlay_offset is None:
        raise OSError(f"{exe_path}: pas un PE Windows valide")
    overlay = original_bytes[overlay_offset:]
    pe_only_size = overlay_offset
    print(
        f"      Taille EXE total: {len(original_bytes):,} octets"
    )
    print(
        f"      Fin des sections PE: {pe_only_size:,} octets "
        f"(overlay = {len(overlay):,} octets)"
    )

    # 2) Copier la copie temporaire
    print(f"[*] Copie temporaire: {tmp_path.name}")
    shutil.copy2(str(exe_path), str(tmp_path))

    # 3) Mettre a jour les ressources sur la copie (tronquera l'overlay)
    replace_exe_icon(str(tmp_path), str(ico_path))

    # 4) Verifier si UpdateResource a tronque l'overlay; si oui, le reappliquer
    if overlay:
        with open(tmp_path, "rb") as f:
            tmp_size = f.seek(0, 2)
        # On detecte la troncature en cherchant la presence du dernier byte
        # significatif de l'overlay (signature PyInstaller "MEI\014\013\012\013\016"
        # se trouve generalement pres de la fin).
        # Plus simple: si la taille du tmp < taille originale moins overlay, append
        new_overlay_offset = _compute_pe_overlay_offset(Path(tmp_path).read_bytes())
        new_overlay_present = (
            new_overlay_offset is not None and tmp_size > new_overlay_offset
        )
        if not new_overlay_present:
            print(
                f"[*] Overlay tronque par UpdateResource: re-attachement de "
                f"{len(overlay):,} octets..."
            )
            with open(tmp_path, "ab") as f:
                f.write(overlay)
            with open(tmp_path, "rb") as f:
                new_size = f.seek(0, 2)
            print(f"      Nouvelle taille: {new_size:,} octets")
        else:
            print("[*] L'overlay est deja present dans le fichier modifie.")

    # 5) Swap atomique
    print("[*] Swap (rename original -> .__iconold__, tmp -> original)...")
    last_err: Exception | None = None
    for attempt in range(1, 11):
        try:
            os.replace(str(exe_path), str(old_path))
            os.replace(str(tmp_path), str(exe_path))
            last_err = None
            break
        except OSError as exc:
            last_err = exc
            print(f"    ! tentative {attempt}: {exc}; retry dans 2s...")
            time.sleep(2)
    if last_err is not None:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise last_err

    try:
        old_path.unlink()
        print(f"[*] Ancien EXE supprime ({old_path.name}).")
    except OSError as exc:
        print(f"    ! impossible de supprimer {old_path.name}: {exc}")
        print(f"      (vous pouvez le supprimer manuellement plus tard)")


def main() -> int:
    args = sys.argv[1:]
    repo_root = Path(__file__).resolve().parent.parent
    exe = Path(args[0]) if len(args) >= 1 else repo_root / "dist" / "WARP.exe"
    ico = Path(args[1]) if len(args) >= 2 else repo_root / "assets" / "icon.ico"

    if not exe.exists():
        print(f"[X] EXE introuvable: {exe}", file=sys.stderr)
        return 2
    if not ico.exists():
        print(f"[X] ICO introuvable: {ico}", file=sys.stderr)
        return 2

    try:
        replace_exe_icon_safely(exe, ico)
    except OSError as exc:
        print(f"[X] Echec: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
