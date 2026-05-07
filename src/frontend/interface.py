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
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import io
import base64
from pathlib import Path

# Ajouter le parent au path pour importer les modules
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Importer updater et analytics
from core.updater import WARPUpdater, check_for_updates, install_update_if_available
from core.analytics import get_analytics

# Essayer d'importer weasyprint (optionnel - peut avoir des dépendances système)
try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except (ImportError, OSError) as e:
    WEASYPRINT_AVAILABLE = False

# ═══════════════════════════════════════════════════════════════════════
# PALETTES DE COULEURS
# ═══════════════════════════════════════════════════════════════════════
COLORS = {
    "primary": "#18355d",      # Bleu marine principal
    "primary_light": "#1f4476", # Bleu marine plus clair
    "white": "#ffffff",         # Blanc
    "dark_bg": "#0f1419",       # Fond sombre
    "card_bg": "#1a2332",       # Fond des cartes
    "accent": "#e74c3c",        # Rouge/orange accent
    "success": "#27ae60",       # Vert succès
    "warning": "#f39c12",       # Orange warning
    "text_light": "#ecf0f1",    # Texte clair
    "text_muted": "#95a5a6",    # Texte muet
    "border": "#2c3e50",        # Bordures
}

# ═══════════════════════════════════════════════════════════════════════
# APPLICATION PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════

class LitosApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuration de la fenêtre
        self.title("WARP Solutions")
        self.geometry("1400x900")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        # Variables globales
        self.server_url = "http://localhost:5000"
        self.server_status = {"ok": False, "message": "Vérification..."}
        self.generation_running = False
        self.current_page = "home"  # Page actuelle (home, brochures, etc.)
        self.generated_annonce = None
        self.analytics = get_analytics()
        self.start_time = time.time()
        
        # Données du bien
        self.property_data = {
            "title": "", "address": "", "rooms": "", "bedrooms": "",
            "bathrooms": "", "habitable_area": "", "plot_area": "",
            "price": "", "description": "", "images": [], "map_url": "",
            "energy_class": "", "year_built": "", "condition": "",
            "heating": "", "type": ""
        }
        
        # Configurer le style global
        self._setup_styles()
        
        # Créer l'interface
        self._create_ui()
        
        # Vérifier le serveur (après création de l'UI)
        self._check_server()
        
        # Vérifier les updates en background
        threading.Thread(target=self._check_updates_background, daemon=True).start()
        
        # Log app start
        self.analytics.log_app_start("1.0.0")
        
        # Afficher la page d'accueil par défaut
        self.show_home()
    
    def _setup_styles(self):
        """Configure les styles CTK"""
        pass  # Les styles sont appliqués directement aux widgets
    
    def _create_ui(self):
        """Crée la structure principale de l'interface"""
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
        """Crée le header avec logo et titre"""
        header = ctk.CTkFrame(parent, fg_color=COLORS["primary"], height=80)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        # Logo (on simule avec du texte stylisé)
        logo_frame = ctk.CTkFrame(header, fg_color="transparent")
        logo_frame.pack(side="left", padx=20, pady=10)
        
        logo_text = ctk.CTkLabel(
            logo_frame,
            text="🏠",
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
            text="⚪ Serveur",
            font=("Segoe UI", 10),
            text_color=COLORS["white"]
        )
        self.server_status_label.pack(side="right", padx=20, pady=20)
        self._update_server_status()
    
    def _create_sidebar(self, parent):
        """Crée la barre latérale de navigation"""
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
            ("🏠 Accueil", "home"),
            ("📋 Brochures", "brochures"),
            ("⏳ Queue", "queue"),
            ("⚙️ Paramètres", "settings"),
            ("ℹ️ À propos", "about"),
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
        
        # Séparateur
        separator = ctk.CTkFrame(sidebar, fg_color=COLORS["primary_light"], height=1)
        separator.pack(fill="x", pady=20, padx=10)
        
        # Boutons d'action en bas
        btn_quit = ctk.CTkButton(
            sidebar,
            text="🚪 Quitter",
            font=("Segoe UI", 11),
            fg_color=COLORS["accent"],
            hover_color="#c0392b",
            text_color=COLORS["white"],
            command=self.quit,
            corner_radius=8
        )
        btn_quit.pack(pady=10, padx=10, fill="x")
    
    def _create_footer(self, parent):
        """Crée le footer avec informations et statut"""
        footer = ctk.CTkFrame(parent, fg_color=COLORS["primary"], height=40)
        footer.pack(fill="x", padx=0, pady=0)
        footer.pack_propagate(False)
        
        self.status_label = ctk.CTkLabel(
            footer,
            text="Système prêt",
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
        """Affiche la page demandée"""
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
        
        # Card d'accueil avec logo stylisé
        card_welcome = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=12)
        card_welcome.pack(fill="x", pady=20)
        
        # Logo stylisé ASCII
        logo_large = ctk.CTkLabel(
            card_welcome,
            text="🏠",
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
            text="Générateur de brochures immobilières professionnelles par IA",
            font=("Segoe UI", 14),
            text_color=COLORS["text_muted"]
        )
        subtitle.pack(pady=(5, 20), padx=20)
        
        # Features
        features_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        features_frame.pack(fill="x", pady=20)
        
        features = [
            ("🤖 IA Locale", "Ollama Llama 3.3 - 100% confidentiel sans cloud"),
            ("⚡ Rapide", "Génération: 30s-5min (selon GPU), PDF: 10-20s"),
            ("📄 Professionnel", "Brochures élégantes en A4 multi-pages"),
            ("🎨 Personnalisation", "Modifier les templates HTML pour adapter le design"),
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
            text="🚀 Commencer une nouvelle brochure",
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
            text="Créer une nouvelle brochure",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["white"]
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # === SECTION 1: INFORMATIONS DU BIEN ===
        section1_label = ctk.CTkLabel(
            scroll,
            text="📍 Informations générales",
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
            ("Prix (€)", "price")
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
        
        # === SECTION 2: CARACTÉRISTIQUES ===
        section2_label = ctk.CTkLabel(
            scroll,
            text="🏠 Caractéristiques",
            font=("Segoe UI", 16, "bold"),
            text_color=COLORS["primary"]
        )
        section2_label.pack(anchor="w", pady=(20, 10))
        
        section2_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        section2_card.pack(fill="x", pady=10)
        
        grid_frame = ctk.CTkFrame(section2_card, fg_color="transparent")
        grid_frame.pack(fill="x", padx=15, pady=15)
        
        fields_grid = [
            ("Pièces", "rooms", 0, 0),
            ("Chambres", "bedrooms", 0, 1),
            ("Salles de bain", "bathrooms", 0, 2),
            ("Habitable (m²)", "habitable_area", 1, 0),
            ("Parcelle (m²)", "plot_area", 1, 1),
            ("Année", "year_built", 1, 2),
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
            text="📸 Photos du bien",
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
            text="0 image(s) sélectionnée(s)",
            font=("Segoe UI", 12),
            text_color=COLORS["text_muted"]
        )
        self.image_count_label.pack()
        
        btn_browse = ctk.CTkButton(
            images_frame,
            text="📁 Sélectionner les images",
            font=("Segoe UI", 12),
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_light"],
            command=self.browse_images
        )
        btn_browse.pack(pady=10)
        
        # === APERÇU DES IMAGES EN MINIATURES ===
        self.preview_images_frame = ctk.CTkFrame(section3_card, fg_color="transparent")
        self.preview_images_frame.pack(fill="x", padx=15, pady=10)
        
        # === SECTION 4: DESCRIPTION ===
        section4_label = ctk.CTkLabel(
            scroll,
            text="📝 Description brute du bien",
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
            text="🤖 Générer le texte avec l'IA",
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
            text="📄 Générer le PDF",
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
        """Page des paramètres"""
        scroll = ctk.CTkScrollableFrame(self.content_frame, fg_color=COLORS["dark_bg"])
        scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        title = ctk.CTkLabel(
            scroll,
            text="⚙️ Paramètres",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["white"]
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Card paramètres serveur
        card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        card.pack(fill="x", pady=10)
        
        label = ctk.CTkLabel(
            card,
            text="🖥️ Serveur",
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
            text="🔧 Tester la connexion",
            font=("Segoe UI", 11),
            fg_color=COLORS["primary"],
            command=lambda: self._check_server()
        )
        btn_test.pack(anchor="w", padx=20, pady=10)
    
    def show_queue(self):
        """Page de gestion de la queue de générations"""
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
        
        # List de tâches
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
                
                # Afficher tâche courante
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
                
                # Tâches récemment complétées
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
                
                # Mise à jour label statut
                self.queue_status_label.configure(
                    text=f"[STATUS] EN_COURS: {1 if data.get('current') else 0} | EN_ATTENTE: {pending} | TOTAL_QUEUE: {data.get('total_queue', 0)}"
                )
            else:
                self.queue_status_label.configure(
                    text="[ERROR] Erreur serveur - vérifiez la connexion"
                )
        except Exception as e:
            self.queue_status_label.configure(
                text=f"[ERROR] Impossible de se connecter au serveur: {str(e)}"
            )

    def show_about(self):
        """Page À propos"""
        scroll = ctk.CTkScrollableFrame(self.content_frame, fg_color=COLORS["dark_bg"])
        scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        title = ctk.CTkLabel(
            scroll,
            text="ℹ️ À propos",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["white"]
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Card à propos
        card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=10)
        card.pack(fill="x", pady=10, padx=20)
        
        about_text = """LITOS - Immobilier Professionnel v3.0

Générateur de brochures immobilières assisté par IA locale.

🏢 Système complet :
• Interface graphique moderne (CustomTkinter)
• Serveur backend Flask
• Moteur IA local (Ollama + Llama 3.3 42GB)
• Génération PDF via wkhtmltopdf

✨ Caractéristiques réelles :
• 100% local - Zéro données cloud
• Confidentialité totale des documents
• Génération: 30s-5min (selon GPU RTX 5090)
• PDF: 10-20 secondes
• Brochures de 5-25+ pages
• Images intégrées en Base64

🎨 Personnalisation :
• Modifier templates/template.html pour le design
• Variables CSS : --color-primary, --color-text, etc.
• Layouts flexibles selon nombre d'images

⚠️ Limitations :
• Requires Ollama running locally
• wkhtmltopdf must be installed
• GPU recommandé pour la performance

© 2026 Substi.ai - Tous droits réservés"""
        
        about_label = ctk.CTkLabel(
            card,
            text=about_text,
            font=("Segoe UI", 11),
            text_color=COLORS["text_light"],
            justify="left"
        )
        about_label.pack(anchor="w", padx=20, pady=20)
    
    def browse_images(self):
        """Parcourir et sélectionner des images"""
        files = filedialog.askopenfilenames(
            title="Sélectionnez les images",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.gif"), ("Tous", "*.*")]
        )
        if files:
            self.property_data["images"] = list(files)
            self.image_count_label.configure(text=f"{len(files)} image(s) sélectionnée(s)")
            self.update_status(f"✓ {len(files)} image(s) ajoutée(s)", "success")
            
            # Afficher les aperçus
            self._display_image_previews(files)
    
    def _display_image_previews(self, image_paths):
        """Affiche les aperçus des images sélectionnées"""
        # Vider l'ancienne preview
        for widget in self.preview_images_frame.winfo_children():
            widget.destroy()
        
        # Label
        preview_label = ctk.CTkLabel(
            self.preview_images_frame,
            text="Aperçu des images :",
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
                img_label.image = photo  # Garder une référence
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
                    text=f"❌ Erreur\nimg #{idx+1}",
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
        """Lance la génération d'annonce"""
        if not self.server_status["ok"]:
            self.update_status("⚠️ Serveur non disponible", "warning")
            return
        
        txt = self.description_textbox.get("0.0", "end").strip()
        if not txt:
            self.update_status("⚠️ Entrez une description", "warning")
            return
        
        self.update_status("🤖 Génération en cours... (30s-5min selon le GPU)", "warning")
        threading.Thread(target=self.action_generer, args=(txt,), daemon=True).start()
    
    def action_generer(self, txt):
        """Appelle le serveur pour générer l'annonce"""
        try:
            r = requests.post(
                f"{self.server_url}/generate",
                json={"texte": txt},
                timeout=600  # 10 minutes - augmenté pour les GPU lents
            )
            r.raise_for_status()
            data = r.json()
            annonce = data.get("annonce", "Erreur de génération")
            
            # Stocker l'annonce pour le PDF
            self.generated_annonce = annonce
            
            # Créer une fenêtre pour afficher le résultat
            self._show_result_window(annonce)
            
            self.update_status("✓ Texte généré avec succès", "success")
            self.btn_pdf.configure(state="normal")
        except requests.exceptions.Timeout:
            self.update_status("❌ Timeout (>10 min) - Réessayez ou vérifiez Ollama", "error")
        except Exception as e:
            self.update_status(f"❌ Erreur : {str(e)[:50]}", "error")
    
    def _show_result_window(self, text):
        """Affiche le résultat dans une fenêtre"""
        result_window = ctk.CTkToplevel(self)
        result_window.title("Résultat - Annonce générée")
        result_window.geometry("800x600")
        result_window.attributes('-topmost', True)
        
        # Label
        label = ctk.CTkLabel(
            result_window,
            text="✨ Annonce générée par l'IA",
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
            text="📋 Copier",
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
        """Génère le PDF"""
        if self.generated_annonce is None:
            self.update_status("⚠️ Générez d'abord le texte IA", "warning")
            return
        
        self.btn_pdf.configure(state="disabled")
        self.update_status("📄 Génération du PDF...", "warning")
        threading.Thread(target=self.action_pdf, daemon=True).start()
    
    def action_pdf(self):
        """Appelle le serveur pour générer le PDF"""
        try:
            ann = self.generated_annonce
            
            # Sauvegarder les données entrées
            for key, entry in self.entries_1.items():
                self.property_data[key] = entry.get()
            for key, entry in self.entries_2.items():
                self.property_data[key] = entry.get()
            
            pdf_data = {
                "annonce": ann,
                "title": self.property_data.get("title", "Propriété"),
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
                
                self.update_status("✓ PDF généré ! Ouverture...", "success")
                try:
                    os.startfile(output_path)
                except:
                    pass
            else:
                self.update_status(f"❌ Erreur PDF", "error")
        except Exception as e:
            self.update_status(f"❌ Erreur : {str(e)[:50]}", "error")
        finally:
            self.btn_pdf.configure(state="normal")
    
    def _check_server(self):
        """Vérifie la disponibilité du serveur"""
        try:
            r = requests.get(f"{self.server_url}/health", timeout=3)
            if r.status_code == 200:
                data = r.json()
                status = {
                    "ok": True,
                    "message": f"✓ Serveur OK (Modèle: {data.get('model', 'N/A')})"
                }
            else:
                status = {"ok": False, "message": "Serveur indisponible"}
        except:
            status = {"ok": False, "message": "Impossible de se connecter"}
        
        self.server_status = status
        self._update_server_status()
        if not status["ok"]:
            self.update_status(f"🔴 {status['message']}", "error")
        else:
            self.update_status(f"🟢 {status['message']}", "success")
        return status
    
    def _update_server_status(self):
        """Met à jour l'affichage du statut du serveur"""
        if self.server_status["ok"]:
            self.server_status_label.configure(
                text="🟢 Serveur OK",
                text_color=COLORS["success"]
            )
        else:
            self.server_status_label.configure(
                text="🔴 Serveur ❌",
                text_color=COLORS["accent"]
            )
    
    def update_status(self, message, color_type="gray"):
        """Met à jour la barre de statut"""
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
        """Vérifie les updates en background au démarrage"""
        try:
            time.sleep(2)  # Attendre que l'UI soit complètement chargée
            update_available, new_version = check_for_updates()
            
            if update_available:
                # Toute interaction UI doit être exécutée sur le thread principal.
                self.after(0, lambda: self._prompt_and_install_update(new_version))
        except Exception as e:
            pass  # Silencieux si vérification fail

    def _prompt_and_install_update(self, new_version: str):
        """Demande confirmation puis lance l'auto-install de la mise à jour."""
        self.update_status(f"📥 Nouvelle version disponible: {new_version}", "warning")
        self.analytics.log_update_available("1.0.0", new_version, False)

        confirm = messagebox.askyesno(
            "Mise à jour disponible",
            (
                f"Une nouvelle version ({new_version}) est disponible.\n\n"
                "Voulez-vous télécharger et installer la mise à jour maintenant ?\n"
                "L'application redémarrera automatiquement."
            ),
            parent=self,
        )
        if not confirm:
            self.update_status("Mise à jour reportée.", "gray")
            return

        self.update_status("📦 Installation de la mise à jour...", "warning")
        threading.Thread(target=self._run_auto_install_update, daemon=True).start()

    def _run_auto_install_update(self):
        """Exécute l'installation en background puis met à jour le statut UI."""
        try:
            result = install_update_if_available()
            if result:
                self.after(0, lambda: self.update_status("✓ Mise à jour installée. Redémarrage...", "success"))
            else:
                self.after(0, lambda: self.update_status("❌ Échec de la mise à jour automatique.", "error"))
        except Exception:
            self.after(0, lambda: self.update_status("❌ Erreur pendant la mise à jour.", "error"))


# ═══════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ═══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = LitosApp()
    
    try:
        app.mainloop()
    finally:
        # Log app close
        if hasattr(app, 'analytics') and hasattr(app, 'start_time'):
            duration = int(time.time() - app.start_time)
            app.analytics.log_app_close(duration)

