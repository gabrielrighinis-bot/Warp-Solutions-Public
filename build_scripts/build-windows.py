#!/usr/bin/env python3
"""
Script de build pour Windows - Crée un installateur .exe avec NSIS
Utilise PyInstaller pour compiler interface.py et NSIS pour le packaging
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
NSIS_SCRIPT = SCRIPT_DIR / "WARP-installer.nsi"

print("🪟 WARP Build for Windows")
print("="*70)
print(f"Version: {VERSION}")
print(f"App Name: {APP_NAME}")
print(f"Display Name: {DISPLAY_NAME}")
print("="*70)

# ============================================================================
# ÉTAPE 1: VÉRIFIER LES DÉPENDANCES
# ============================================================================

print("\n✓ ÉTAPE 1: Vérification des dépendances...")

dependencies = {
    "PyInstaller": "pyinstaller",
    "config.json": CONFIG_FILE,
    "interface.py": INTERFACE_FILE,
    "icon.ico": ICON_FILE,
    "template.html": TEMPLATE_FILE,
}

for name, check in dependencies.items():
    if isinstance(check, Path):
        if check.exists():
            print(f"  ✓ {name} trouvé")
        else:
            print(f"  ✗ {name} manquant: {check}")
            sys.exit(1)
    else:
        try:
            __import__(check)
            print(f"  ✓ {name} installé")
        except ImportError:
            print(f"  ✗ {name} non installé")
            print(f"     Installer: pip install {check}")
            sys.exit(1)

# Vérifier NSIS
nsis_path = Path("C:/Program Files (x86)/NSIS/makensis.exe")
if not nsis_path.exists():
    nsis_path = shutil.which("makensis")
    if not nsis_path:
        print(f"  ⚠️  NSIS non trouvé - le fichier .exe ne sera pas créé")
        print(f"     Installer NSIS: https://nsis.sourceforge.io/")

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

pyinstaller_args = [
    "pyinstaller",
    "--onefile",
    "--windowed",
    f"--icon={ICON_FILE}",
    f"--add-data={CONFIG_FILE}:.",
    f"--add-data={TEMPLATE_FILE}:.",
    f"--name={APP_NAME}",
    "--distpath", str(DIST_DIR),
    "--buildpath", str(BUILD_DIR),
    "--specpath", str(BUILD_DIR),
    "--console",  # Afficher la console pour les erreurs (optionnel)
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

# Vérifier que l'exe a été créé
exe_path = DIST_DIR / f"{APP_NAME}.exe"
if not exe_path.exists():
    print(f"  ✗ Erreur: {exe_path} non créé")
    sys.exit(1)

exe_size_mb = exe_path.stat().st_size / (1024 * 1024)
print(f"  ✓ Exécutable créé: {exe_path.name} ({exe_size_mb:.1f} MB)")

# ============================================================================
# ÉTAPE 4: CRÉER LE FICHIER NSIS
# ============================================================================

print("\n✓ ÉTAPE 4: Génération du script NSIS...")

# Créer le dossier build_scripts s'il n'existe pas
build_scripts_dir = PROJECT_ROOT / "build_scripts"
build_scripts_dir.mkdir(parents=True, exist_ok=True)

# Vérifier si nsis-installer.nsi existe sinon le créer
if not NSIS_SCRIPT.exists():
    print(f"  ! Script NSIS non trouvé, création...")
    
    nsis_content = f'''
; Script d'installation NSIS pour {DISPLAY_NAME}
; Généré automatiquement

!include "MUI2.nsh"

; Définir les variables
!define APP_NAME "{APP_NAME}"
!define DISPLAY_NAME "{DISPLAY_NAME}"
!define VERSION "{VERSION}"
!define PUBLISHER "Substi.ai"
!define INSTALL_DIR "$PROGRAMFILES\\${{APP_NAME}}"

; Configuration MUI
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_LANGUAGE "French"

; Nom et fichier de sortie
Name "${{DISPLAY_NAME}} v${{VERSION}}"
OutFile "..\\dist\\WARP-setup-${{VERSION}}.exe"
InstallDir "${{INSTALL_DIR}}"

; Sections
Section "Installation"
    SetOutPath "${{INSTALL_DIR}}"
    File "..\\dist\\WARP.exe"
    File "..\\config\\config.json"
    File "..\\templates\\template.html"
    
    ; Créer les raccourcis
    CreateDirectory "$SMPROGRAMS\\${{APP_NAME}}"
    CreateShortCut "$SMPROGRAMS\\${{APP_NAME}}\\${{APP_NAME}}.lnk" "${{INSTALL_DIR}}\\WARP.exe"
    CreateShortCut "$DESKTOP\\${{APP_NAME}}.lnk" "${{INSTALL_DIR}}\\WARP.exe"
    
    ; Ajouter à Programs and Features
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APP_NAME}}" \\
        "DisplayName" "${{DISPLAY_NAME}}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APP_NAME}}" \\
        "DisplayVersion" "${{VERSION}}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APP_NAME}}" \\
        "UninstallString" "${{INSTALL_DIR}}\\uninstall.exe"
SectionEnd

Section "Uninstall"
    Delete "${{INSTALL_DIR}}\\WARP.exe"
    Delete "${{INSTALL_DIR}}\\config.json"
    Delete "${{INSTALL_DIR}}\\template.html"
    RMDir "${{INSTALL_DIR}}"
    
    Delete "$SMPROGRAMS\\${{APP_NAME}}\\${{APP_NAME}}.lnk"
    RMDir "$SMPROGRAMS\\${{APP_NAME}}"
    Delete "$DESKTOP\\${{APP_NAME}}.lnk"
    
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APP_NAME}}"
SectionEnd
'''
    with open(NSIS_SCRIPT, 'w') as f:
        f.write(nsis_content)
    print(f"  ✓ Script NSIS créé: {NSIS_SCRIPT}")
else:
    print(f"  ✓ Script NSIS trouvé: {NSIS_SCRIPT}")

# ============================================================================
# ÉTAPE 5: COMPILER AVEC NSIS (OPTIONNEL)
# ============================================================================

print("\n✓ ÉTAPE 5: Création du fichier d'installation avec NSIS...")

if nsis_path:
    try:
        # Télécharger MUI2.nsh si nécessaire
        nsis_includes = Path("C:/Program Files (x86)/NSIS/Include")
        if nsis_includes.exists():
            print(f"  NSIS trouvé à: {nsis_path}")
            
            # Exécuter makensis
            cmd = [str(nsis_path), "/INPUTCHARSET", "UTF8", str(NSIS_SCRIPT)]
            print(f"  Commande: makensis ...")
            
            os.chdir(PROJECT_ROOT)
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                installer_path = DIST_DIR / f"WARP-setup-{VERSION}.exe"
                if installer_path.exists():
                    installer_size_mb = installer_path.stat().st_size / (1024 * 1024)
                    print(f"  ✓ Installateur créé: {installer_path.name} ({installer_size_mb:.1f} MB)")
                else:
                    print(f"  ! Installateur non trouvé au chemin attendu")
            else:
                print(f"  ⚠️  Erreur NSIS: {result.stderr[:200]}")
    except Exception as e:
        print(f"  ⚠️  Erreur compilation NSIS: {e}")
else:
    print("  ⚠️  NSIS non installé - installateur .exe non créé")
    print("     Pour créer l'installateur, installer NSIS et relancer le script")

# ============================================================================
# ÉTAPE 6: CRÉER LE MANIFEST
# ============================================================================

print("\n✓ ÉTAPE 6: Création du manifest...")

manifest = {
    "version": VERSION,
    "release_date": datetime.now().isoformat(),
    "files": {
        "executable": {
            "name": f"{APP_NAME}.exe",
            "path": str(exe_path.relative_to(DIST_DIR)),
            "size_mb": exe_size_mb,
        }
    }
}

manifest_path = DIST_DIR / "manifest.json"
with open(manifest_path, 'w') as f:
    json.dump(manifest, f, indent=2)

print(f"  ✓ Manifest créé: {manifest_path.name}")

# ============================================================================
# RÉSUMÉ
# ============================================================================

print("\n" + "="*70)
print("✅ BUILD WINDOWS TERMINÉ")
print("="*70)

print(f"\n📦 Fichiers générés:")
for file in sorted(DIST_DIR.glob("*")):
    size = file.stat().st_size / 1024
    print(f"  • {file.name} ({size:.1f} KB)")

print("\n📋 Prochaines étapes:")
print(f"  1. Tester l'exécutable: {exe_path}")
print(f"  2. Si NSIS est installé, générer l'installateur")
print(f"  3. Uploader vers Kdrive pour la distribution")

print("\n" + "="*70)

