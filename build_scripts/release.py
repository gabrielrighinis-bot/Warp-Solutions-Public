#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pipeline de release WARP (Windows)
===================================

Une commande pour produire un setup distribuable et a jour:

    python build_scripts/release.py [--bump patch|minor|major] [--version X.Y.Z]
                                    [--skip-build] [--skip-installer]

Etapes (toutes automatiques):
  1. Optionnel: bump de la version dans config/config.json
  2. Regenere les icones (assets/generate_warp_icon.py)
  3. Regenere VERSIONINFO (assets/generate_version_info.py)
  4. Build PyInstaller (.exe avec icone + VERSIONINFO embarques)
  5. Build NSIS installer (.exe d'install qui kill l'ancien processus,
     overwrite, refresh le cache d'icones Windows)
  6. Calcule les SHA-256 et met a jour dist/manifest.json
     (consomme par core/updater.py et le serveur de releases)

Pourquoi c'est suffisant pour propager les nouvelles icones aux utilisateurs:
  - Bumper la version change FileVersion dans le PE -> Windows invalide son
    cache d'icones automatiquement.
  - L'installateur tue l'ancien processus, force overwrite, rafraichit le
    cache d'icones (ie4uinit -ClearIconCache) et notifie le shell
    (SHChangeNotify) -> raccourcis bureau / barre des taches mis a jour.
  - manifest.json contient version + url + sha256 -> l'updater detecte la
    nouvelle version et lance le setup en mode silent (/S) qui applique
    tout ce qui precede.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "config.json"
DIST_DIR = ROOT / "dist"
BUILD_DIR = ROOT / "build"
ASSETS_DIR = ROOT / "assets"
NSIS_SCRIPT = ROOT / "build_scripts" / "WARP-installer.nsi"

PYTHON = sys.executable


# ---------------------------------------------------------------------------
def run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> int:
    """Execute une commande en heritant stdout/stderr."""
    print(f"\n$ {' '.join(str(c) for c in cmd)}")
    res = subprocess.run([str(c) for c in cmd], cwd=str(cwd) if cwd else None)
    if check and res.returncode != 0:
        raise SystemExit(f"[X] Commande echouee (code {res.returncode}): {cmd[0]}")
    return res.returncode


def find_nsis() -> Path | None:
    """Trouve makensis.exe sur le systeme."""
    candidates = [
        Path("C:/Program Files (x86)/NSIS/makensis.exe"),
        Path("C:/Program Files/NSIS/makensis.exe"),
    ]
    for c in candidates:
        if c.exists():
            return c
    which = shutil.which("makensis")
    return Path(which) if which else None


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
def bump_version(current: str, kind: str) -> str:
    """Bumpe une version SemVer (1.2.3 -> 1.2.4 / 1.3.0 / 2.0.0).
    Conserve un suffixe '-FOO' (ex: '-PHASE3') si present.
    """
    import re

    m = re.match(r"^(\d+)\.(\d+)\.(\d+)(.*)$", current)
    if not m:
        raise SystemExit(f"[X] Version courante invalide: {current!r}")
    major, minor, patch = int(m.group(1)), int(m.group(2)), int(m.group(3))
    suffix = m.group(4) or ""
    if kind == "patch":
        patch += 1
    elif kind == "minor":
        minor += 1
        patch = 0
    elif kind == "major":
        major += 1
        minor = 0
        patch = 0
    else:
        raise SystemExit(f"[X] kind={kind!r} invalide (patch|minor|major)")
    return f"{major}.{minor}.{patch}{suffix}"


def update_config_version(new_version: str) -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    old = cfg.get("app_version", "")
    cfg["app_version"] = new_version
    cfg["release_date"] = datetime.now().date().isoformat()
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[*] config.json: app_version {old!r} -> {new_version!r}")


# ---------------------------------------------------------------------------
def step_icons() -> None:
    print("\n========== 2. Regeneration des icones ==========")
    run([PYTHON, ASSETS_DIR / "generate_warp_icon.py"])


def step_version_info() -> None:
    print("\n========== 3. Generation de version_info.txt ==========")
    run([PYTHON, ASSETS_DIR / "generate_version_info.py"])


def ensure_pyinstaller() -> None:
    try:
        subprocess.check_call(
            [PYTHON, "-c", "import PyInstaller"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        print("[*] PyInstaller manquant, installation...")
        run([PYTHON, "-m", "pip", "install", "--upgrade", "pyinstaller"])


def step_build_exe() -> Path:
    print("\n========== 4. Build PyInstaller (.exe) ==========")
    ensure_pyinstaller()
    # Le spec est a la racine et reference assets/icon.ico + version_info.txt
    run(
        [PYTHON, "-m", "PyInstaller", "--noconfirm", "--clean", "WARP.spec"],
        cwd=ROOT,
    )
    exe = DIST_DIR / "WARP.exe"
    if not exe.exists():
        raise SystemExit("[X] dist/WARP.exe n'a pas ete cree par PyInstaller")
    size_mb = exe.stat().st_size / (1024 * 1024)
    print(f"[OK] {exe.name}: {size_mb:.1f} MB")
    return exe


def step_build_installer(version: str) -> Path | None:
    print("\n========== 5. Build NSIS installer ==========")
    nsis = find_nsis()
    if not nsis:
        print("[!] NSIS introuvable: installer non genere (pas bloquant)")
        print("    Installer NSIS: https://nsis.sourceforge.io/")
        return None
    # Passer la version via /DVERSION
    run(
        [
            str(nsis),
            "/INPUTCHARSET",
            "UTF8",
            f"/DVERSION={version}",
            str(NSIS_SCRIPT),
        ],
        cwd=ROOT,
    )
    setup = DIST_DIR / f"WARP-setup-{version}.exe"
    if not setup.exists():
        # Fallback: chercher tout WARP-setup-*.exe le plus recent
        candidates = sorted(DIST_DIR.glob("WARP-setup-*.exe"), key=lambda p: p.stat().st_mtime)
        setup = candidates[-1] if candidates else None
    if setup and setup.exists():
        size_mb = setup.stat().st_size / (1024 * 1024)
        print(f"[OK] {setup.name}: {size_mb:.1f} MB")
    return setup


def step_manifest(version: str, exe: Path, setup: Path | None) -> None:
    print("\n========== 6. Generation du manifest.json ==========")
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    manifest = {
        "latest_version": version,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "releases": {
            version: {
                "version": version,
                "date": datetime.now().date().isoformat(),
                "notes": "",
                "files": {
                    "exe": {
                        "name": exe.name,
                        "sha256": sha256_of(exe),
                        "size": exe.stat().st_size,
                    },
                },
            }
        },
        "publisher": cfg.get("organization", ""),
    }
    if setup is not None and setup.exists():
        manifest["releases"][version]["url"] = setup.name  # le serveur prefixe avec sa baseURL
        manifest["releases"][version]["files"]["setup"] = {
            "name": setup.name,
            "sha256": sha256_of(setup),
            "size": setup.stat().st_size,
        }
    out = DIST_DIR / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] {out.name}")
    print(f"     latest_version: {version}")


# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="Pipeline de release WARP")
    parser.add_argument(
        "--bump",
        choices=["patch", "minor", "major"],
        help="Incremente automatiquement la version (recommande pour un nouveau release)",
    )
    parser.add_argument(
        "--version",
        help="Version explicite (ex: 1.2.0); ignore --bump si present",
    )
    parser.add_argument("--skip-icons", action="store_true", help="Ne pas regenerer les icones")
    parser.add_argument("--skip-build", action="store_true", help="Ne pas rebuilder le .exe")
    parser.add_argument(
        "--skip-installer", action="store_true", help="Ne pas builder l'installateur NSIS"
    )
    args = parser.parse_args()

    print("=" * 70)
    print("  WARP - Pipeline de release")
    print("=" * 70)

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    current_version = cfg.get("app_version", "1.0.0")
    print(f"[*] Version courante: {current_version}")

    # 1. Determination de la nouvelle version
    if args.version:
        new_version = args.version
    elif args.bump:
        new_version = bump_version(current_version, args.bump)
    else:
        new_version = current_version

    if new_version != current_version:
        print(f"[*] Nouvelle version: {new_version}")
        update_config_version(new_version)
    else:
        print("[*] Pas de bump (utiliser --bump patch|minor|major ou --version X.Y.Z)")

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    BUILD_DIR.mkdir(parents=True, exist_ok=True)

    # 2. Icones
    if args.skip_icons:
        print("\n[*] --skip-icons: regeneration des icones sautee")
    else:
        step_icons()

    # 3. VERSIONINFO
    step_version_info()

    # 4. Build .exe
    if args.skip_build:
        print("\n[*] --skip-build: rebuild du .exe saute")
        exe_path = DIST_DIR / "WARP.exe"
        if not exe_path.exists():
            raise SystemExit("[X] dist/WARP.exe absent et --skip-build")
    else:
        exe_path = step_build_exe()

    # 5. Installateur NSIS
    setup_path: Path | None = None
    if args.skip_installer:
        print("\n[*] --skip-installer: build NSIS saute")
    else:
        setup_path = step_build_installer(new_version)

    # 6. Manifest
    step_manifest(new_version, exe_path, setup_path)

    print("\n" + "=" * 70)
    print("  RELEASE TERMINEE")
    print("=" * 70)
    print(f"  Version : {new_version}")
    print(f"  EXE     : {exe_path}")
    if setup_path:
        print(f"  Setup   : {setup_path}")
    print(f"  Manifest: {DIST_DIR / 'manifest.json'}")
    print()
    print("Prochaines etapes pour distribuer:")
    print("  1. Tester le setup en local (double-cliquer sur le WARP-setup-*.exe)")
    print("  2. Uploader le setup + manifest.json sur votre serveur de releases")
    print("     (l'URL est definie dans config.json -> release_server.url)")
    print("  3. Les utilisateurs avec auto_update_enabled=true recevront la mise a")
    print("     jour automatiquement au prochain demarrage (cf. core/updater.py).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
