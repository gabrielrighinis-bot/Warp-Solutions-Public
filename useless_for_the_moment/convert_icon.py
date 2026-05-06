#!/usr/bin/env python3
"""
Convert star speed icon PNG to .ico format with transparency
"""

from PIL import Image
import os

print("\n" + "="*60)
print("Icon Conversion Tool - PNG to ICO")
print("="*60 + "\n")

# Input and output paths
input_png = "C:\\Users\\gabri\\.cursor\\projects\\c-Users-gabri-Desktop-WARP-SW-project-WARP\\assets\\star_speed_icon.png"
output_ico = "assets\\star_speed_icon.ico"

print(f"[*] Input:  {input_png}")
print(f"[*] Output: {output_ico}")
print()

try:
    # Open image
    print("[1] Ouverture image PNG...")
    img = Image.open(input_png)
    print(f"    [OK] Taille: {img.size}, Mode: {img.mode}")
    
    # Ensure RGBA for transparency
    print("[2] Conversion mode RGBA (transparence)...")
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    print("    [OK] Mode RGBA activÃ©")
    
    # Create multiple sizes for ICO
    print("[3] CrÃ©ation sizes ICO standards...")
    sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    
    icons = []
    for size in sizes:
        resized = img.resize(size, Image.Resampling.LANCZOS)
        icons.append(resized)
        print(f"    [OK] {size[0]}x{size[1]} created")
    
    # Save as ICO
    print("[4] Sauvegarde ICO avec transparence...")
    icons[0].save(
        output_ico,
        format='ICO',
        sizes=sizes
    )
    print(f"    [OK] Fichier sauvegardÃ©: {output_ico}")
    
    # Verify
    print("[5] VÃ©rification...")
    if os.path.exists(output_ico):
        size_mb = os.path.getsize(output_ico) / 1024
        print(f"    [OK] Fichier prÃ©sent ({size_mb:.1f} KB)")
    
    print("\n" + "="*60)
    print("[SUCCESS] Conversion terminÃ©e!")
    print("="*60)
    print(f"\nFichier ICO crÃ©Ã©: {output_ico}")
    print(f"Transparence: OUI")
    print(f"Tailles incluses: {', '.join([f'{s[0]}x{s[1]}' for s in sizes])}")
    print()
    
except Exception as e:
    print(f"\n[ERROR] {e}")
    import traceback
    traceback.print_exc()

