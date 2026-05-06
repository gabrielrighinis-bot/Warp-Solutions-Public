# -*- coding: utf-8 -*-
"""
WARP Solutions - Interface Frontend
Outil de création de brochures avec support multilingue
"""

import customtkinter as ctk
import requests
import os
import sys
import threading
import time
from tkinter import filedialog
from PIL import Image, ImageTk
import io
import base64
from pathlib import Path

# Ajouter le parent au path pour importer les modules
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Importer updater et analytics
from core.updater import WARPUpdater, check_for_updates, install_update_if_available
from core.analytics import get_analytics

# Essayer d'importer weasyprint (optionnel - peut avoir des dÃ©pendances systÃ¨me)
try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except (ImportError, OSError) as e:
    WEASYPRINT_AVAILABLE = False

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# PALETTES DE COULEURS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
COLORS = {
    "primary": "#18355d",      # Bleu marine principal
    "primary_light": "#1f4476", # Bleu marine plus clair
    "white": "#ffffff",         # Blanc
    "dark_bg": "#0f1419",       # Fond sombre
    "card_bg": "#1a2332",       # Fond des cartes
    "accent": "#e74c3c",        # Rouge/orange accent
    "success": "#27ae60",       # Vert succÃ¨s
    "warning": "#f39c12",       # Orange warning
    "text_light": "#ecf0f1",    # Texte clair
    "text_muted": "#95a5a6",    # Texte muet
    "border": "#2c3e50",        # Bordures
}

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# APPLICATION PRINCIPALE
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

class LitosApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuration de la fenÃªtre
        self.title("WARP Solutions")
        self.geometry("1400x900")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        # Variables globales
        self.server_url = "http://localhost:5000"
        self.server_status = {"ok": False, "message": "VÃ©rification..."}
        self.generation_running = False
        self.current_page = "home"  # Page actuelle (home, brochures, etc.)
        self.generated_annonce = None
        self.analytics = get_analytics()
        self.start_time = time.time()
        
        # DonnÃ©es du bien
        self.property_data = {
            "title": "", "address": "", "rooms": "", "bedrooms": "",
            "bathrooms": "", "habitable_area": "", "plot_area": "",
            "price": "", "description": "", "images": [], "map_url": "",
            "energy_class": "", "year_built": "", "condition": "",
            "heating": "", "type": ""
        }
        
        # Configurer le style global
        self._setup_styles()
        
        # CrÃ©er l'interface
        self._create_ui()
        
        # VÃ©rifier le serveur (aprÃ¨s crÃ©ation de l'UI)
        self._check_server()
        
        # VÃ©rifier les updates en background
        threading.Thread(target=self._check_updates_background, daemon=True).start()
        
        # Log app start
        self.analytics.log_app_start("1.0.0")
        
        # Afficher la page d'accueil par dÃ©faut
        self.show_home()
    
    def _setup_styles(self):
        """Configure les styles CTK"""
        pass  # Les styles sont appliquÃ©s directement aux widgets
    
    def _create_ui(self):
        """CrÃ©e la structure principale de l'interface"""
        # Container principal
        main_container = ctk.CTkFrame(self, fg_color=COLORS["dark_bg"])
        main_container.pack(fill="both", expand=True)
        
        # HEADER
        self._create_header(main_container)
        
        # CONTAINER PRINCIPAL (Sidebar + Contenu)
        content_container = ctk.CTkFrame(main_container, fg_color=COLORS["dark_bg"])
        content_container.pack(fill="both", expand=True)
        
        # SIDEBAR (Menu de navigation)
        self._create_sidebar(content_container)
        
        # ZONE DE CONTENU
        
        self.content_frame = ctk.CTkFrame(content_container, fg_color=COLORS["dark_bg"])
        self.content_frame.pack(side="right", fill="both", expand=True)
        
        # FOOTER
        self._create_footer(main_container)
    
    def _create_header(self, parent):
        """CrÃ©e le header avec logo et titre"""
        header = ctk.CTkFrame(parent, fg_color=COLORS["primary"], height=80)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        # Logo (on simule avec du texte stylisÃ©)
        logo_frame = ctk.CTkFrame(header, fg_color="transparent")
        logo_frame.pack(side="left", padx=20, pady=10)
        
        logo_text = ctk.CTkLabel(
            logo_frame,
            text="ðŸ ",
            font=("Arial", 28)
        )
        logo_text.pack()
        
        # Texte du header
        title = ctk.CTkLabel(
            header,
            text="WARP Solutions",
            font=("Segoe UI", 20, "bold"),
            text_color=COLORS["white"]
        )
        title.pack(side="left", padx=20, pady=20)
        
        # Statut du serveur
        self.server_status_label = ctk.CTkLabel(
            header,
            text="âšª Serveur",
            font=("Segoe UI", 10),
            text_color=COLORS["white"]
        )
        self.server_status_label.pack(side="right", padx=20, pady=20)
        self._update_server_status()
    
    def _create_sidebar(self, parent):
        """CrÃ©e la barre latÃ©rale de navigation"""
        sidebar = ctk.CTkFrame(parent, fg_color=COLORS["primary"], width=200)
        sidebar.pack(side="left", fill="y", padx=0, pady=0)
        sidebar.pack_propagate(False)
        
        # Titre du menu
        menu_title = ctk.CTkLabel(
            sidebar,
            text="MENU",
            font=("Segoe UI", 14, "bold"),
            text_color=COLORS["white"]
        )
        menu_title.pack(pady=20, padx=15)
        
        # Boutons du menu
        self.menu_buttons = {}
        
        menu_items = [
            ("ðŸ  Accueil", "home"),
            ("ðŸ“‹ Brochures", "brochures"),
            ("â³ Queue", "queue"),
            ("âš™ï¸ ParamÃ¨tres", "settings"),
            ("â„¹ï¸ Ã€ propos", "about"),
        ]
        
        for icon_text, page_id in menu_items:
            btn = ctk.CTkButton(
                sidebar,
                text=icon_text,
                font=("Segoe UI", 12),
                fg_color=COLORS["primary_light"],
                hover_color=COLORS["accent"],
                text_color=COLORS["white"],
                command=lambda p=page_id: self.show_page(p),
                corner_radius=8,
                height=45
            )
            btn.pack(pady=8, padx=10, fill="x")
            self.menu_buttons[page_id] = btn
        
        # SÃ©parateur
        separator = ctk.CTkFrame(sidebar, fg_color=COLORS["primary_light"], height=1)
        separator.pack(fill="x", pady=20, padx=10)
        
        # Boutons d'action en bas
        btn_quit = ctk.CTkButton(
            sidebar,
            text="ðŸšª Quitter",
            font=("Segoe UI", 11),
            fg_color=COLORS["accent"],
            hover_color="#c0392b",
            text_color=COLORS["white"],
            command=self.quit,
            corner_radius=8
        )
        btn_quit.pack(pady=10, padx=10, fill="x")
    
    def _create_footer(self, parent):
        """CrÃ©e le footer avec informations et statut"""
        footer = ctk.CTkFrame(parent, fg_color=COLORS["primary"], height=40)
        footer.pack(fill="x", padx=0, pady=0)
        footer.pack_propagate(False)
        
        self.status_label = ctk.CTkLabel(
            footer,
            text="SystÃ¨me prÃªt",
            font=("Segoe UI", 10),
            text_color=COLORS["white"]
        )
        self.status_label.pack(side="left", padx=15, pady=8)
        
        version_label = ctk.CTkLabel(
            footer,
            text="v3.0 | WARP Solutions",
            font=("Segoe UI", 9),
            text_color=COLORS["text_muted"]
        )
        version_label.pack(side="right", padx=15, pady=8)
    
    def show_page(self, page_id):
        """Affiche la page demandÃ©e"""
        self.current_page = page_id
        
        # Vider le contenu
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Mettre en avant le bouton menu
        for bid, btn in self.menu_buttons.items():
            if bid == page_id:
                btn.configure(fg_color=COLORS["accent"])
            else:
                btn.configure(fg_color=COLORS["primary_light"])
        
        # Afficher la page
        if page_id == "home":
            self.show_home()
        elif page_id == "brochures":
            self.show_brochures()
        elif page_id == "queue":
            self.show_queue()
        elif page_id == "settings":
            self.show_settings()
        elif page_id == "about":
            self.show_about()
    
    def show_home(self):
        """Page d'accueil"""
        # Scroll container
        scroll = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLORS["dark_bg"],
            scrollbar_button_color=COLORS["primary"],
            scrollbar_button_hover_color=COLORS["primary_light"]
        )
        scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Card d'accueil avec logo stylisÃ©
        card_welcome = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=12)
        card_welcome.pack(fill="x", pady=20)
        
        # Logo stylisÃ© ASCII
        logo_large = ctk.CTkLabel(
            card_welcome,
            text="ðŸ ",
            font=("Arial", 72),
            text_color=COLORS["primary"]
        )
        logo_large.pack(pady=20, padx=20)
        
        title_welcome = ctk.CTkLabel(
            card_welcome,
            text="Bienvenue",
            font=("Segoe UI", 32, "bold"),
            text_color=COLORS["white"]
        )
        title_welcome.pack(pady=(10, 5), padx=20)
        
        subtitle = ctk.CTkLabel(
            card_welcome,
            text="GÃ©nÃ©rateur de brochures immobiliÃ¨res professionnelles par IA",
            font=("Segoe UI", 14),
            text_color=COLORS["text_muted"]
        )
        subtitle.pack(pady=(5, 20), padx=20)
        
        # Features
        features_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        features_frame.pack(fill="x", pady=20)
        
        features = [
            ("ðŸ¤– IA Locale", "Ollama Llama 3.3 - 100% confidentiel sans cloud"),
            ("âš¡ Rapide", "GÃ©nÃ©ration: 30s-5min (selon GPU), PDF: 10-20s"),
            ("ðŸ“„ Professionnel", "Brochures Ã©lÃ©gantes en A4 multi-pages"),
            ("ðŸŽ¨ Personnalisation", "Modifier les templates HTML pour adapter le design"),
        ]
        
        for icon_title, description in features:
            feature_card = ctk.CTkFrame(features_frame, fg_color=COLORS["card_bg"], corner_radius=10)
            feature_card.pack(fill="x", pady=10, padx=20)
            
            title_feature = ctk.CTkLabel(
                feature_card,
                text=icon_title,
                font=("Segoe UI", 14, "bold"),
                text_color=COLORS["white"]
            )
            title_feature.pack(anchor="w", padx=20, pady=(10, 5))
            
            desc_feature = ctk.CTkLabel(
                feature_card,
                text=description,
                font=("Segoe UI", 12),
                text_color=COLORS["text_muted"]
            )
            desc_feature.pack(anchor="w", padx=20, pady=(5, 10))
        
        # Call to action
        cta_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        cta_frame.pack(fill="x", pady=30, padx=20)
        
        btn_start = ctk.CTkButton(
            cta_frame,
            text="ðŸš€ Commencer une nouvelle brochure",
            font=("Segoe UI", 14, "bold"),
            fg_color=COLORS["success"],
            hover_color="#229954",
            height=50,
            corner_radius=10,
            command=lambda: self.show_page("brochures")
        )
        btn_start.pack(fill="x")
    
    def show_brochures(self):
        """Page de gestion des brochures"""
        # Scroll container
        scroll = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLORS["dark_bg"],
            scrollbar_button_color=COLORS["primary"],
            scrollbar_button_hover_color=COLORS["primary_light"]
        )
        scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Titre
        title = ctk.CTkLabel(
            scroll,
            text="CrÃ©er une nouvelle brochure",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["white"]
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # === SECTION 1: INFORMATIONS DU BIEN ===
        section1_label = ctk.CTkLabel(
            scroll,
            text="ðŸ“ Informations gÃ©nÃ©rales",
            font=("Segoe UI", 16, "bold"),
            text_color=COLORS["primary"]
        )
        section1_label.pack(anchor="w", pady=(20, 10))
        
        section1_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        section1_card.pack(fill="x", pady=10)
        
        fields_1 = [
            ("Type de bien", "type"),
            ("Titre de l'annonce", "title"),
            ("Adresse", "address"),
            ("Prix (â‚¬)", "price")
        ]
        self.entries_1 = {}
        
        for label_text, key in fields_1:
            frame = ctk.CTkFrame(section1_card, fg_color="transparent")
            frame.pack(fill="x", pady=8, padx=15)
            label = ctk.CTkLabel(frame, text=label_text, font=("Segoe UI", 11), text_color=COLORS["white"], width=150)
            label.pack(side="left", padx=5)
            entry = ctk.CTkEntry(frame, placeholder_text=label_text, font=("Segoe UI", 11))
            entry.pack(side="left", fill="x", expand=True, padx=5)
            self.entries_1[key] = entry
        
        # === SECTION 2: CARACTÃ‰RISTIQUES ===
        section2_label = ctk.CTkLabel(
            scroll,
            text="ðŸ  CaractÃ©ristiques",
            font=("Segoe UI", 16, "bold"),
            text_color=COLORS["primary"]
        )
        section2_label.pack(anchor="w", pady=(20, 10))
        
        section2_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        section2_card.pack(fill="x", pady=10)
        
        grid_frame = ctk.CTkFrame(section2_card, fg_color="transparent")
        grid_frame.pack(fill="x", padx=15, pady=15)
        
        fields_grid = [
            ("PiÃ¨ces", "rooms", 0, 0),
            ("Chambres", "bedrooms", 0, 1),
            ("Salles de bain", "bathrooms", 0, 2),
            ("Habitable (mÂ²)", "habitable_area", 1, 0),
            ("Parcelle (mÂ²)", "plot_area", 1, 1),
            ("AnnÃ©e", "year_built", 1, 2),
        ]
        self.entries_2 = {}
        
        for label_text, key, row, col in fields_grid:
            cell = ctk.CTkFrame(grid_frame, fg_color="transparent")
            cell.grid(row=row, column=col, sticky="ew", padx=10, pady=10)
            label = ctk.CTkLabel(cell, text=label_text, font=("Segoe UI", 10), text_color=COLORS["text_muted"])
            label.pack(anchor="w")
            entry = ctk.CTkEntry(cell, placeholder_text=label_text, font=("Segoe UI", 10))
            entry.pack(fill="x")
            self.entries_2[key] = entry
        
        grid_frame.grid_columnconfigure(0, weight=1)
        grid_frame.grid_columnconfigure(1, weight=1)
        grid_frame.grid_columnconfigure(2, weight=1)
        
        # === SECTION 3: IMAGES ===
        section3_label = ctk.CTkLabel(
            scroll,
            text="ðŸ“¸ Photos du bien",
            font=("Segoe UI", 16, "bold"),
            text_color=COLORS["primary"]
        )
        section3_label.pack(anchor="w", pady=(20, 10))
        
        section3_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        section3_card.pack(fill="x", pady=10)
        
        images_frame = ctk.CTkFrame(section3_card, fg_color="transparent")
        images_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        self.image_count_label = ctk.CTkLabel(
            images_frame,
            text="0 image(s) sÃ©lectionnÃ©e(s)",
            font=("Segoe UI", 12),
            text_color=COLORS["text_muted"]
        )
        self.image_count_label.pack()
        
        btn_browse = ctk.CTkButton(
            images_frame,
            text="ðŸ“ SÃ©lectionner les images",
            font=("Segoe UI", 12),
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_light"],
            command=self.browse_images
        )
        btn_browse.pack(pady=10)
        
        # === APERÃ‡U DES IMAGES EN MINIATURES ===
        self.preview_images_frame = ctk.CTkFrame(section3_card, fg_color="transparent")
        self.preview_images_frame.pack(fill="x", padx=15, pady=10)
        
        # === SECTION 4: DESCRIPTION ===
        section4_label = ctk.CTkLabel(
            scroll,
            text="ðŸ“ Description brute du bien",
            font=("Segoe UI", 16, "bold"),
            text_color=COLORS["primary"]
        )
        section4_label.pack(anchor="w", pady=(20, 10))
        
        section4_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        section4_card.pack(fill="x", pady=10)
        
        self.description_textbox = ctk.CTkTextbox(section4_card, height=100, font=("Segoe UI", 11))
        self.description_textbox.pack(fill="both", expand=True, padx=15, pady=15)
        
        # === ACTIONS ===
        actions_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        actions_frame.pack(fill="x", pady=30)
        
        btn_generate = ctk.CTkButton(
            actions_frame,
            text="ðŸ¤– GÃ©nÃ©rer le texte avec l'IA",
            font=("Segoe UI", 13, "bold"),
            fg_color=COLORS["success"],
            hover_color="#229954",
            height=45,
            corner_radius=8,
            command=self.lancer_generation
        )
        btn_generate.pack(side="left", padx=5)
        
        self.btn_pdf = ctk.CTkButton(
            actions_frame,
            text="ðŸ“„ GÃ©nÃ©rer le PDF",
            font=("Segoe UI", 13, "bold"),
            fg_color=COLORS["accent"],
            hover_color="#c0392b",
            height=45,
            corner_radius=8,
            state="disabled",
            command=self.generer_pdf
        )
        self.btn_pdf.pack(side="left", padx=5)
    
    def show_settings(self):
        """Page des paramÃ¨tres"""
        scroll = ctk.CTkScrollableFrame(self.content_frame, fg_color=COLORS["dark_bg"])
        scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        title = ctk.CTkLabel(
            scroll,
            text="âš™ï¸ ParamÃ¨tres",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["white"]
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Card paramÃ¨tres serveur
        card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        card.pack(fill="x", pady=10)
        
        label = ctk.CTkLabel(
            card,
            text="ðŸ–¥ï¸ Serveur",
            font=("Segoe UI", 14, "bold"),
            text_color=COLORS["white"]
        )
        label.pack(anchor="w", padx=20, pady=(10, 5))
        
        server_info = ctk.CTkLabel(
            card,
            text=f"URL: {self.server_url}",
            font=("Segoe UI", 11),
            text_color=COLORS["text_muted"]
        )
        server_info.pack(anchor="w", padx=20, pady=5)
        
        # Bouton test
        btn_test = ctk.CTkButton(
            card,
            text="ðŸ”§ Tester la connexion",
            font=("Segoe UI", 11),
            fg_color=COLORS["primary"],
            command=lambda: self._check_server()
        )
        btn_test.pack(anchor="w", padx=20, pady=10)
    
    def show_queue(self):
        """Page de gestion de la queue de gÃ©nÃ©rations"""
        scroll = ctk.CTkScrollableFrame(self.content_frame, fg_color=COLORS["dark_bg"])
        scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Titre
        title = ctk.CTkLabel(
            scroll,
            text="[QUEUE] Generationen en attente",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["white"]
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Infos statut
        status_frame = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        status_frame.pack(fill="x", pady=(0, 20))
        
        self.queue_status_label = ctk.CTkLabel(
            status_frame,
            text="En attente de connexion serveur...",
            font=("Segoe UI", 12),
            text_color=COLORS["text_secondary"],
            justify="left"
        )
        self.queue_status_label.pack(anchor="w", padx=20, pady=20, fill="both")
        
        # Frame actions
        actions_frame = ctk.CTkFrame(scroll, fg_color=COLORS["dark_bg"])
        actions_frame.pack(fill="x", pady=20)
        
        btn_refresh = ctk.CTkButton(
            actions_frame,
            text="[REFRESH] Actualiser",
            font=("Segoe UI", 11),
            fg_color=COLORS["primary"],
            command=self._refresh_queue_status
        )
        btn_refresh.pack(side="left", padx=5)
        
        btn_back = ctk.CTkButton(
            actions_frame,
            text="[BACK] Retour brochures",
            font=("Segoe UI", 11),
            fg_color=COLORS["primary_light"],
            command=lambda: self.show_page("brochures")
        )
        btn_back.pack(side="left", padx=5)
        
        # List de tÃ¢ches
        self.queue_tasks_frame = ctk.CTkScrollableFrame(
            scroll,
            fg_color=COLORS["dark_bg"]
        )
        self.queue_tasks_frame.pack(fill="both", expand=True, pady=10)
        
        # Refresh initial
        self._refresh_queue_status()
    
    def _refresh_queue_status(self):
        """Rafraichir le statut de la queue"""
        try:
            response = requests.get(f"{self.server_url}/api/queue/status", timeout=5)
            if response.status_code == 200:
                data = response.json()
                
                # Vider et remplir
                for widget in self.queue_tasks_frame.winfo_children():
                    widget.destroy()
                
                # Afficher tÃ¢che courante
                if data.get("current"):
                    current = data["current"]
                    card = ctk.CTkFrame(
                        self.queue_tasks_frame,
                        fg_color=COLORS["card_bg"],
                        corner_radius=10
                    )
                    card.pack(fill="x", pady=10, padx=10)
                    
                    label = ctk.CTkLabel(
                        card,
                        text=f"EN COURS: {current['title']}",
                        font=("Segoe UI", 12, "bold"),
                        text_color="#FFD700",
                        justify="left"
                    )
                    label.pack(anchor="w", padx=15, pady=(10, 0))
                    
                    progress_label = ctk.CTkLabel(
                        card,
                        text=f"Progres: {current['progress']}% | {current['num_images']} images",
                        font=("Segoe UI", 10),
                        text_color=COLORS["text_secondary"],
                        justify="left"
                    )
                    progress_label.pack(anchor="w", padx=15, pady=(5, 10))
                
                # Afficher queue en attente
                pending = data.get("pending", 0)
                if pending > 0:
                    queue_label = ctk.CTkLabel(
                        self.queue_tasks_frame,
                        text=f"EN ATTENTE: {pending} tache(s)",
                        font=("Segoe UI", 12, "bold"),
                        text_color=COLORS["accent"],
                    )
                    queue_label.pack(anchor="w", pady=10, padx=10)
                
                # TÃ¢ches rÃ©cemment complÃ©tÃ©es
                completed = data.get("recent_completed", [])
                if completed:
                    completed_label = ctk.CTkLabel(
                        self.queue_tasks_frame,
                        text="RECEMMENT COMPLETEES:",
                        font=("Segoe UI", 12, "bold"),
                        text_color=COLORS["text_secondary"],
                    )
                    completed_label.pack(anchor="w", pady=(20, 10), padx=10)
                    
                    for task in completed:
                        card = ctk.CTkFrame(
                            self.queue_tasks_frame,
                            fg_color=COLORS["card_bg"],
                            corner_radius=10
                        )
                        card.pack(fill="x", pady=5, padx=10)
                        
                        text = f"[OK] {task['title']}"
                        if task.get("error_message"):
                            text = f"[ERROR] {task['title']}: {task['error_message']}"
                        
                        label = ctk.CTkLabel(
                            card,
                            text=text,
                            font=("Segoe UI", 10),
                            text_color=COLORS["text_secondary"],
                            justify="left"
                        )
                        label.pack(anchor="w", padx=15, pady=10)
                
                # Mise Ã  jour label statut
                self.queue_status_label.configure(
                    text=f"[STATUS] EN_COURS: {1 if data.get('current') else 0} | EN_ATTENTE: {pending} | TOTAL_QUEUE: {data.get('total_queue', 0)}"
                )
            else:
                self.queue_status_label.configure(
                    text="[ERROR] Erreur serveur - vÃ©rifiez la connexion"
                )
        except Exception as e:
            self.queue_status_label.configure(
                text=f"[ERROR] Impossible de se connecter au serveur: {str(e)}"
            )

    def show_about(self):
        """Page Ã€ propos"""
        scroll = ctk.CTkScrollableFrame(self.content_frame, fg_color=COLORS["dark_bg"])
        scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        title = ctk.CTkLabel(
            scroll,
            text="â„¹ï¸ Ã€ propos",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["white"]
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Card Ã  propos
        card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        card.pack(fill="x", pady=10, padx=20)
        
        about_text = """LITOS - Immobilier Professionnel v3.0

GÃ©nÃ©rateur de brochures immobiliÃ¨res assistÃ© par IA locale.

ðŸ¢ SystÃ¨me complet :
â€¢ Interface graphique moderne (CustomTkinter)
â€¢ Serveur backend Flask
â€¢ Moteur IA local (Ollama + Llama 3.3 42GB)
â€¢ GÃ©nÃ©ration PDF via wkhtmltopdf

âœ¨ CaractÃ©ristiques rÃ©elles :
â€¢ 100% local - ZÃ©ro donnÃ©es cloud
â€¢ ConfidentialitÃ© totale des documents
â€¢ GÃ©nÃ©ration: 30s-5min (selon GPU RTX 5090)
â€¢ PDF: 10-20 secondes
â€¢ Brochures de 5-25+ pages
â€¢ Images intÃ©grÃ©es en Base64

ðŸŽ¨ Personnalisation :
â€¢ Modifier templates/template.html pour le design
â€¢ Variables CSS : --color-primary, --color-text, etc.
â€¢ Layouts flexibles selon nombre d'images

âš ï¸ Limitations :
â€¢ Requires Ollama running locally
â€¢ wkhtmltopdf must be installed
â€¢ GPU recommandÃ© pour la performance

Â© 2026 Substi.ai - Tous droits rÃ©servÃ©s"""
        
        about_label = ctk.CTkLabel(
            card,
            text=about_text,
            font=("Segoe UI", 11),
            text_color=COLORS["text_light"],
            justify="left"
        )
        about_label.pack(anchor="w", padx=20, pady=20)
    
    def browse_images(self):
        """Parcourir et sÃ©lectionner des images"""
        files = filedialog.askopenfilenames(
            title="SÃ©lectionnez les images",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.gif"), ("Tous", "*.*")]
        )
        if files:
            self.property_data["images"] = list(files)
            self.image_count_label.configure(text=f"{len(files)} image(s) sÃ©lectionnÃ©e(s)")
            self.update_status(f"âœ“ {len(files)} image(s) ajoutÃ©e(s)", "success")
            
            # Afficher les aperÃ§us
            self._display_image_previews(files)
    
    def _display_image_previews(self, image_paths):
        """Affiche les aperÃ§us des images sÃ©lectionnÃ©es"""
        # Vider l'ancienne preview
        for widget in self.preview_images_frame.winfo_children():
            widget.destroy()
        
        # Label
        preview_label = ctk.CTkLabel(
            self.preview_images_frame,
            text="AperÃ§u des images :",
            font=("Segoe UI", 10),
            text_color=COLORS["text_muted"]
        )
        preview_label.pack(anchor="w", pady=(10, 5))
        
        # Container scrollable pour les miniatures
        preview_container = ctk.CTkScrollableFrame(
            self.preview_images_frame,
            fg_color="transparent",
            height=150,
            orientation="horizontal",
            scrollbar_button_color=COLORS["primary"],
            scrollbar_button_hover_color=COLORS["primary_light"]
        )
        preview_container.pack(fill="x", pady=10)
        
        # Afficher les miniatures
        for idx, img_path in enumerate(image_paths[:20]):  # Max 20 previews
            try:
                # Charger l'image
                img = Image.open(img_path)
                img.thumbnail((120, 120), Image.Resampling.LANCZOS)
                
                # Convertir en PhotoImage
                photo = ImageTk.PhotoImage(img)
                
                # Container pour chaque image
                img_card = ctk.CTkFrame(preview_container, fg_color=COLORS["border"], corner_radius=5)
                img_card.pack(side="left", padx=5, pady=5)
                
                # Label avec image
                img_label = ctk.CTkLabel(img_card, image=photo, text="")
                img_label.image = photo  # Garder une rÃ©fÃ©rence
                img_label.pack(padx=2, pady=2)
                
                # Nombre de l'image
                num_label = ctk.CTkLabel(
                    img_card,
                    text=f"#{idx+1}",
                    font=("Segoe UI", 9),
                    text_color=COLORS["text_muted"]
                )
                num_label.pack(pady=(2, 5))
            except Exception as e:
                # En cas d'erreur de chargement
                error_label = ctk.CTkLabel(
                    preview_container,
                    text=f"âŒ Erreur\nimg #{idx+1}",
                    font=("Segoe UI", 9),
                    text_color=COLORS["accent"]
                )
                error_label.pack(side="left", padx=5, pady=5)
        
        # Message si trop d'images
        if len(image_paths) > 20:
            more_label = ctk.CTkLabel(
                preview_container,
                text=f"+{len(image_paths)-20}\nimages",
                font=("Segoe UI", 10, "bold"),
                text_color=COLORS["text_muted"]
            )
            more_label.pack(side="left", padx=10)
    
    def lancer_generation(self):
        """Lance la gÃ©nÃ©ration d'annonce"""
        if not self.server_status["ok"]:
            self.update_status("âš ï¸ Serveur non disponible", "warning")
            return
        
        txt = self.description_textbox.get("0.0", "end").strip()
        if not txt:
            self.update_status("âš ï¸ Entrez une description", "warning")
            return
        
        self.update_status("ðŸ¤– GÃ©nÃ©ration en cours... (30s-5min selon le GPU)", "warning")
        threading.Thread(target=self.action_generer, args=(txt,), daemon=True).start()
    
    def action_generer(self, txt):
        """Appelle le serveur pour gÃ©nÃ©rer l'annonce"""
        try:
            r = requests.post(
                f"{self.server_url}/generate",
                json={"texte": txt},
                timeout=600  # 10 minutes - augmentÃ© pour les GPU lents
            )
            r.raise_for_status()
            data = r.json()
            annonce = data.get("annonce", "Erreur de gÃ©nÃ©ration")
            
            # Stocker l'annonce pour le PDF
            self.generated_annonce = annonce
            
            # CrÃ©er une fenÃªtre pour afficher le rÃ©sultat
            self._show_result_window(annonce)
            
            self.update_status("âœ“ Texte gÃ©nÃ©rÃ© avec succÃ¨s", "success")
            self.btn_pdf.configure(state="normal")
        except requests.exceptions.Timeout:
            self.update_status("âŒ Timeout (>10 min) - RÃ©essayez ou vÃ©rifiez Ollama", "error")
        except Exception as e:
            self.update_status(f"âŒ Erreur : {str(e)[:50]}", "error")
    
    def _show_result_window(self, text):
        """Affiche le rÃ©sultat dans une fenÃªtre"""
        result_window = ctk.CTkToplevel(self)
        result_window.title("RÃ©sultat - Annonce gÃ©nÃ©rÃ©e")
        result_window.geometry("800x600")
        result_window.attributes('-topmost', True)
        
        # Label
        label = ctk.CTkLabel(
            result_window,
            text="âœ¨ Annonce gÃ©nÃ©rÃ©e par l'IA",
            font=("Segoe UI", 14, "bold"),
            text_color=COLORS["primary"]
        )
        label.pack(pady=10, padx=10)
        
        # Textbox
        textbox = ctk.CTkTextbox(result_window, font=("Segoe UI", 11))
        textbox.pack(fill="both", expand=True, padx=10, pady=10)
        textbox.insert("0.0", text)
        textbox.configure(state="normal")
        
        # Boutons
        button_frame = ctk.CTkFrame(result_window, fg_color="transparent")
        button_frame.pack(fill="x", padx=10, pady=10)
        
        btn_copy = ctk.CTkButton(
            button_frame,
            text="ðŸ“‹ Copier",
            command=lambda: (result_window.clipboard_clear(), result_window.clipboard_append(text))
        )
        btn_copy.pack(side="left", padx=5)
        
        btn_close = ctk.CTkButton(
            button_frame,
            text="Fermer",
            command=result_window.destroy
        )
        btn_close.pack(side="right", padx=5)
    
    def generer_pdf(self):
        """GÃ©nÃ¨re le PDF"""
        if self.generated_annonce is None:
            self.update_status("âš ï¸ GÃ©nÃ©rez d'abord le texte IA", "warning")
            return
        
        self.btn_pdf.configure(state="disabled")
        self.update_status("ðŸ“„ GÃ©nÃ©ration du PDF...", "warning")
        threading.Thread(target=self.action_pdf, daemon=True).start()
    
    def action_pdf(self):
        """Appelle le serveur pour gÃ©nÃ©rer le PDF"""
        try:
            ann = self.generated_annonce
            
            # Sauvegarder les donnÃ©es entrÃ©es
            for key, entry in self.entries_1.items():
                self.property_data[key] = entry.get()
            for key, entry in self.entries_2.items():
                self.property_data[key] = entry.get()
            
            pdf_data = {
                "annonce": ann,
                "title": self.property_data.get("title", "PropriÃ©tÃ©"),
                "address": self.property_data.get("address", ""),
                "rooms": self.property_data.get("rooms", "N/A"),
                "habitable": self.property_data.get("habitable_area", "N/A"),
            }
            
            r = requests.post(
                f"{self.server_url}/export_pdf",
                json=pdf_data,
                timeout=120
            )
            r.raise_for_status()
            
            if r.status_code == 200:
                output_path = "Brochure_Litos.pdf"
                with open(output_path, 'wb') as f:
                    f.write(r.content)
                
                self.update_status("âœ“ PDF gÃ©nÃ©rÃ© ! Ouverture...", "success")
                try:
                    os.startfile(output_path)
                except:
                    pass
            else:
                self.update_status(f"âŒ Erreur PDF", "error")
        except Exception as e:
            self.update_status(f"âŒ Erreur : {str(e)[:50]}", "error")
        finally:
            self.btn_pdf.configure(state="normal")
    
    def _check_server(self):
        """VÃ©rifie la disponibilitÃ© du serveur"""
        try:
            r = requests.get(f"{self.server_url}/health", timeout=3)
            if r.status_code == 200:
                data = r.json()
                status = {
                    "ok": True,
                    "message": f"âœ“ Serveur OK (ModÃ¨le: {data.get('model', 'N/A')})"
                }
            else:
                status = {"ok": False, "message": "Serveur indisponible"}
        except:
            status = {"ok": False, "message": "Impossible de se connecter"}
        
        self.server_status = status
        self._update_server_status()
        if not status["ok"]:
            self.update_status(f"ðŸ”´ {status['message']}", "error")
        else:
            self.update_status(f"ðŸŸ¢ {status['message']}", "success")
        return status
    
    def _update_server_status(self):
        """Met Ã  jour l'affichage du statut du serveur"""
        if self.server_status["ok"]:
            self.server_status_label.configure(
                text="ðŸŸ¢ Serveur OK",
                text_color=COLORS["success"]
            )
        else:
            self.server_status_label.configure(
                text="ðŸ”´ Serveur âŒ",
                text_color=COLORS["accent"]
            )
    
    def update_status(self, message, color_type="gray"):
        """Met Ã  jour la barre de statut"""
        color_map = {
            "success": COLORS["success"],
            "warning": COLORS["warning"],
            "error": COLORS["accent"],
            "gray": COLORS["text_muted"]
        }
        self.status_label.configure(
            text=message,
            text_color=color_map.get(color_type, color_map["gray"])
        )
    
    def _check_updates_background(self):
        """VÃ©rifie les updates en background au dÃ©marrage"""
        try:
            time.sleep(2)  # Attendre que l'UI soit complÃ¨tement chargÃ©e
            update_available, new_version = check_for_updates()
            
            if update_available:
                self.update_status(f"ðŸ“¥ Nouvelle version disponible: {new_version}", "warning")
                self.analytics.log_update_available("1.0.0", new_version, False)
                
                # Optionnel: auto-install en arriÃ¨re-plan (commentÃ© par dÃ©faut)
                # result = install_update_if_available()
                # if result:
                #     self.update_status("âœ“ Mise Ã  jour installÃ©e. RedÃ©marrage...", "success")
        except Exception as e:
            pass  # Silencieux si vÃ©rification fail


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# POINT D'ENTRÃ‰E
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

if __name__ == "__main__":
    app = LitosApp()
    
    try:
        app.mainloop()
    finally:
        # Log app close
        if hasattr(app, 'analytics') and hasattr(app, 'start_time'):
            duration = int(time.time() - app.start_time)
            app.analytics.log_app_close(duration)

