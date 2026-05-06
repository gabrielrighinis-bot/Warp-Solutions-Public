#!/usr/bin/env python3
"""
GÃ©nÃ©rateur d'icÃ´nes WARP - Version Pillow (sans dÃ©pendances externes)
GÃ©nÃ¨re les icÃ´nes directement Ã  partir des spÃ©cifications de design
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import os

SCRIPT_DIR = Path(__file__).parent.resolve()
ASSETS_DIR = SCRIPT_DIR

print("ðŸŽ¨ GÃ©nÃ©rateur d'IcÃ´nes WARP (I Am Speed) - Version Pillow")
print("=" * 60)

def create_icon_image(size: int) -> Image.Image:
    """CrÃ©e une icÃ´ne WARP Ã  une taille donnÃ©e"""
    # CrÃ©er une image avec gradient bleuâ†’cyan
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Fond dÃ©gradÃ© (simulation): bleu â†’ cyan
    for y in range(size):
        # Interpolation linÃ©aire bleu â†’ cyan
        ratio = y / size
        r = int(0 * (1 - ratio) + 0 * ratio)
        g = int(102 * (1 - ratio) + 217 * ratio)  # 0x66 â†’ 0xD9
        b = int(255 * (1 - ratio) + 255 * ratio)
        draw.rectangle([(0, y), (size, y)], fill=(r, g, b, 255))
    
    # Dessiner le cercle blanc central (Ã©clair stylisÃ©)
    margin = size // 8
    draw.ellipse(
        [(margin, margin), (size - margin, size - margin)],
        fill=(255, 255, 255, 100),
        outline=(255, 255, 255, 150),
        width=int(size // 32)
    )
    
    # Dessiner l'Ã©clair (lightning bolt) blanc
    bolt_color = (255, 255, 255, 220)
    bolt_width = int(size // 16)
    
    # CoordonnÃ©es de l'Ã©clair (points du polygone)
    center_x, center_y = size // 2, size // 2
    bolt_size = size // 3
    
    points = [
        (center_x, center_y - bolt_size),          # Top
        (center_x + bolt_size // 3, center_y - bolt_size // 2),
        (center_x + bolt_size, center_y - bolt_size // 3),
        (center_x + bolt_size // 2, center_y),
        (center_x + bolt_size // 2, center_y + bolt_size),  # Bottom right
        (center_x, center_y + bolt_size // 3),
        (center_x - bolt_size // 2, center_y + bolt_size // 3),
        (center_x - bolt_size, center_y),
        (center_x - bolt_size // 3, center_y - bolt_size // 2),
    ]
    
    draw.polygon(points, fill=bolt_color)
    
    # Ajouter du texte "WARP" en bas (pour les petites tailles, le texte est difficile)
    if size >= 128:
        try:
            # Essayer d'utiliser une police systÃ¨me
            font_size = int(size // 6)
            # Utiliser une police par dÃ©faut
            font = ImageFont.load_default()
            text = "WARP"
            # Centrer le texte
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_x = (size - text_width) // 2
            text_y = int(size * 0.75)
            draw.text((text_x, text_y), text, fill=(255, 255, 255, 255), font=font)
        except:
            pass
    
    return img

# ============================================================================
# GÃ‰NÃ‰RER LES ICÃ”NES
# ============================================================================

print("\nðŸ“¸ GÃ©nÃ©ration des icÃ´nes...")

sizes = [512, 256, 128, 64, 32]
created_files = []

for size in sizes:
    try:
        img = create_icon_image(size)
        filename = f"icon_{size}.png"
        filepath = ASSETS_DIR / filename
        img.save(filepath, 'PNG')
        file_size = filepath.stat().st_size / 1024
        print(f"  âœ“ {filename} crÃ©Ã© ({file_size:.1f} KB)")
        created_files.append(filepath)
    except Exception as e:
        print(f"  âœ— Erreur {size}x{size}: {e}")

# ============================================================================
# CRÃ‰ER L'ICO WINDOWS
# ============================================================================

print("\nðŸªŸ CrÃ©ation du fichier ICO Windows...")

try:
    # Charger les images pour l'ICO
    ico_sizes = [256, 64, 32]
    ico_images = []
    
    for size in ico_sizes:
        filepath = ASSETS_DIR / f"icon_{size}.png"
        if filepath.exists():
            img = Image.open(filepath).convert('RGBA')
            ico_images.append(img)
            print(f"  âœ“ {size}x{size} intÃ©grÃ©")
    
    if ico_images:
        ico_path = ASSETS_DIR / "icon.ico"
        # Sauvegarder comme ICO
        ico_images[0].save(
            ico_path,
            format='ICO',
            sizes=[(img.width, img.height) for img in ico_images]
        )
        ico_size = ico_path.stat().st_size / 1024
        print(f"\nâœ“ icon.ico crÃ©Ã© ({ico_size:.1f} KB)")
        created_files.append(ico_path)
except Exception as e:
    print(f"âœ— Erreur crÃ©ation ICO: {e}")

# ============================================================================
# CRÃ‰ER @2X RETINA (macOS)
# ============================================================================

print("\nðŸŽ CrÃ©ation du fichier @2x (Retina macOS)...")

try:
    src = ASSETS_DIR / "icon_512.png"
    dst = ASSETS_DIR / "icon@2x.png"
    if src.exists():
        img = Image.open(src)
        img.save(dst, 'PNG')
        size = dst.stat().st_size / 1024
        print(f"âœ“ icon@2x.png crÃ©Ã© ({size:.1f} KB)")
        created_files.append(dst)
except Exception as e:
    print(f"âœ— Erreur @2x: {e}")

# ============================================================================
# RÃ‰SUMÃ‰
# ============================================================================

print("\n" + "=" * 60)
print("âœ… RÃ‰SUMÃ‰ GÃ‰NÃ‰RATION")
print("=" * 60)

if created_files:
    print(f"\nâœ“ {len(created_files)} fichiers crÃ©Ã©s:")
    total_size = 0
    for f in sorted(created_files):
        size = f.stat().st_size / 1024
        total_size += size
        print(f"  â€¢ {f.name} ({size:.1f} KB)")
    print(f"\n  Taille totale: {total_size:.1f} KB")
else:
    print("\nâœ— Aucun fichier crÃ©Ã©")

print("\nðŸ“‹ Fichiers crÃ©Ã©s:")
for f in sorted(created_files):
    print(f"  â€¢ {f.name}")

print("\nâš ï¸  NOTE: icon.icns (macOS) doit Ãªtre crÃ©Ã© manuellement:")
print("   Sur macOS, utiliser: iconutil -c icns Assets.iconset/")

print("\n" + "=" * 60)

