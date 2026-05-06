#!/usr/bin/env python3
"""
Script de build pour macOS - CrÃ©e une image DMG (.dmg)
Utilise PyInstaller pour compiler interface.py et create-dmg pour le packaging
"""

import os
import sys
import json
import subprocess
import shutil
from pathlib import Path
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
DIST_DIR = PROJECT_ROOT / "dist"
BUILD_DIR = PROJECT_ROOT / "build"
ASSETS_DIR = PROJECT_ROOT / "assets"

# Charger la version depuis config.json
def load_version():
    config_path = PROJECT_ROOT / "config" / "config.json"
    if config_path.exists():
        try:
            with open(config_path) as f:
                config = json.load(f)
                return config.get("app_version", "1.0.0")
        except:
            return "1.0.0"
    return "1.0.0"

VERSION = load_version()
APP_NAME = "WARP"
DISPLAY_NAME = "WARP - I Am Speed"

# Chemins
INTERFACE_FILE = PROJECT_ROOT / "src" / "frontend" / "interface.py"
CONFIG_FILE = PROJECT_ROOT / "config" / "config.json"
ICON_FILE = ASSETS_DIR / "icon.ico"
TEMPLATE_FILE = PROJECT_ROOT / "templates" / "template.html"

print("ðŸŽ WARP Build for macOS")
print("="*70)
print(f"Version: {VERSION}")
print(f"App Name: {APP_NAME}")
print(f"Display Name: {DISPLAY_NAME}")
print("="*70)

# ============================================================================
# Ã‰TAPE 1: VÃ‰RIFIER LES DÃ‰PENDANCES
# ============================================================================

print("\nâœ“ Ã‰TAPE 1: VÃ©rification des dÃ©pendances...")

# VÃ©rifier que nous sommes sur macOS
if sys.platform != "darwin":
    print("âŒ Ce script doit Ãªtre exÃ©cutÃ© sur macOS")
    print(f"   Plateforme dÃ©tectÃ©e: {sys.platform}")
    sys.exit(1)

print("  âœ“ Plateforme: macOS")

# VÃ©rifier les dÃ©pendances
try:
    __import__("PyInstaller")
    print("  âœ“ PyInstaller installÃ©")
except ImportError:
    print("  âœ— PyInstaller non installÃ©")
    print("     Installer: pip install PyInstaller")
    sys.exit(1)

# VÃ©rifier create-dmg
create_dmg_path = shutil.which("create-dmg")
if not create_dmg_path:
    print("  âš ï¸  create-dmg non trouvÃ©")
    print("     Installation: npm install -g create-dmg")
else:
    print("  âœ“ create-dmg trouvÃ©")

# VÃ©rifier les fichiers source
for name, path in [("config/config.json", CONFIG_FILE), ("src/frontend/interface.py", INTERFACE_FILE)]:
    if path.exists():
        print(f"  âœ“ {name} trouvÃ©")
    else:
        print(f"  âœ— {name} manquant")
        sys.exit(1)

# ============================================================================
# Ã‰TAPE 2: NETTOYER LES ANCIENS BUILDS
# ============================================================================

print("\nâœ“ Ã‰TAPE 2: Nettoyage des anciens builds...")

for directory in [DIST_DIR, BUILD_DIR]:
    if directory.exists():
        print(f"  Suppression: {directory}")
        shutil.rmtree(directory)

DIST_DIR.mkdir(parents=True, exist_ok=True)
BUILD_DIR.mkdir(parents=True, exist_ok=True)
print("  âœ“ RÃ©pertoires de build crÃ©Ã©s")

# ============================================================================
# Ã‰TAPE 3: COMPILER AVEC PYINSTALLER
# ============================================================================

print("\nâœ“ Ã‰TAPE 3: Compilation avec PyInstaller...")

# CrÃ©er un fichier .icns depuis le PNG (macOS doit le faire)
# Pour l'instant, utiliser le PNG directement (PyInstaller peut s'adapter)

pyinstaller_args = [
    "pyinstaller",
    "--onefile",
    "--windowed",
    f"--add-data={CONFIG_FILE}:.",
    f"--add-data={TEMPLATE_FILE}:.",
    f"--name={APP_NAME}",
    "--distpath", str(DIST_DIR),
    "--buildpath", str(BUILD_DIR),
    "--specpath", str(BUILD_DIR),
    str(INTERFACE_FILE)
]

print(f"  Commande: {' '.join(pyinstaller_args[:5])}...")

try:
    result = subprocess.run(pyinstaller_args, check=True, capture_output=False)
    print("  âœ“ Compilation rÃ©ussie")
except subprocess.CalledProcessError as e:
    print(f"  âœ— Erreur de compilation: {e}")
    sys.exit(1)
except Exception as e:
    print(f"  âœ— Erreur: {e}")
    sys.exit(1)

# VÃ©rifier que l'app bundle a Ã©tÃ© crÃ©Ã©
app_bundle = DIST_DIR / f"{APP_NAME}.app"
if not app_bundle.exists():
    print(f"  âœ— Erreur: {app_bundle} non crÃ©Ã©")
    sys.exit(1)

bundle_size_mb = sum(f.stat().st_size for f in app_bundle.rglob('*')) / (1024 * 1024)
print(f"  âœ“ App Bundle crÃ©Ã©: {app_bundle.name} ({bundle_size_mb:.1f} MB)")

# ============================================================================
# Ã‰TAPE 4: CRÃ‰ER L'IMAGE DMG
# ============================================================================

print("\nâœ“ Ã‰TAPE 4: CrÃ©ation de l'image DMG...")

if not create_dmg_path:
    print("  âš ï¸  create-dmg non installÃ© - DMG non crÃ©Ã©")
    print("     Pour crÃ©er le DMG, installer: npm install -g create-dmg")
else:
    try:
        dmg_path = DIST_DIR / f"{APP_NAME}-{VERSION}.dmg"
        
        # CrÃ©er le DMG avec create-dmg
        cmd = [
            "create-dmg",
            "--volname", f"{DISPLAY_NAME}",
            "--window-pos", "200", "120",
            "--window-size", "800", "400",
            "--icon-size", "100",
            "--icon", f"{APP_NAME}.app", "200", "190",
            "--hide-extension", f"{APP_NAME}.app",
            "--app-drop-link", "600", "190",
            str(dmg_path),
            str(DIST_DIR / f"{APP_NAME}.app")
        ]
        
        print(f"  Commande: create-dmg...")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, cwd=str(DIST_DIR))
        
        if dmg_path.exists():
            dmg_size_mb = dmg_path.stat().st_size / (1024 * 1024)
            print(f"  âœ“ Image DMG crÃ©Ã©e: {dmg_path.name} ({dmg_size_mb:.1f} MB)")
        else:
            print(f"  âœ— Image DMG non crÃ©Ã©e")
    except subprocess.CalledProcessError as e:
        print(f"  âš ï¸  Erreur create-dmg: {e.stderr[:200]}")
    except Exception as e:
        print(f"  âš ï¸  Erreur: {e}")

# ============================================================================
# Ã‰TAPE 5: CRÃ‰ER LE MANIFEST
# ============================================================================

print("\nâœ“ Ã‰TAPE 5: CrÃ©ation du manifest...")

manifest = {
    "version": VERSION,
    "release_date": datetime.now().isoformat(),
    "platform": "macOS",
    "files": {
        "app_bundle": {
            "name": f"{APP_NAME}.app",
            "path": str((app_bundle).relative_to(DIST_DIR)),
            "size_mb": bundle_size_mb,
        }
    }
}

# Ajouter DMG si crÃ©Ã©
dmg_path = DIST_DIR / f"{APP_NAME}-{VERSION}.dmg"
if dmg_path.exists():
    dmg_size_mb = dmg_path.stat().st_size / (1024 * 1024)
    manifest["files"]["dmg"] = {
        "name": dmg_path.name,
        "path": str(dmg_path.relative_to(DIST_DIR)),
        "size_mb": dmg_size_mb,
    }

manifest_path = DIST_DIR / "manifest.json"
with open(manifest_path, 'w') as f:
    json.dump(manifest, f, indent=2)

print(f"  âœ“ Manifest crÃ©Ã©: {manifest_path.name}")

# ============================================================================
# RÃ‰SUMÃ‰
# ============================================================================

print("\n" + "="*70)
print("âœ… BUILD macOS TERMINÃ‰")
print("="*70)

print(f"\nðŸ“¦ Fichiers gÃ©nÃ©rÃ©s:")
for file in sorted(DIST_DIR.glob("*")):
    if file.is_file():
        size = file.stat().st_size / 1024
        print(f"  â€¢ {file.name} ({size:.1f} KB)")
    elif file.is_dir():
        size = sum(f.stat().st_size for f in file.rglob('*')) / (1024 * 1024)
        print(f"  â€¢ {file.name}/ ({size:.1f} MB)")

print("\nâš ï¸  NOTES macOS:")
print("  â€¢ Ã€ la premiÃ¨re utilisation, macOS demandera de vÃ©rifier l'app (Gatekeeper)")
print("  â€¢ Pour Ã©viter cela, signer l'app avec codesign (optionnel)")
print("  â€¢ Pour crÃ©er le DMG, s'assurer que create-dmg est installÃ©")

print("\nðŸ“‹ Prochaines Ã©tapes:")
print(f"  1. Tester l'app: {app_bundle.name}")
print(f"  2. CrÃ©er l'image DMG si nÃ©cessaire")
print(f"  3. Uploader vers Kdrive pour la distribution")

print("\n" + "="*70)

