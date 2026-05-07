# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
WARP Splash Screen - Cinématique de démarrage rétro

Phases:
1. Effet terminal: "Bienvenue sur WARP" se tape lettre par lettre
2. Effacement du texte
3. Apparition d'un vaisseau spatial pixelisé
4. Barre de chargement style terminal [###..]
5. Passage en vitesse lumière (vaisseau s'étire vers la droite)

Style: Noir et blanc uniquement, esthétique terminal/retro
"""

import tkinter as tk
import sys
import os

# ============================================================================
# DESIGN DU VAISSEAU SPATIAL (pixel art - pointant vers la droite)
# Chaque caractère '#' = un pixel, ' ' = vide
# ============================================================================
SHIP_PIXELS = [
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "      #################################################                                                               ",
    "    ##################################################                                                                ",
    "####################################################                                                                  ",
    "                                  ########                                     #########################              ",
    "                                      ###                       ################################################      ",
    "                                       ##                #############################################################",                                                  "                                        ##                   #################################################        ",
    "                                         ##                       #####################################               ",                       
    "                                           ##                           ########                                      ",
    "                                           #####                      ###                                             ",
    "                                   ######################################                                             ",
    "                                 ##########################################                                           ",
    "                                       ##############################                                                 ",
    "                                          #################                                                           ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
]
# ============================================================================
# DESIGN POUR L'ICONE (.ico) - meme dessin que SHIP_PIXELS, mais avec
# chaque ligne doublee verticalement pour passer d'un ratio ~8:1 a ~4:1.
# Resultat: vaisseau toujours visiblement allonge, mais lisible meme dans
# une icone carree (32x32, 16x16). Charge par assets/generate_warp_icon.py.
# ============================================================================
ICON_PIXELS = [
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "      #################################################                                                               ",
    "      #################################################                                                               ",
    "    ##################################################                                                                ",
    "    ##################################################                                                                ",
    "####################################################                                                                  ",
    "####################################################                                                                  ",
    "                                  ########                                     #########################              ",
    "                                  ########                                     #########################              ",
    "                                      ###                       ################################################      ",
    "                                      ###                       ################################################      ",
    "                                       ##                #############################################################",
    "                                       ##                #############################################################",
    "                                        ##                   #################################################        ",
    "                                        ##                   #################################################        ",
    "                                         ##                       #####################################               ",
    "                                         ##                       #####################################               ",
    "                                           ##                           ########                                      ",
    "                                           ##                           ########                                      ",
    "                                           #####                      ###                                             ",
    "                                           #####                      ###                                             ",
    "                                   ######################################                                             ",
    "                                   ######################################                                             ",
    "                                 ##########################################                                           ",
    "                                 ##########################################                                           ",
    "                                       ##############################                                                 ",
    "                                       ##############################                                                 ",
    "                                          #################                                                           ",
    "                                          #################                                                           ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
    "                                                                                                                      ",
]

# ============================================================================
# CONFIGURATION
# ============================================================================
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 600
BG_COLOR = "#000000"      # Noir terminal
FG_COLOR = "#FFFFFF"      # Blanc pur
FONT_FAMILY = "Consolas"  # Font monospace style terminal

PIXEL_SIZE = 6            # Taille d'un "pixel" du vaisseau

WELCOME_TEXT = "Bienvenue sur WARP"
LOADING_STEPS = 30        # Nombre d'étapes de chargement


class WarpSplashScreen:
    """Cinématique de démarrage WARP"""
    
    def __init__(self, on_complete=None):
        self.on_complete = on_complete
        
        self.root = tk.Tk()
        self.root.title("WARP - Booting...")
        self.root.configure(bg=BG_COLOR)
        self.root.overrideredirect(True)
        
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - WINDOW_WIDTH) // 2
        y = (screen_h - WINDOW_HEIGHT) // 2
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")
        
        try:
            self.root.attributes("-topmost", True)
        except Exception:
            pass
        
        self.canvas = tk.Canvas(
            self.root,
            width=WINDOW_WIDTH,
            height=WINDOW_HEIGHT,
            bg=BG_COLOR,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.text_id = None
        self.cursor_id = None
        self.cursor_visible = True
        self.current_text = ""
        self.ship_pixel_ids = []
        self.progress_text_id = None
        self.progress_label_id = None
        
        self.text_x = WINDOW_WIDTH // 2
        self.text_y = WINDOW_HEIGHT // 2
    
    def start(self):
        """Lance la cinématique"""
        self.root.after(300, self.phase1_type_welcome)
        self.root.after(600, self.blink_cursor)
        self.root.mainloop()
    
    # ------------------------------------------------------------------------
    # PHASE 1: Effet terminal - tape "Bienvenue sur WARP"
    # ------------------------------------------------------------------------
    def phase1_type_welcome(self, index=0):
        """Affiche le texte caractère par caractère"""
        if index <= len(WELCOME_TEXT):
            self.current_text = WELCOME_TEXT[:index]
            self._update_text(self.current_text)
            
            delay = 80 if index < len(WELCOME_TEXT) else 1200
            self.root.after(delay, lambda: self.phase1_type_welcome(index + 1))
        else:
            self.phase2_erase_welcome(len(self.current_text))
    
    def phase2_erase_welcome(self, length):
        """Efface le texte caractère par caractère"""
        if length > 0:
            self.current_text = self.current_text[:length - 1]
            self._update_text(self.current_text)
            self.root.after(40, lambda: self.phase2_erase_welcome(length - 1))
        else:
            self._clear_text()
            self.root.after(400, self.phase3_show_ship)
    
    def _update_text(self, text):
        """Met à jour le texte affiché"""
        if self.text_id:
            self.canvas.delete(self.text_id)
        self.text_id = self.canvas.create_text(
            self.text_x,
            self.text_y,
            text=text,
            fill=FG_COLOR,
            font=(FONT_FAMILY, 36, "bold"),
            anchor="center",
        )
    
    def _clear_text(self):
        """Supprime le texte"""
        if self.text_id:
            self.canvas.delete(self.text_id)
            self.text_id = None
        if self.cursor_id:
            self.canvas.delete(self.cursor_id)
            self.cursor_id = None
    
    def blink_cursor(self):
        """Curseur clignotant style terminal"""
        if self.text_id is None and not self.current_text:
            return
        
        if self.cursor_id:
            self.canvas.delete(self.cursor_id)
            self.cursor_id = None
        
        if self.cursor_visible and self.current_text:
            bbox = self.canvas.bbox(self.text_id)
            if bbox:
                cursor_x = bbox[2] + 4
                cursor_y_top = bbox[1]
                cursor_y_bottom = bbox[3]
                self.cursor_id = self.canvas.create_rectangle(
                    cursor_x, cursor_y_top,
                    cursor_x + 14, cursor_y_bottom,
                    fill=FG_COLOR,
                    outline="",
                )
        
        self.cursor_visible = not self.cursor_visible
        self.root.after(450, self.blink_cursor)
    
    # ------------------------------------------------------------------------
    # PHASE 3: Apparition du vaisseau pixelisé
    # ------------------------------------------------------------------------
    def phase3_show_ship(self):
        """Dessine le vaisseau pixelisé"""
        ship_height = len(SHIP_PIXELS) * PIXEL_SIZE
        ship_width = max(len(row) for row in SHIP_PIXELS) * PIXEL_SIZE
        
        self.ship_origin_x = (WINDOW_WIDTH - ship_width) // 2
        self.ship_origin_y = (WINDOW_HEIGHT - ship_height) // 2 - 50
        self.ship_width = ship_width
        self.ship_height = ship_height
        
        self._draw_ship_pixels(self.ship_origin_x, self.ship_origin_y, animated=True)
    
    def _draw_ship_pixels(self, origin_x, origin_y, animated=False):
        """Dessine les pixels du vaisseau (avec animation optionnelle)"""
        pixels = []
        for row_idx, row in enumerate(SHIP_PIXELS):
            for col_idx, char in enumerate(row):
                if char == '#':
                    x = origin_x + col_idx * PIXEL_SIZE
                    y = origin_y + row_idx * PIXEL_SIZE
                    pixels.append((x, y))
        
        if animated:
            self._reveal_ship_animated(pixels, 0)
        else:
            for x, y in pixels:
                pid = self.canvas.create_rectangle(
                    x, y,
                    x + PIXEL_SIZE, y + PIXEL_SIZE,
                    fill=FG_COLOR,
                    outline="",
                )
                self.ship_pixel_ids.append(pid)
    
    def _reveal_ship_animated(self, pixels, index):
        """Révèle le vaisseau pixel par pixel (effet de balayage)"""
        chunk = 8
        for i in range(index, min(index + chunk, len(pixels))):
            x, y = pixels[i]
            pid = self.canvas.create_rectangle(
                x, y,
                x + PIXEL_SIZE, y + PIXEL_SIZE,
                fill=FG_COLOR,
                outline="",
            )
            self.ship_pixel_ids.append(pid)
        
        next_idx = index + chunk
        if next_idx < len(pixels):
            self.root.after(8, lambda: self._reveal_ship_animated(pixels, next_idx))
        else:
            self.root.after(300, self.phase4_loading_bar)
    
    # ------------------------------------------------------------------------
    # PHASE 4: Barre de chargement pixelisée
    # ------------------------------------------------------------------------
    def phase4_loading_bar(self, step=0):
        """Barre de chargement style terminal"""
        if step == 0:
            self.progress_label_id = self.canvas.create_text(
                WINDOW_WIDTH // 2,
                self.ship_origin_y + self.ship_height + 60,
                text="INITIALISATION SYSTEMES...",
                fill=FG_COLOR,
                font=(FONT_FAMILY, 14, "bold"),
                anchor="center",
            )
        
        progress_chars = "#" * step + "." * (LOADING_STEPS - step)
        percent = int((step / LOADING_STEPS) * 100)
        bar_text = f"[{progress_chars}] {percent:3d}%"
        
        if self.progress_text_id:
            self.canvas.delete(self.progress_text_id)
        
        self.progress_text_id = self.canvas.create_text(
            WINDOW_WIDTH // 2,
            self.ship_origin_y + self.ship_height + 100,
            text=bar_text,
            fill=FG_COLOR,
            font=(FONT_FAMILY, 18, "bold"),
            anchor="center",
        )
        
        if step < LOADING_STEPS:
            if step < 5:
                delay = 60
            elif step < 20:
                delay = 90
            elif step < 28:
                delay = 70
            else:
                delay = 40
            self.root.after(delay, lambda: self.phase4_loading_bar(step + 1))
        else:
            if self.progress_label_id:
                self.canvas.itemconfig(self.progress_label_id, text="WARP DRIVE READY")
            self.root.after(500, self.phase5_lightspeed)
    
    # ------------------------------------------------------------------------
    # PHASE 5: Passage en vitesse lumière (vaisseau s'étire vers la droite)
    # ------------------------------------------------------------------------
    def phase5_lightspeed(self):
        """Animation de passage en vitesse lumière"""
        if self.progress_label_id:
            self.canvas.delete(self.progress_label_id)
            self.progress_label_id = None
        if self.progress_text_id:
            self.canvas.delete(self.progress_text_id)
            self.progress_text_id = None
        
        self.warp_lines = []
        self._spawn_warp_lines()
        
        self._lightspeed_animate(0)
    
    def _spawn_warp_lines(self):
        """Crée des lignes blanches qui simulent les étoiles en warp"""
        import random
        ship_top = self.ship_origin_y - 30
        ship_bottom = self.ship_origin_y + self.ship_height + 30
        
        for _ in range(40):
            y = random.randint(ship_top, ship_bottom)
            x_start = random.randint(50, WINDOW_WIDTH - 50)
            length = random.randint(20, 80)
            thickness = random.choice([1, 2, 2, 3])
            line_id = self.canvas.create_rectangle(
                x_start, y,
                x_start + length, y + thickness,
                fill=FG_COLOR,
                outline="",
            )
            self.warp_lines.append({
                'id': line_id,
                'x': x_start,
                'y': y,
                'length': length,
                'speed': random.randint(15, 40),
                'thickness': thickness,
            })
    
    def _lightspeed_animate(self, frame):
        """Animation frame par frame du passage en warp"""
        max_frames = 50
        
        if frame >= max_frames:
            self.root.after(200, self._finish)
            return
        
        progress = frame / max_frames
        
        ship_shift = int((progress ** 2.5) * 1500)
        stretch_factor = 1 + (progress ** 1.8) * 8
        
        ship_max_x = self.ship_origin_x + self.ship_width
        for pid in list(self.ship_pixel_ids):
            coords = self.canvas.coords(pid)
            if not coords:
                continue
            x1, y1, x2, y2 = coords
            
            distance_from_back = x1 - self.ship_origin_x
            normalized = distance_from_back / self.ship_width if self.ship_width else 0
            individual_shift = ship_shift * (0.7 + normalized * 0.6)
            
            new_x1 = x1 + individual_shift / max_frames
            new_x2 = x2 + (individual_shift / max_frames) + (stretch_factor - 1) * 2
            
            self.canvas.coords(pid, new_x1, y1, new_x2, y2)
            
            if new_x1 > WINDOW_WIDTH:
                self.canvas.delete(pid)
                self.ship_pixel_ids.remove(pid)
        
        for line in self.warp_lines:
            line['x'] += line['speed']
            line['length'] = int(line['length'] * 1.08) + 5
            
            if line['x'] > WINDOW_WIDTH:
                line['x'] = -line['length']
            
            self.canvas.coords(
                line['id'],
                line['x'], line['y'],
                line['x'] + line['length'], line['y'] + line['thickness'],
            )
        
        for line in self.warp_lines:
            line['speed'] = int(line['speed'] * 1.05)
        
        self.root.after(20, lambda: self._lightspeed_animate(frame + 1))
    
    # ------------------------------------------------------------------------
    # FIN: Fermeture et callback
    # ------------------------------------------------------------------------
    def _finish(self):
        """Ferme le splash et appelle le callback"""
        try:
            self.root.destroy()
        except Exception:
            pass
        
        if self.on_complete:
            self.on_complete()


def show_splash(on_complete=None):
    """Lance le splash screen WARP"""
    splash = WarpSplashScreen(on_complete=on_complete)
    splash.start()


if __name__ == "__main__":
    show_splash(on_complete=lambda: print("Splash terminé"))
