#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generateur d'icone WARP - Design moderne
=========================================

Cree une icone "rounded square" sombre style iOS / Cursor avec un W
geometrique blanc/gris au centre, avec une legere traine de vitesse.

Sorties:
  - assets/icon.ico              (multi-resolution: 16, 24, 32, 48, 64, 128, 256)
  - assets/icon_warp_modern.png  (apercu 1024x1024)
  - assets/WARP_launcher_icon.png (remplace, version carree 1024x1024)

Utilisation:
  python assets/generate_warp_icon.py
"""

from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path

ASSETS_DIR = Path(__file__).parent.resolve()
MASTER_SIZE = 1024
ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]


def _rounded_mask(size: int, radius: int) -> Image.Image:
    """Masque alpha pour un carre a coins arrondis."""
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def _vertical_gradient(size: int, top_rgb, bottom_rgb) -> Image.Image:
    """Degrade vertical de top_rgb -> bottom_rgb."""
    grad = Image.new("RGB", (1, size))
    px = grad.load()
    tr, tg, tb = top_rgb
    br, bg, bb = bottom_rgb
    for y in range(size):
        t = y / max(1, size - 1)
        px[0, y] = (
            int(tr + (br - tr) * t),
            int(tg + (bg - tg) * t),
            int(tb + (bb - tb) * t),
        )
    return grad.resize((size, size))


def _radial_highlight(size: int, center, radius: int, color, alpha: int) -> Image.Image:
    """Halo radial (lumiere douce) sur calque transparent."""
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = center
    steps = 32
    for i in range(steps, 0, -1):
        r = int(radius * i / steps)
        a = int(alpha * (1 - i / steps) ** 2)
        d.ellipse(
            (cx - r, cy - r, cx + r, cy + r),
            fill=(color[0], color[1], color[2], a),
        )
    return layer.filter(ImageFilter.GaussianBlur(radius=size // 80))


def _load_ship_pixels_from_splash() -> list[str]:
    """Charge le tableau de pixels du vaisseau depuis splash_screen.py via AST.

    Priorite a ICON_PIXELS (version optimisee pour l'icone, proportions adaptees)
    et fallback sur SHIP_PIXELS (version originale du splash) si le premier n'est
    pas defini.

    On utilise AST parsing plutot qu'un import direct pour eviter d'avoir a
    charger tkinter (ce script doit pouvoir tourner en mode headless).
    """
    import ast

    splash_path = ASSETS_DIR.parent / "src" / "frontend" / "splash_screen.py"
    if not splash_path.exists():
        return []
    try:
        tree = ast.parse(splash_path.read_text(encoding="utf-8"))
    except SyntaxError:
        return []

    found: dict[str, list[str]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in ("ICON_PIXELS", "SHIP_PIXELS"):
                    try:
                        value = ast.literal_eval(node.value)
                        if isinstance(value, list) and all(isinstance(s, str) for s in value):
                            found[target.id] = value
                    except (ValueError, SyntaxError):
                        pass

    # ICON_PIXELS prioritaire, sinon fallback sur SHIP_PIXELS
    return found.get("ICON_PIXELS") or found.get("SHIP_PIXELS") or []


def _draw_ship_from_splash(size: int) -> Image.Image:
    """Dessine EXACTEMENT le SHIP_PIXELS du splash screen, en blanc pixelise.

    - Le tableau ASCII vient de src/frontend/splash_screen.py (source de verite).
    - On crop le bounding box des '#' pour ignorer les marges vides du tableau.
    - On centre dans un canvas low-res 32x32 (ou 64x64 si le ship est trop
      grand) qui divise 'size' en entier (pixels carres parfaits a l'upscale).
    - On utilise NEAREST pour preserver l'aspect 8-bit pixelise.
    - Couleur unique: blanc pur (FG_COLOR du splash, pour coherence visuelle).
    """
    pixels = _load_ship_pixels_from_splash()
    if not pixels:
        # Fallback: canvas vide (jamais en production normalement)
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # Bounding box des pixels actifs '#'
    min_r, max_r = len(pixels), -1
    min_c, max_c = max((len(r) for r in pixels), default=0), -1
    for r, row in enumerate(pixels):
        for c, ch in enumerate(row):
            if ch == "#":
                if r < min_r: min_r = r
                if r > max_r: max_r = r
                if c < min_c: min_c = c
                if c > max_c: max_c = c
    if max_r < 0:
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))

    ship_h = max_r - min_r + 1
    ship_w = max_c - min_c + 1
    ship_dim = max(ship_w, ship_h)

    # Choix de LOW: divise 'size' en entier ET >= ship_dim + marge.
    # Pour 'size' puissance de 2 (typique 1024), on prend 32 ou 64.
    margin_min = 4  # au moins 2 pixels logiques de marge de chaque cote
    target = ship_dim + margin_min
    candidates = [d for d in (32, 64, 128, 256) if d >= target and size % d == 0]
    low = candidates[0] if candidates else max(32, ship_dim + margin_min)

    canvas = Image.new("RGBA", (low, low), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    # Centrer le dessin (sur la bounding box, pas la taille brute du tableau)
    offset_x = (low - ship_w) // 2
    offset_y = (low - ship_h) // 2

    # Blanc pur, comme FG_COLOR du splash
    color = (255, 255, 255, 255)

    for r in range(min_r, max_r + 1):
        row = pixels[r]
        for c in range(min_c, max_c + 1):
            if c < len(row) and row[c] == "#":
                px = offset_x + (c - min_c)
                py = offset_y + (r - min_r)
                d.point((px, py), fill=color)

    # Upscale NEAREST -> pixels carres parfaits (facteur size/low entier)
    return canvas.resize((size, size), Image.Resampling.NEAREST)


def build_master(size: int = MASTER_SIZE) -> Image.Image:
    """Construit l'icone maitresse a haute resolution."""
    # Fond degrade gris-fonce -> noir
    bg = _vertical_gradient(size, top_rgb=(46, 46, 50), bottom_rgb=(10, 10, 12))

    # Halo radial subtil en haut-gauche pour profondeur
    halo = _radial_highlight(
        size,
        center=(int(size * 0.32), int(size * 0.30)),
        radius=int(size * 0.55),
        color=(255, 255, 255),
        alpha=42,
    )

    base = Image.new("RGBA", (size, size))
    base.paste(bg, (0, 0))
    base = Image.alpha_composite(base.convert("RGBA"), halo)

    # Vaisseau pixelise EXACTEMENT identique a celui du splash screen
    # (charge depuis src/frontend/splash_screen.py -> source de verite unique).
    # Pas d'ombre portee: elle floute les pixels et casse l'effet 8-bit.
    ship = _draw_ship_from_splash(size)
    base = Image.alpha_composite(base, ship)

    # Bord interieur subtil (1px gris clair) pour effet "verre"
    rim = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rim_radius = int(size * 0.22)
    rd.rounded_rectangle(
        (1, 1, size - 2, size - 2),
        radius=rim_radius,
        outline=(255, 255, 255, 30),
        width=max(1, int(size * 0.004)),
    )
    base = Image.alpha_composite(base, rim)

    # Masque "rounded square" final (style iOS / Cursor)
    corner_radius = int(size * 0.22)
    mask = _rounded_mask(size, corner_radius)
    rounded = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rounded.paste(base, (0, 0), mask)
    return rounded


def save_ico(master: Image.Image, out_path: Path, sizes=ICO_SIZES) -> None:
    """Sauvegarde un .ico multi-resolution: BMP pour < 256, PNG pour 256.

    Pre-resize chaque taille en Lanczos (qualite optimale), puis assemble
    manuellement le fichier .ico en BMP DIB pour les tailles < 256x256
    et en PNG pour 256x256 (recommande Microsoft pour la compression).
    """
    import io
    import struct

    sized_imgs = [(s, master.resize((s, s), Image.Resampling.LANCZOS)) for s in sizes]

    entries_data: list[bytes] = []
    entries_meta: list[tuple[int, int, int, int]] = []  # (w, h, bytes_in_res, planes_or_bpp_marker)

    for size, img in sized_imgs:
        rgba = img.convert("RGBA")
        if size >= 256:
            # PNG (compressed) for 256x256 (Microsoft recommendation)
            buf = io.BytesIO()
            rgba.save(buf, format="PNG", optimize=True)
            entries_data.append(buf.getvalue())
        else:
            # BMP DIB (BITMAPINFOHEADER + XOR pixels + AND mask). 32bpp BGRA.
            w = h = size
            # BITMAPINFOHEADER: 40 bytes
            #   biSize=40, biWidth=w, biHeight=2*h (icon DIB is double-height),
            #   biPlanes=1, biBitCount=32, biCompression=0, biSizeImage=0,
            #   biXPelsPerMeter=0, biYPelsPerMeter=0, biClrUsed=0, biClrImportant=0
            header = struct.pack(
                "<IiiHHIIiiII",
                40, w, h * 2, 1, 32, 0, 0, 0, 0, 0, 0,
            )
            # Pixels: BGRA, lignes a l'envers (bottom-up)
            pixels_rows = []
            px = rgba.load()
            for y in range(h - 1, -1, -1):
                row = bytearray(w * 4)
                for x in range(w):
                    r, g, b, a = px[x, y]
                    o = x * 4
                    row[o]     = b
                    row[o + 1] = g
                    row[o + 2] = r
                    row[o + 3] = a
                pixels_rows.append(bytes(row))
            xor_mask = b"".join(pixels_rows)
            # AND mask: 1 bit par pixel, lignes paddees a 32 bits, bottom-up.
            # Avec un alpha 32bpp, l'AND mask peut etre tout 0 (Windows utilise alpha).
            row_bytes = ((w + 31) // 32) * 4
            and_mask = b"\x00" * (row_bytes * h)
            blob = header + xor_mask + and_mask
            entries_data.append(blob)

    # ICONDIR + ICONDIRENTRYs
    out = bytearray()
    out += struct.pack("<HHH", 0, 1, len(sized_imgs))
    img_offset = 6 + 16 * len(sized_imgs)
    for (size, _img), blob in zip(sized_imgs, entries_data):
        w_byte = 0 if size >= 256 else size
        h_byte = 0 if size >= 256 else size
        # ICONDIRENTRY: w(1), h(1), colorCount(1)=0, reserved(1)=0,
        #               planes(2)=1, bitCount(2)=32, bytesInRes(4), imageOffset(4)
        out += struct.pack(
            "<BBBBHHII", w_byte, h_byte, 0, 0, 1, 32, len(blob), img_offset
        )
        img_offset += len(blob)
    for blob in entries_data:
        out += blob

    out_path.write_bytes(bytes(out))


def main() -> None:
    print("Generation de l'icone WARP moderne...")
    master = build_master(MASTER_SIZE)

    preview_path = ASSETS_DIR / "icon_warp_modern.png"
    master.save(preview_path, "PNG", optimize=True)
    print(f"  + Preview          : {preview_path.name} ({preview_path.stat().st_size/1024:.1f} KB)")

    launcher_path = ASSETS_DIR / "WARP_launcher_icon.png"
    master.save(launcher_path, "PNG", optimize=True)
    print(f"  + Launcher (carre) : {launcher_path.name} ({launcher_path.stat().st_size/1024:.1f} KB)")

    ico_path = ASSETS_DIR / "icon.ico"
    save_ico(master, ico_path, ICO_SIZES)
    print(f"  + ICO multi-res    : {ico_path.name} ({ico_path.stat().st_size/1024:.1f} KB)")
    print(f"     Tailles: {ICO_SIZES}")

    # PNG individuels (utilises ailleurs dans le projet)
    for s in (32, 64, 128, 256, 512):
        p = ASSETS_DIR / f"icon_{s}.png"
        master.resize((s, s), Image.Resampling.LANCZOS).save(p, "PNG", optimize=True)
        print(f"  + icon_{s}.png".ljust(22) + f": {p.stat().st_size/1024:.1f} KB")

    # @2x retina
    p2x = ASSETS_DIR / "icon@2x.png"
    master.resize((1024, 1024), Image.Resampling.LANCZOS).save(p2x, "PNG", optimize=True)
    print(f"  + icon@2x.png      : {p2x.stat().st_size/1024:.1f} KB")

    print("\nOK. Icone generee.")


if __name__ == "__main__":
    main()
