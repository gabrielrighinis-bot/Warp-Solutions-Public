#!/usr/bin/env python3
"""
Script de gÃ©nÃ©ration d'icÃ´nes pour WARP (I Am Speed)
Convertit icon.svg en PNGs multi-rÃ©solutions et fichier .ico Windows
"""

import os
import sys
from pathlib import Path
from PIL import Image
import subprocess

# Configuration
SCRIPT_DIR = Path(__file__).parent.resolve()  # Dossier assets/
ASSETS_DIR = SCRIPT_DIR  # On est dÃ©jÃ  dans assets/
SVG_PATH = ASSETS_DIR / "icon.svg"

# RÃ©solutions Ã  gÃ©nÃ©rer
ICON_SIZES = [512, 256, 128, 64, 32]

print("ðŸŽ¨ GÃ©nÃ©rateur d'IcÃ´nes WARP (I Am Speed)")
print("=" * 60)

# ============================================================================
# Ã‰TAPE 1: VÃ©rifier SVG
# ============================================================================
if not SVG_PATH.exists():
    print(f"âŒ Erreur: {SVG_PATH} non trouvÃ©")
    sys.exit(1)

print(f"âœ“ SVG source trouvÃ©: {SVG_PATH}")

# ============================================================================
# Ã‰TAPE 2: Convertir SVG â†’ PNG (en utilisant cairosvg ou inkscape)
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
        print(f"âš ï¸  Erreur cairosvg: {e}")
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
        print(f"âš ï¸  Erreur Inkscape: {e}")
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
        print(f"âš ï¸  Erreur ImageMagick: {e}")
        return False

# Essayer les convertisseurs dans cet ordre
def convert_svg_to_png(svg_path: Path, output_path: Path, size: int) -> bool:
    """Convertir SVG en PNG - essayer plusieurs mÃ©thodes"""
    methods = [
        ("cairosvg", lambda: convert_svg_to_png_cairosvg(svg_path, output_path, size)),
        ("Inkscape", lambda: convert_svg_to_png_inkscape(svg_path, output_path, size)),
        ("ImageMagick", lambda: convert_svg_to_png_magick(svg_path, output_path, size)),
    ]
    
    for name, method in methods:
        print(f"  Essai {name}...", end=" ")
        try:
            if method():
                print(f"âœ“ {name}")
                return True
        except Exception as e:
            print(f"âœ— ({e})")
    
    return False

# ============================================================================
# Ã‰TAPE 3: GÃ©nÃ©rer les PNGs
# ============================================================================

print("\nðŸ“¸ GÃ©nÃ©ration des PNGs...")
png_files = {}

for size in ICON_SIZES:
    png_path = ASSETS_DIR / f"icon_{size}.png"
    print(f"\n  GÃ©nÃ©ration {size}x{size}...", end=" ")
    
    if convert_svg_to_png(SVG_PATH, png_path, size):
        if png_path.exists():
            print(f"âœ“ CrÃ©Ã© ({png_path.stat().st_size} bytes)")
            png_files[size] = png_path
        else:
            print("âœ— Fichier non crÃ©Ã©")
    else:
        print("âœ— Conversion Ã©chouÃ©e")

# ============================================================================
# Ã‰TAPE 4: CrÃ©er l'ICO Windows (512â†’256â†’64â†’32)
# ============================================================================

print("\nðŸªŸ CrÃ©ation du fichier ICO Windows...")
ico_sizes = [256, 64, 32]
ico_images = []

for size in ico_sizes:
    png_path = ASSETS_DIR / f"icon_{size}.png"
    if png_path.exists():
        try:
            img = Image.open(png_path)
            ico_images.append(img.convert('RGBA'))
            print(f"  âœ“ IntÃ©grÃ© {size}x{size}")
        except Exception as e:
            print(f"  âœ— Erreur {size}x{size}: {e}")

if ico_images:
    ico_path = ASSETS_DIR / "icon.ico"
    try:
        # Sauvegarder l'ICO avec plusieurs rÃ©solutions
        ico_images[0].save(
            ico_path,
            format='ICO',
            sizes=[(img.width, img.height) for img in ico_images]
        )
        print(f"\nâœ“ Fichier ICO crÃ©Ã©: {ico_path}")
    except Exception as e:
        print(f"\nâœ— Erreur crÃ©ation ICO: {e}")
else:
    print("\nâš ï¸  Aucune image PNG trouvÃ©e pour crÃ©er l'ICO")

# ============================================================================
# Ã‰TAPE 5: CrÃ©er l'ICNS macOS (@2x Retina)
# ============================================================================

print("\nðŸŽ CrÃ©ation du fichier ICNS macOS...")
# CrÃ©er une version @2x (Retina) - simplement une copie du 512x512
png_512_path = ASSETS_DIR / "icon_512.png"
if png_512_path.exists():
    try:
        # Pour macOS, crÃ©er une version @2x
        img = Image.open(png_512_path)
        img_2x = img.copy()
        img_2x_path = ASSETS_DIR / "icon@2x.png"
        img_2x.save(img_2x_path)
        print(f"âœ“ CrÃ©Ã©: {img_2x_path}")
        
        # Note: L'ICNS doit Ãªtre crÃ©Ã© avec 'iconutil' (macOS only)
        # Pour Windows, on documente juste comment le faire
        icns_path = ASSETS_DIR / "icon.icns"
        print(f"\nâš ï¸  Note: Pour crÃ©er {icns_path} sur macOS:")
        print(f"   1. CrÃ©er: Assets.iconset/")
        print(f"   2. Copier icon_512.png â†’ icon_512x512.png")
        print(f"   3. Copier icon_256.png â†’ icon_256x256.png")
        print(f"   4. ExÃ©cuter: iconutil -c icns Assets.iconset/")
        
    except Exception as e:
        print(f"âœ— Erreur @2x: {e}")
else:
    print("âš ï¸  icon_512.png non trouvÃ©")

# ============================================================================
# Ã‰TAPE 6: RÃ©sumÃ©
# ============================================================================

print("\n" + "=" * 60)
print("âœ… RÃ‰SUMÃ‰ GÃ‰NÃ‰RATION")
print("=" * 60)

# Lister les fichiers crÃ©Ã©s
created_files = [
    f for f in ASSETS_DIR.glob("icon*")
    if f.is_file() and f.name not in ["icon.svg"]
]

if created_files:
    print(f"\nâœ“ {len(created_files)} fichiers crÃ©Ã©s:")
    for f in sorted(created_files):
        size_kb = f.stat().st_size / 1024
        print(f"  â€¢ {f.name} ({size_kb:.1f} KB)")
else:
    print("\nâš ï¸  Aucun fichier crÃ©Ã© - vÃ©rifier les outils de conversion")

print("\nðŸ“‹ Fichiers attendus:")
print("  â€¢ icon_512.png, icon_256.png, icon_128.png, icon_64.png, icon_32.png")
print("  â€¢ icon.ico (Windows)")
print("  â€¢ icon@2x.png (Retina)")
print("  â€¢ icon.icns (macOS - crÃ©er manuellement sur macOS)")

print("\n" + "=" * 60)

