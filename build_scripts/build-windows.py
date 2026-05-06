#!/usr/bin/env python3
"""
Script de build pour Windows - CrÃ©e un installateur .exe avec NSIS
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

print("ðŸªŸ WARP Build for Windows")
print("="*70)
print(f"Version: {VERSION}")
print(f"App Name: {APP_NAME}")
print(f"Display Name: {DISPLAY_NAME}")
print("="*70)

# ============================================================================
# Ã‰TAPE 1: VÃ‰RIFIER LES DÃ‰PENDANCES
# ============================================================================

print("\nâœ“ Ã‰TAPE 1: VÃ©rification des dÃ©pendances...")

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
            print(f"  âœ“ {name} trouvÃ©")
        else:
            print(f"  âœ— {name} manquant: {check}")
            sys.exit(1)
    else:
        try:
            __import__(check)
            print(f"  âœ“ {name} installÃ©")
        except ImportError:
            print(f"  âœ— {name} non installÃ©")
            print(f"     Installer: pip install {check}")
            sys.exit(1)

# VÃ©rifier NSIS
nsis_path = Path("C:/Program Files (x86)/NSIS/makensis.exe")
if not nsis_path.exists():
    nsis_path = shutil.which("makensis")
    if not nsis_path:
        print(f"  âš ï¸  NSIS non trouvÃ© - le fichier .exe ne sera pas crÃ©Ã©")
        print(f"     Installer NSIS: https://nsis.sourceforge.io/")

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
    print("  âœ“ Compilation rÃ©ussie")
except subprocess.CalledProcessError as e:
    print(f"  âœ— Erreur de compilation: {e}")
    sys.exit(1)
except Exception as e:
    print(f"  âœ— Erreur: {e}")
    sys.exit(1)

# VÃ©rifier que l'exe a Ã©tÃ© crÃ©Ã©
exe_path = DIST_DIR / f"{APP_NAME}.exe"
if not exe_path.exists():
    print(f"  âœ— Erreur: {exe_path} non crÃ©Ã©")
    sys.exit(1)

exe_size_mb = exe_path.stat().st_size / (1024 * 1024)
print(f"  âœ“ ExÃ©cutable crÃ©Ã©: {exe_path.name} ({exe_size_mb:.1f} MB)")

# ============================================================================
# Ã‰TAPE 4: CRÃ‰ER LE FICHIER NSIS
# ============================================================================

print("\nâœ“ Ã‰TAPE 4: GÃ©nÃ©ration du script NSIS...")

# CrÃ©er le dossier build_scripts s'il n'existe pas
build_scripts_dir = PROJECT_ROOT / "build_scripts"
build_scripts_dir.mkdir(parents=True, exist_ok=True)

# VÃ©rifier si nsis-installer.nsi existe sinon le crÃ©er
if not NSIS_SCRIPT.exists():
    print(f"  ! Script NSIS non trouvÃ©, crÃ©ation...")
    
    nsis_content = f'''
; Script d'installation NSIS pour {DISPLAY_NAME}
; GÃ©nÃ©rÃ© automatiquement

!include "MUI2.nsh"

; DÃ©finir les variables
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
    
    ; CrÃ©er les raccourcis
    CreateDirectory "$SMPROGRAMS\\${{APP_NAME}}"
    CreateShortCut "$SMPROGRAMS\\${{APP_NAME}}\\${{APP_NAME}}.lnk" "${{INSTALL_DIR}}\\WARP.exe"
    CreateShortCut "$DESKTOP\\${{APP_NAME}}.lnk" "${{INSTALL_DIR}}\\WARP.exe"
    
    ; Ajouter Ã  Programs and Features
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
    print(f"  âœ“ Script NSIS crÃ©Ã©: {NSIS_SCRIPT}")
else:
    print(f"  âœ“ Script NSIS trouvÃ©: {NSIS_SCRIPT}")

# ============================================================================
# Ã‰TAPE 5: COMPILER AVEC NSIS (OPTIONNEL)
# ============================================================================

print("\nâœ“ Ã‰TAPE 5: CrÃ©ation du fichier d'installation avec NSIS...")

if nsis_path:
    try:
        # TÃ©lÃ©charger MUI2.nsh si nÃ©cessaire
        nsis_includes = Path("C:/Program Files (x86)/NSIS/Include")
        if nsis_includes.exists():
            print(f"  NSIS trouvÃ© Ã : {nsis_path}")
            
            # ExÃ©cuter makensis
            cmd = [str(nsis_path), str(NSIS_SCRIPT)]
            print(f"  Commande: makensis ...")
            
            os.chdir(PROJECT_ROOT)
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                installer_path = DIST_DIR / f"WARP-setup-{VERSION}.exe"
                if installer_path.exists():
                    installer_size_mb = installer_path.stat().st_size / (1024 * 1024)
                    print(f"  âœ“ Installateur crÃ©Ã©: {installer_path.name} ({installer_size_mb:.1f} MB)")
                else:
                    print(f"  ! Installateur non trouvÃ© au chemin attendu")
            else:
                print(f"  âš ï¸  Erreur NSIS: {result.stderr[:200]}")
    except Exception as e:
        print(f"  âš ï¸  Erreur compilation NSIS: {e}")
else:
    print("  âš ï¸  NSIS non installÃ© - installateur .exe non crÃ©Ã©")
    print("     Pour crÃ©er l'installateur, installer NSIS et relancer le script")

# ============================================================================
# Ã‰TAPE 6: CRÃ‰ER LE MANIFEST
# ============================================================================

print("\nâœ“ Ã‰TAPE 6: CrÃ©ation du manifest...")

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

print(f"  âœ“ Manifest crÃ©Ã©: {manifest_path.name}")

# ============================================================================
# RÃ‰SUMÃ‰
# ============================================================================

print("\n" + "="*70)
print("âœ… BUILD WINDOWS TERMINÃ‰")
print("="*70)

print(f"\nðŸ“¦ Fichiers gÃ©nÃ©rÃ©s:")
for file in sorted(DIST_DIR.glob("*")):
    size = file.stat().st_size / 1024
    print(f"  â€¢ {file.name} ({size:.1f} KB)")

print("\nðŸ“‹ Prochaines Ã©tapes:")
print(f"  1. Tester l'exÃ©cutable: {exe_path}")
print(f"  2. Si NSIS est installÃ©, gÃ©nÃ©rer l'installateur")
print(f"  3. Uploader vers Kdrive pour la distribution")

print("\n" + "="*70)

