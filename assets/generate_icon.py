#!/usr/bin/env python3
"""
Script de génération d'icônes pour WARP (I Am Speed)
Convertit icon.svg en PNGs multi-résolutions et fichier .ico Windows
"""

import os
import sys
from pathlib import Path
from PIL import Image
import subprocess

# Configuration
SCRIPT_DIR = Path(__file__).parent.resolve()  # Dossier assets/
ASSETS_DIR = SCRIPT_DIR  # On est déjà dans assets/
SVG_PATH = ASSETS_DIR / "icon.svg"

# Résolutions à générer
ICON_SIZES = [512, 256, 128, 64, 32]

print("🎨 Générateur d'Icônes WARP (I Am Speed)")
print("=" * 60)

# ============================================================================
# ÉTAPE 1: Vérifier SVG
# ============================================================================
if not SVG_PATH.exists():
    print(f"❌ Erreur: {SVG_PATH} non trouvé")
    sys.exit(1)

print(f"✓ SVG source trouvé: {SVG_PATH}")

# ============================================================================
# ÉTAPE 2: Convertir SVG → PNG (en utilisant cairosvg ou inkscape)
# ============================================================================

def convert_svg_to_png_cairosvg(svg_path: Path, output_path: Path, size: int):
    """Convertir SVG en PNG avec cairosvg"""
    try:
        import cairosvg
        cairosvg.svg2png(
            url=str(svg_path),
            write_to=str(output_path),
            output_width=size,
            output_height=size
        )
        return True
    except ImportError:
        return False
    except Exception as e:
        print(f"⚠️  Erreur cairosvg: {e}")
        return False

def convert_svg_to_png_inkscape(svg_path: Path, output_path: Path, size: int):
    """Convertir SVG en PNG avec Inkscape (fallback)"""
    try:
        cmd = [
            'inkscape',
            '--export-type=png',
            f'--export-width={size}',
            f'--export-height={size}',
            f'--export-filename={output_path}',
            str(svg_path)
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=10)
        return result.returncode == 0
    except Exception as e:
        print(f"⚠️  Erreur Inkscape: {e}")
        return False

def convert_svg_to_png_magick(svg_path: Path, output_path: Path, size: int):
    """Convertir SVG en PNG avec ImageMagick (fallback)"""
    try:
        cmd = [
            'convert',
            f'{svg_path}[0]',
            '-resize', f'{size}x{size}',
            str(output_path)
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=10)
        return result.returncode == 0
    except Exception as e:
        print(f"⚠️  Erreur ImageMagick: {e}")
        return False

# Essayer les convertisseurs dans cet ordre
def convert_svg_to_png(svg_path: Path, output_path: Path, size: int) -> bool:
    """Convertir SVG en PNG - essayer plusieurs méthodes"""
    methods = [
        ("cairosvg", lambda: convert_svg_to_png_cairosvg(svg_path, output_path, size)),
        ("Inkscape", lambda: convert_svg_to_png_inkscape(svg_path, output_path, size)),
        ("ImageMagick", lambda: convert_svg_to_png_magick(svg_path, output_path, size)),
    ]
    
    for name, method in methods:
        print(f"  Essai {name}...", end=" ")
        try:
            if method():
                print(f"✓ {name}")
                return True
        except Exception as e:
            print(f"✗ ({e})")
    
    return False

# ============================================================================
# ÉTAPE 3: Générer les PNGs
# ============================================================================

print("\n📸 Génération des PNGs...")
png_files = {}

for size in ICON_SIZES:
    png_path = ASSETS_DIR / f"icon_{size}.png"
    print(f"\n  Génération {size}x{size}...", end=" ")
    
    if convert_svg_to_png(SVG_PATH, png_path, size):
        if png_path.exists():
            print(f"✓ Créé ({png_path.stat().st_size} bytes)")
            png_files[size] = png_path
        else:
            print("✗ Fichier non créé")
    else:
        print("✗ Conversion échouée")

# ============================================================================
# ÉTAPE 4: Créer l'ICO Windows (512→256→64→32)
# ============================================================================

print("\n🪟 Création du fichier ICO Windows...")
ico_sizes = [256, 64, 32]
ico_images = []

for size in ico_sizes:
    png_path = ASSETS_DIR / f"icon_{size}.png"
    if png_path.exists():
        try:
            img = Image.open(png_path)
            ico_images.append(img.convert('RGBA'))
            print(f"  ✓ Intégré {size}x{size}")
        except Exception as e:
            print(f"  ✗ Erreur {size}x{size}: {e}")

if ico_images:
    ico_path = ASSETS_DIR / "icon.ico"
    try:
        # Sauvegarder l'ICO avec plusieurs résolutions
        ico_images[0].save(
            ico_path,
            format='ICO',
            sizes=[(img.width, img.height) for img in ico_images]
        )
        print(f"\n✓ Fichier ICO créé: {ico_path}")
    except Exception as e:
        print(f"\n✗ Erreur création ICO: {e}")
else:
    print("\n⚠️  Aucune image PNG trouvée pour créer l'ICO")

# ============================================================================
# ÉTAPE 5: Créer l'ICNS macOS (@2x Retina)
# ============================================================================

print("\n🍎 Création du fichier ICNS macOS...")
# Créer une version @2x (Retina) - simplement une copie du 512x512
png_512_path = ASSETS_DIR / "icon_512.png"
if png_512_path.exists():
    try:
        # Pour macOS, créer une version @2x
        img = Image.open(png_512_path)
        img_2x = img.copy()
        img_2x_path = ASSETS_DIR / "icon@2x.png"
        img_2x.save(img_2x_path)
        print(f"✓ Créé: {img_2x_path}")
        
        # Note: L'ICNS doit être créé avec 'iconutil' (macOS only)
        # Pour Windows, on documente juste comment le faire
        icns_path = ASSETS_DIR / "icon.icns"
        print(f"\n⚠️  Note: Pour créer {icns_path} sur macOS:")
        print(f"   1. Créer: Assets.iconset/")
        print(f"   2. Copier icon_512.png → icon_512x512.png")
        print(f"   3. Copier icon_256.png → icon_256x256.png")
        print(f"   4. Exécuter: iconutil -c icns Assets.iconset/")
        
    except Exception as e:
        print(f"✗ Erreur @2x: {e}")
else:
    print("⚠️  icon_512.png non trouvé")

# ============================================================================
# ÉTAPE 6: Résumé
# ============================================================================

print("\n" + "=" * 60)
print("✅ RÉSUMÉ GÉNÉRATION")
print("=" * 60)

# Lister les fichiers créés
created_files = [
    f for f in ASSETS_DIR.glob("icon*")
    if f.is_file() and f.name not in ["icon.svg"]
]

if created_files:
    print(f"\n✓ {len(created_files)} fichiers créés:")
    for f in sorted(created_files):
        size_kb = f.stat().st_size / 1024
        print(f"  • {f.name} ({size_kb:.1f} KB)")
else:
    print("\n⚠️  Aucun fichier créé - vérifier les outils de conversion")

print("\n📋 Fichiers attendus:")
print("  • icon_512.png, icon_256.png, icon_128.png, icon_64.png, icon_32.png")
print("  • icon.ico (Windows)")
print("  • icon@2x.png (Retina)")
print("  • icon.icns (macOS - créer manuellement sur macOS)")

print("\n" + "=" * 60)

