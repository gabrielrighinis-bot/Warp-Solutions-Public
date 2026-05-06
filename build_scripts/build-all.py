#!/usr/bin/env python3
"""
Script d'orchestration WARP Build - CrÃ©e les builds Windows et macOS
Lance les scripts de build appropriÃ©s selon la plateforme
"""

import os
import sys
import json
import subprocess
import hashlib
from pathlib import Path
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
DIST_DIR = PROJECT_ROOT / "dist"
BUILD_DIR = PROJECT_ROOT / "build"

def load_config():
    """Charger la configuration"""
    config_path = PROJECT_ROOT / "config" / "config.json"
    if config_path.exists():
        try:
            with open(config_path) as f:
                return json.load(f)
        except:
            return {}
    return {}

CONFIG = load_config()
VERSION = CONFIG.get("app_version", "1.0.0")
APP_NAME = "WARP"

print("ðŸš€ WARP Master Build Script")
print("="*70)
print(f"Version: {VERSION}")
print(f"Platform: {sys.platform}")
print("="*70)

# ============================================================================
# Ã‰TAPE 1: VALIDATION
# ============================================================================

print("\nâœ“ Ã‰TAPE 1: Validation...")

# VÃ©rifier les fichiers essentiels
required_files = [
    PROJECT_ROOT / "config" / "config.json",
    PROJECT_ROOT / "src" / "frontend" / "interface.py",
    PROJECT_ROOT / "templates" / "template.html",
    PROJECT_ROOT / "assets" / "icon.ico",
]

for file in required_files:
    if file.exists():
        print(f"  âœ“ {file.relative_to(PROJECT_ROOT)}")
    else:
        print(f"  âœ— {file.relative_to(PROJECT_ROOT)} MANQUANT")
        sys.exit(1)

print("  âœ“ Tous les fichiers requis prÃ©sents")

# ============================================================================
# Ã‰TAPE 2: NETTOYER LES ANCIENS BUILDS
# ============================================================================

print("\nâœ“ Ã‰TAPE 2: Nettoyage des anciens builds...")

for directory in [DIST_DIR, BUILD_DIR]:
    if directory.exists():
        import shutil
        print(f"  Suppression: {directory.name}/")
        shutil.rmtree(directory)

DIST_DIR.mkdir(parents=True, exist_ok=True)
BUILD_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================================
# Ã‰TAPE 3: LANCER LES BUILDS APPROPRIÃ‰S
# ============================================================================

print("\nâœ“ Ã‰TAPE 3: Lancement des builds...")

builds_to_run = []

# Build Windows (toutes les plateformes peuvent crÃ©er un .exe pour Windows)
if True:  # Toujours crÃ©er le build Windows
    builds_to_run.append(("Windows", SCRIPT_DIR / "build-windows.py"))

# Build macOS (seulement sur macOS pour l'app bundle)
if sys.platform == "darwin":
    builds_to_run.append(("macOS", SCRIPT_DIR / "build-macos.py"))

build_results = {}

for platform_name, build_script in builds_to_run:
    print(f"\nðŸ”¨ Compilation pour {platform_name}...")
    print(f"   Script: {build_script.name}")
    
    try:
        result = subprocess.run(
            [sys.executable, str(build_script)],
            cwd=str(PROJECT_ROOT),
            capture_output=False,
            timeout=600  # 10 min timeout
        )
        
        if result.returncode == 0:
            print(f"  âœ“ Build {platform_name} rÃ©ussi")
            build_results[platform_name] = "SUCCESS"
        else:
            print(f"  âš ï¸  Build {platform_name} partiel (exit code: {result.returncode})")
            build_results[platform_name] = "PARTIAL"
    
    except subprocess.TimeoutExpired:
        print(f"  âœ— Build {platform_name} TIMEOUT (>10 min)")
        build_results[platform_name] = "TIMEOUT"
    except Exception as e:
        print(f"  âœ— Build {platform_name} ERROR: {e}")
        build_results[platform_name] = "ERROR"

# ============================================================================
# Ã‰TAPE 4: GÃ‰NÃ‰RER LES CHECKSUMS
# ============================================================================

print("\nâœ“ Ã‰TAPE 4: GÃ©nÃ©ration des checksums...")

checksums = {}

for file in sorted(DIST_DIR.glob("*")):
    if file.is_file() and file.name != "manifest.json":
        print(f"  Calcul: {file.name}...", end=" ")
        
        try:
            sha256_hash = hashlib.sha256()
            with open(file, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            
            checksum = sha256_hash.hexdigest()
            checksums[file.name] = {
                "sha256": checksum,
                "size_bytes": file.stat().st_size,
            }
            print(f"âœ“ {checksum[:16]}...")
        except Exception as e:
            print(f"âœ— Erreur: {e}")

# ============================================================================
# Ã‰TAPE 5: CRÃ‰ER LE MANIFEST GLOBAL
# ============================================================================

print("\nâœ“ Ã‰TAPE 5: CrÃ©ation du manifest global...")

global_manifest = {
    "version": VERSION,
    "release_date": datetime.now().isoformat(),
    "app_name": APP_NAME,
    "build_status": build_results,
    "files": {}
}

# Ajouter les informations des fichiers
for filename, hash_info in checksums.items():
    global_manifest["files"][filename] = hash_info

manifest_path = DIST_DIR / "manifest.json"
with open(manifest_path, 'w') as f:
    json.dump(global_manifest, f, indent=2)

print(f"  âœ“ Manifest crÃ©Ã©: manifest.json")

# ============================================================================
# Ã‰TAPE 6: CRÃ‰ER LE FICHIER VERSIONS.JSON POUR KDRIVE
# ============================================================================

print("\nâœ“ Ã‰TAPE 6: CrÃ©ation du fichier versions.json pour Kdrive...")

versions_json = {
    "latest": VERSION,
    "releases": {
        VERSION: {
            "release_date": datetime.now().isoformat(),
            "changelog": "Voir RELEASE_NOTES.md",
            "windows": {
                "filename": f"WARP-setup-{VERSION}.exe",
                "size_mb": None,
                "sha256": None,
            },
            "macos": {
                "filename": f"WARP-{VERSION}.dmg",
                "size_mb": None,
                "sha256": None,
            }
        }
    }
}

# Remplir les informations depuis le manifest
for filename, hash_info in checksums.items():
    size_mb = hash_info["size_bytes"] / (1024 * 1024)
    sha256 = hash_info["sha256"]
    
    if filename.endswith(".exe"):
        versions_json["releases"][VERSION]["windows"]["size_mb"] = round(size_mb, 1)
        versions_json["releases"][VERSION]["windows"]["sha256"] = sha256
    elif filename.endswith(".dmg"):
        versions_json["releases"][VERSION]["macos"]["size_mb"] = round(size_mb, 1)
        versions_json["releases"][VERSION]["macos"]["sha256"] = sha256

versions_path = DIST_DIR / "versions.json"
with open(versions_path, 'w') as f:
    json.dump(versions_json, f, indent=2)

print(f"  âœ“ versions.json crÃ©Ã©: {versions_path.name}")

# ============================================================================
# RÃ‰SUMÃ‰ FINAL
# ============================================================================

print("\n" + "="*70)
print("âœ… BUILD COMPLET TERMINÃ‰")
print("="*70)

print(f"\nðŸ“¦ FICHIERS GÃ‰NÃ‰RÃ‰S ({len(checksums)} fichiers):")
total_size = 0
for filename, hash_info in checksums.items():
    size_mb = hash_info["size_bytes"] / (1024 * 1024)
    total_size += size_mb
    checksum = hash_info["sha256"][:16] + "..."
    print(f"  â€¢ {filename:<40} {size_mb:>7.1f} MB  {checksum}")

print(f"\n  ðŸ“Š Taille totale: {total_size:.1f} MB")

print(f"\nðŸ”¨ RÃ‰SULTAT DES BUILDS:")
for platform, status in build_results.items():
    icon = "âœ“" if status == "SUCCESS" else "âš ï¸" if status == "PARTIAL" else "âœ—"
    print(f"  {icon} {platform:<15} {status}")

print(f"\nðŸ“‹ FICHIERS DE DISTRIBUTION:")
print(f"  â€¢ manifest.json     - Informations dÃ©taillÃ©es du build")
print(f"  â€¢ versions.json     - Configuration pour Kdrive (auto-update)")

print(f"\nâœ… PROCHAINES Ã‰TAPES:")
print(f"  1. VÃ©rifier les fichiers dans: {DIST_DIR}")
print(f"  2. Tester les exÃ©cutables/apps")
print(f"  3. Uploader vers Kdrive:")
print(f"     - WARP-setup-{VERSION}.exe (Windows)")
print(f"     - WARP-{VERSION}.dmg (macOS)")
print(f"     - versions.json")
print(f"  4. Mettre Ã  jour config/config.json avec l'URL Kdrive")

print(f"\nðŸ“Œ COMMANDES UTILES:")
print(f"  â€¢ Voir les fichiers: ls -lah {DIST_DIR}")
print(f"  â€¢ VÃ©rifier le manifest: cat {DIST_DIR}/manifest.json")
print(f"  â€¢ Upload vers Kdrive: [Ã  implÃ©menter avec publish-release.py]")

print("\n" + "="*70)

