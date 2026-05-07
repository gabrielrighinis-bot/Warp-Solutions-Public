#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genere `assets/version_info.txt` au format VERSIONINFO PyInstaller, en
synchronisation avec `config/config.json`.

Pourquoi ce fichier est crucial pour la mise a jour automatique des icones:
================================================================================
Windows met en cache les icones d'un .exe en utilisant comme cle:
  (chemin, taille, mtime, FileVersion).
Si vous redistribuez un .exe **au meme chemin** avec une **nouvelle icone**
mais **le meme FileVersion**, l'Explorer (et la barre des taches) peut
continuer a afficher l'ancienne icone en cache jusqu'au prochain reboot.

En bumpant `app_version` dans `config.json`, FileVersion change dans le PE,
ce qui force Windows a invalider son cache et a charger la nouvelle icone.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "config.json"
OUT_PATH = ROOT / "assets" / "version_info.txt"


def parse_version(s: str) -> tuple[int, int, int, int]:
    """Convertit '1.1.0-PHASE3' ou '1.1.0' en (1, 1, 0, 0)."""
    # Garde uniquement la partie numerique avant le premier '-' ou '+' (SemVer)
    base = re.split(r"[-+]", s, maxsplit=1)[0]
    parts = [int(x) for x in base.split(".") if x.isdigit()]
    while len(parts) < 4:
        parts.append(0)
    return tuple(parts[:4])  # type: ignore[return-value]


def make_version_info(
    version: tuple[int, int, int, int],
    version_str: str,
    company: str,
    product: str,
    description: str,
    file_name: str = "WARP.exe",
    copyright_str: str = "",
) -> str:
    """Construit le contenu d'un fichier `version_info.txt` PyInstaller.

    Doc PyInstaller: https://pyinstaller.org/en/stable/spec-files.html#using-version-info
    Le fichier est interprete pour produire la ressource VS_VERSION_INFO du PE.
    """
    v = version
    return f"""# UTF-8
# PyInstaller VERSIONINFO file (genere automatiquement, voir
# assets/generate_version_info.py). Ne pas editer a la main.

VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=({v[0]}, {v[1]}, {v[2]}, {v[3]}),
    prodvers=({v[0]}, {v[1]}, {v[2]}, {v[3]}),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          u'040904B0',
          [
            StringStruct(u'CompanyName',      u'{company}'),
            StringStruct(u'FileDescription',  u'{description}'),
            StringStruct(u'FileVersion',      u'{version_str}'),
            StringStruct(u'InternalName',     u'{product}'),
            StringStruct(u'OriginalFilename', u'{file_name}'),
            StringStruct(u'ProductName',      u'{product}'),
            StringStruct(u'ProductVersion',   u'{version_str}'),
            StringStruct(u'LegalCopyright',   u'{copyright_str}'),
          ]
        )
      ]
    ),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
"""


def main() -> int:
    if not CONFIG_PATH.exists():
        print(f"[X] config.json introuvable: {CONFIG_PATH}", file=sys.stderr)
        return 1

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    version_str = cfg.get("app_version", "1.0.0")
    version = parse_version(version_str)
    company = cfg.get("organization", "WARP solutions")
    product = cfg.get("display_name", "WARP - I Am Speed")
    description = cfg.get("description", "WARP")
    author = cfg.get("author", "")
    year = cfg.get("release_date", "")[:4] or "2026"
    copyright_str = f"(c) {year} {author or company}".strip()

    content = make_version_info(
        version=version,
        version_str=version_str,
        company=company,
        product=product,
        description=description,
        file_name="WARP.exe",
        copyright_str=copyright_str,
    )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(content, encoding="utf-8")
    print(f"[OK] {OUT_PATH.relative_to(ROOT)}")
    print(f"     FileVersion / ProductVersion: {version_str}  ({'.'.join(map(str, version))})")
    print(f"     CompanyName : {company}")
    print(f"     ProductName : {product}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
