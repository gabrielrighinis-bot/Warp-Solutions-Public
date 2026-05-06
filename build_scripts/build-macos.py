#!/usr/bin/env python3
"""
Script de build pour macOS - Crée une image DMG (.dmg)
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

print("🍎 WARP Build for macOS")
print("="*70)
print(f"Version: {VERSION}")
print(f"App Name: {APP_NAME}")
print(f"Display Name: {DISPLAY_NAME}")
print("="*70)

# ============================================================================
# ÉTAPE 1: VÉRIFIER LES DÉPENDANCES
# ============================================================================

print("\n✓ ÉTAPE 1: Vérification des dépendances...")

# Vérifier que nous sommes sur macOS
if sys.platform != "darwin":
    print("❌ Ce script doit être exécuté sur macOS")
    print(f"   Plateforme détectée: {sys.platform}")
    sys.exit(1)

print("  ✓ Plateforme: macOS")

# Vérifier les dépendances
try:
    __import__("PyInstaller")
    print("  ✓ PyInstaller installé")
except ImportError:
    print("  ✗ PyInstaller non installé")
    print("     Installer: pip install PyInstaller")
    sys.exit(1)

# Vérifier create-dmg
create_dmg_path = shutil.which("create-dmg")
if not create_dmg_path:
    print("  ⚠️  create-dmg non trouvé")
    print("     Installation: npm install -g create-dmg")
else:
    print("  ✓ create-dmg trouvé")

# Vérifier les fichiers source
for name, path in [("config/config.json", CONFIG_FILE), ("src/frontend/interface.py", INTERFACE_FILE)]:
    if path.exists():
        print(f"  ✓ {name} trouvé")
    else:
        print(f"  ✗ {name} manquant")
        sys.exit(1)

# ============================================================================
# ÉTAPE 2: NETTOYER LES ANCIENS BUILDS
# ============================================================================

print("\n✓ ÉTAPE 2: Nettoyage des anciens builds...")

for directory in [DIST_DIR, BUILD_DIR]:
    if directory.exists():
        print(f"  Suppression: {directory}")
        shutil.rmtree(directory)

DIST_DIR.mkdir(parents=True, exist_ok=True)
BUILD_DIR.mkdir(parents=True, exist_ok=True)
print("  ✓ Répertoires de build créés")

# ============================================================================
# ÉTAPE 3: COMPILER AVEC PYINSTALLER
# ============================================================================

print("\n✓ ÉTAPE 3: Compilation avec PyInstaller...")

# Créer un fichier .icns depuis le PNG (macOS doit le faire)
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
    print("  ✓ Compilation réussie")
except subprocess.CalledProcessError as e:
    print(f"  ✗ Erreur de compilation: {e}")
    sys.exit(1)
except Exception as e:
    print(f"  ✗ Erreur: {e}")
    sys.exit(1)

# Vérifier que l'app bundle a été créé
app_bundle = DIST_DIR / f"{APP_NAME}.app"
if not app_bundle.exists():
    print(f"  ✗ Erreur: {app_bundle} non créé")
    sys.exit(1)

bundle_size_mb = sum(f.stat().st_size for f in app_bundle.rglob('*')) / (1024 * 1024)
print(f"  ✓ App Bundle créé: {app_bundle.name} ({bundle_size_mb:.1f} MB)")

# ============================================================================
# ÉTAPE 4: CRÉER L'IMAGE DMG
# ============================================================================

print("\n✓ ÉTAPE 4: Création de l'image DMG...")

if not create_dmg_path:
    print("  ⚠️  create-dmg non installé - DMG non créé")
    print("     Pour créer le DMG, installer: npm install -g create-dmg")
else:
    try:
        dmg_path = DIST_DIR / f"{APP_NAME}-{VERSION}.dmg"
        
        # Créer le DMG avec create-dmg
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
            print(f"  ✓ Image DMG créée: {dmg_path.name} ({dmg_size_mb:.1f} MB)")
        else:
            print(f"  ✗ Image DMG non créée")
    except subprocess.CalledProcessError as e:
        print(f"  ⚠️  Erreur create-dmg: {e.stderr[:200]}")
    except Exception as e:
        print(f"  ⚠️  Erreur: {e}")

# ============================================================================
# ÉTAPE 5: CRÉER LE MANIFEST
# ============================================================================

print("\n✓ ÉTAPE 5: Création du manifest...")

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

# Ajouter DMG si créé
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

print(f"  ✓ Manifest créé: {manifest_path.name}")

# ============================================================================
# RÉSUMÉ
# ============================================================================

print("\n" + "="*70)
print("✅ BUILD macOS TERMINÉ")
print("="*70)

print(f"\n📦 Fichiers générés:")
for file in sorted(DIST_DIR.glob("*")):
    if file.is_file():
        size = file.stat().st_size / 1024
        print(f"  • {file.name} ({size:.1f} KB)")
    elif file.is_dir():
        size = sum(f.stat().st_size for f in file.rglob('*')) / (1024 * 1024)
        print(f"  • {file.name}/ ({size:.1f} MB)")

print("\n⚠️  NOTES macOS:")
print("  • À la première utilisation, macOS demandera de vérifier l'app (Gatekeeper)")
print("  • Pour éviter cela, signer l'app avec codesign (optionnel)")
print("  • Pour créer le DMG, s'assurer que create-dmg est installé")

print("\n📋 Prochaines étapes:")
print(f"  1. Tester l'app: {app_bundle.name}")
print(f"  2. Créer l'image DMG si nécessaire")
print(f"  3. Uploader vers Kdrive pour la distribution")

print("\n" + "="*70)

