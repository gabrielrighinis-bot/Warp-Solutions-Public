#!/usr/bin/env python3
"""
Générateur d'icônes WARP - Version Pillow (sans dépendances externes)
Génère les icônes directement à partir des spécifications de design
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import os

SCRIPT_DIR = Path(__file__).parent.resolve()
ASSETS_DIR = SCRIPT_DIR

print("🎨 Générateur d'Icônes WARP (I Am Speed) - Version Pillow")
print("=" * 60)

def create_icon_image(size: int) -> Image.Image:
    """Crée une icône WARP à une taille donnée"""
    # Créer une image avec gradient bleu→cyan
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Fond dégradé (simulation): bleu → cyan
    for y in range(size):
        # Interpolation linéaire bleu → cyan
        ratio = y / size
        r = int(0 * (1 - ratio) + 0 * ratio)
        g = int(102 * (1 - ratio) + 217 * ratio)  # 0x66 → 0xD9
        b = int(255 * (1 - ratio) + 255 * ratio)
        draw.rectangle([(0, y), (size, y)], fill=(r, g, b, 255))
    
    # Dessiner le cercle blanc central (éclair stylisé)
    margin = size // 8
    draw.ellipse(
        [(margin, margin), (size - margin, size - margin)],
        fill=(255, 255, 255, 100),
        outline=(255, 255, 255, 150),
        width=int(size // 32)
    )
    
    # Dessiner l'éclair (lightning bolt) blanc
    bolt_color = (255, 255, 255, 220)
    bolt_width = int(size // 16)
    
    # Coordonnées de l'éclair (points du polygone)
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
            # Essayer d'utiliser une police système
            font_size = int(size // 6)
            # Utiliser une police par défaut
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
# GÉNÉRER LES ICÔNES
# ============================================================================

print("\n📸 Génération des icônes...")

sizes = [512, 256, 128, 64, 32]
created_files = []

for size in sizes:
    try:
        img = create_icon_image(size)
        filename = f"icon_{size}.png"
        filepath = ASSETS_DIR / filename
        img.save(filepath, 'PNG')
        file_size = filepath.stat().st_size / 1024
        print(f"  ✓ {filename} créé ({file_size:.1f} KB)")
        created_files.append(filepath)
    except Exception as e:
        print(f"  ✗ Erreur {size}x{size}: {e}")

# ============================================================================
# CRÉER L'ICO WINDOWS
# ============================================================================

print("\n🪟 Création du fichier ICO Windows...")

try:
    # Charger les images pour l'ICO
    ico_sizes = [256, 64, 32]
    ico_images = []
    
    for size in ico_sizes:
        filepath = ASSETS_DIR / f"icon_{size}.png"
        if filepath.exists():
            img = Image.open(filepath).convert('RGBA')
            ico_images.append(img)
            print(f"  ✓ {size}x{size} intégré")
    
    if ico_images:
        ico_path = ASSETS_DIR / "icon.ico"
        # Sauvegarder comme ICO
        ico_images[0].save(
            ico_path,
            format='ICO',
            sizes=[(img.width, img.height) for img in ico_images]
        )
        ico_size = ico_path.stat().st_size / 1024
        print(f"\n✓ icon.ico créé ({ico_size:.1f} KB)")
        created_files.append(ico_path)
except Exception as e:
    print(f"✗ Erreur création ICO: {e}")

# ============================================================================
# CRÉER @2X RETINA (macOS)
# ============================================================================

print("\n🍎 Création du fichier @2x (Retina macOS)...")

try:
    src = ASSETS_DIR / "icon_512.png"
    dst = ASSETS_DIR / "icon@2x.png"
    if src.exists():
        img = Image.open(src)
        img.save(dst, 'PNG')
        size = dst.stat().st_size / 1024
        print(f"✓ icon@2x.png créé ({size:.1f} KB)")
        created_files.append(dst)
except Exception as e:
    print(f"✗ Erreur @2x: {e}")

# ============================================================================
# RÉSUMÉ
# ============================================================================

print("\n" + "=" * 60)
print("✅ RÉSUMÉ GÉNÉRATION")
print("=" * 60)

if created_files:
    print(f"\n✓ {len(created_files)} fichiers créés:")
    total_size = 0
    for f in sorted(created_files):
        size = f.stat().st_size / 1024
        total_size += size
        print(f"  • {f.name} ({size:.1f} KB)")
    print(f"\n  Taille totale: {total_size:.1f} KB")
else:
    print("\n✗ Aucun fichier créé")

print("\n📋 Fichiers créés:")
for f in sorted(created_files):
    print(f"  • {f.name}")

print("\n⚠️  NOTE: icon.icns (macOS) doit être créé manuellement:")
print("   Sur macOS, utiliser: iconutil -c icns Assets.iconset/")

print("\n" + "=" * 60)

