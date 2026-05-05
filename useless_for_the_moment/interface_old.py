import customtkinter as ctk
import requests
import os
import threading
import time
from tkinter import filedialog
from PIL import Image, ImageTk
import io

# Essayer d'importer weasyprint (optionnel - peut avoir des dépendances système)
try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except (ImportError, OSError) as e:
    WEASYPRINT_AVAILABLE = False

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Litos Immobilier - Système Substi.ai")
        self.geometry("1200x800")
        ctk.set_appearance_mode("dark")
        
        # Vérifier la connexion au serveur au démarrage
        self.server_url = "http://localhost:5000"
        self.server_status = self._check_server()
        self.generation_running = False
        self.generation_start_time = 0
        
        # Variables pour l'aperçu
        self.preview_zoom = 1.0
        self.preview_image_tk = None
        
        # Données du bien
        self.property_data = {
            "title": "",
            "address": "",
            "rooms": "",
            "bedrooms": "",
            "bathrooms": "",
            "habitable_area": "",
            "plot_area": "",
            "price": "",
            "description": "",
            "images": [],
            "map_url": "",
            "energy_class": "",
            "year_built": "",
            "condition": "",
            "heating": "",
            "type": ""
        }
        
        # === HEADER ===
        self.header_frame = ctk.CTkFrame(self, fg_color="#18355d", height=60)
        self.header_frame.pack(fill="x", padx=0, pady=0)
        self.header_frame.pack_propagate(False)
        
        header_label = ctk.CTkLabel(
            self.header_frame,
            text="🏠 LITOS IMMOBILIER - Générateur de Brochures",
            font=("Arial", 16, "bold"),
            text_color="white"
        )
        header_label.pack(side="left", padx=20, pady=10)
        
        # === MAIN CONTAINER avec TABS ===
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Créer les tabs
        self.tab_property = self.tabview.add("📋 Propriété")
        self.tab_images = self.tabview.add("📸 Images & Carte")
        self.tab_generation = self.tabview.add("✨ Génération IA")
        self.tab_preview = self.tabview.add("👁️ Aperçu")
        
        # === TAB 1: PROPRIÉTÉ ===
        self._setup_property_tab()
        
        # === TAB 2: IMAGES & CARTE ===
        self._setup_images_tab()
        
        # === TAB 3: GÉNÉRATION IA ===
        self._setup_generation_tab()
        
        # === TAB 4: APERÇU ===
        self._setup_preview_tab()
        
        # === FOOTER / STATUS ===
        self.footer_frame = ctk.CTkFrame(self, fg_color="#1a1a1a", height=40)
        self.footer_frame.pack(fill="x", padx=0, pady=0)
        self.footer_frame.pack_propagate(False)
        
        self.status_label = ctk.CTkLabel(
            self.footer_frame,
            text="Système prêt",
            text_color="gray",
            font=("Arial", 10)
        )
        self.status_label.pack(side="left", padx=20, pady=8)
        
        # Afficher l'état du serveur
        if not self.server_status["ok"]:
            self.status_label.configure(
                text=f"⚠️  Serveur non disponible : {self.server_status['message']}", 
                text_color="red"
            )
    
    def _setup_property_tab(self):
        """Configuration de l'onglet Propriété"""
        scroll = ctk.CTkScrollableFrame(self.tab_property)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Section: Informations de base
        section1 = ctk.CTkLabel(scroll, text="📍 Informations Générales", font=("Arial", 14, "bold"), text_color="#18355d")
        section1.pack(anchor="w", pady=(20, 10))
        
        fields_1 = [
            ("Type de bien", "type"),
            ("Titre de l'annonce", "title"),
            ("Adresse", "address"),
            ("Prix", "price")
        ]
        self.entries_1 = {}
        for label_text, key in fields_1:
            frame = ctk.CTkFrame(scroll, fg_color="transparent")
            frame.pack(fill="x", pady=5)
            label = ctk.CTkLabel(frame, text=label_text, width=150)
            label.pack(side="left", padx=5)
            entry = ctk.CTkEntry(frame)
            entry.pack(side="left", fill="x", expand=True, padx=5)
            self.entries_1[key] = entry
        
        # Section: Caractéristiques
        section2 = ctk.CTkLabel(scroll, text="🏠 Caractéristiques", font=("Arial", 14, "bold"), text_color="#18355d")
        section2.pack(anchor="w", pady=(20, 10))
        
        # Grid pour les caractéristiques
        grid_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        grid_frame.pack(fill="x", pady=5)
        
        fields_grid = [
            ("Pièces", "rooms", 0, 0),
            ("Chambres", "bedrooms", 0, 1),
            ("Salles de bain", "bathrooms", 0, 2),
            ("Surface habitable (m²)", "habitable_area", 1, 0),
            ("Surface parcelle (m²)", "plot_area", 1, 1),
            ("Année de construction", "year_built", 1, 2),
        ]
        self.entries_2 = {}
        for label_text, key, row, col in fields_grid:
            cell = ctk.CTkFrame(grid_frame, fg_color="transparent")
            cell.grid(row=row, column=col, sticky="ew", padx=5, pady=5)
            label = ctk.CTkLabel(cell, text=label_text, font=("Arial", 10))
            label.pack(anchor="w")
            entry = ctk.CTkEntry(cell, width=150)
            entry.pack(fill="x")
            self.entries_2[key] = entry
        
        grid_frame.grid_columnconfigure(0, weight=1)
        grid_frame.grid_columnconfigure(1, weight=1)
        grid_frame.grid_columnconfigure(2, weight=1)
        
        # Section: Détails supplémentaires
        section3 = ctk.CTkLabel(scroll, text="🔧 Détails Supplémentaires", font=("Arial", 14, "bold"), text_color="#18355d")
        section3.pack(anchor="w", pady=(20, 10))
        
        fields_3 = [
            ("État du bien", "condition"),
            ("Chauffage", "heating"),
            ("Classe énergétique", "energy_class"),
        ]
        self.entries_3 = {}
        for label_text, key in fields_3:
            frame = ctk.CTkFrame(scroll, fg_color="transparent")
            frame.pack(fill="x", pady=5)
            label = ctk.CTkLabel(frame, text=label_text, width=150)
            label.pack(side="left", padx=5)
            entry = ctk.CTkEntry(frame)
            entry.pack(side="left", fill="x", expand=True, padx=5)
            self.entries_3[key] = entry
        
        # Bouton Sauvegarder
        save_btn = ctk.CTkButton(
            scroll,
            text="💾 Sauvegarder les informations",
            command=self.save_property_data,
            fg_color="#27ae60"
        )
        save_btn.pack(pady=20, fill="x")
    
    def _setup_images_tab(self):
        """Configuration de l'onglet Images & Carte"""
        # === GALERIE D'IMAGES ===
        img_label = ctk.CTkLabel(self.tab_images, text="📸 Galerie d'images", font=("Arial", 13, "bold"))
        img_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        # Zone drag-drop pour images
        self.image_drop_zone = ctk.CTkFrame(self.tab_images, fg_color="#2a2a2a", border_width=2, border_color="#18355d")
        self.image_drop_zone.pack(fill="both", expand=True, padx=10, pady=10)
        
        drop_label = ctk.CTkLabel(
            self.image_drop_zone,
            text="🖼️ Glissez-déposez vos images ici\n(JPG, PNG - min. 20 images recommandées)\n\nou cliquez pour parcourir",
            font=("Arial", 12),
            text_color="gray"
        )
        drop_label.pack(expand=True)
        
        # Bouton parcourir
        button_frame = ctk.CTkFrame(self.image_drop_zone, fg_color="transparent")
        button_frame.pack(pady=10)
        
        browse_btn = ctk.CTkButton(
            button_frame,
            text="📁 Parcourir des images",
            command=self.browse_images,
            fg_color="#18355d"
        )
        browse_btn.pack(side="left", padx=5)
        
        # Affichage du nombre d'images
        self.image_count_label = ctk.CTkLabel(button_frame, text="0 image(s)", text_color="gray")
        self.image_count_label.pack(side="left", padx=15)
        
        # === SECTION CARTE ===
        map_label = ctk.CTkLabel(self.tab_images, text="🗺️ Localisation du bien", font=("Arial", 13, "bold"))
        map_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        # Zone placeholder pour la carte
        self.map_frame = ctk.CTkFrame(self.tab_images, fg_color="#2a2a2a", height=300)
        self.map_frame.pack(fill="both", padx=10, pady=10)
        
        map_placeholder = ctk.CTkLabel(
            self.map_frame,
            text="🗺️ Aperçu de la carte\n\nLatitude et Longitude seront utilisées\npour générer la carte",
            font=("Arial", 12),
            text_color="gray"
        )
        map_placeholder.pack(expand=True)
        
        # Champs pour coordonnées
        coord_frame = ctk.CTkFrame(self.tab_images, fg_color="transparent")
        coord_frame.pack(fill="x", padx=10, pady=10)
        
        lat_label = ctk.CTkLabel(coord_frame, text="Latitude:", width=80)
        lat_label.pack(side="left", padx=5)
        self.latitude_entry = ctk.CTkEntry(coord_frame, width=150)
        self.latitude_entry.pack(side="left", padx=5)
        
        lon_label = ctk.CTkLabel(coord_frame, text="Longitude:", width=80)
        lon_label.pack(side="left", padx=10)
        self.longitude_entry = ctk.CTkEntry(coord_frame, width=150)
        self.longitude_entry.pack(side="left", padx=5)
        
        map_btn = ctk.CTkButton(
            coord_frame,
            text="🔍 Charger la carte",
            command=self.load_map,
            fg_color="#18355d"
        )
        map_btn.pack(side="left", padx=10)
    
    def _setup_generation_tab(self):
        """Configuration de l'onglet Génération IA"""
        # Description brute
        desc_label = ctk.CTkLabel(
            self.tab_generation,
            text="📝 Description brute du bien",
            font=("Arial", 13, "bold")
        )
        desc_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        self.description_textbox = ctk.CTkTextbox(self.tab_generation, height=150)
        self.description_textbox.pack(fill="both", expand=False, padx=10, pady=5)
        
        # Bouton générer
        button_frame = ctk.CTkFrame(self.tab_generation, fg_color="transparent")
        button_frame.pack(fill="x", padx=10, pady=10)
        
        self.btn_gen = ctk.CTkButton(
            button_frame,
            text="🤖 Générer l'annonce avec l'IA",
            command=self.lancer_generation,
            fg_color="#18355d",
            font=("Arial", 12, "bold")
        )
        self.btn_gen.pack(side="left", padx=5)
        
        clear_btn = ctk.CTkButton(
            button_frame,
            text="🗑️ Effacer",
            command=lambda: self.resultat_textbox.delete("0.0", "end"),
            fg_color="#555"
        )
        clear_btn.pack(side="left", padx=5)
        
        # Résultat
        result_label = ctk.CTkLabel(
            self.tab_generation,
            text="✨ Annonce générée par l'IA",
            font=("Arial", 13, "bold")
        )
        result_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        self.resultat_textbox = ctk.CTkTextbox(self.tab_generation)
        self.resultat_textbox.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Actions
        action_frame = ctk.CTkFrame(self.tab_generation, fg_color="transparent")
        action_frame.pack(fill="x", padx=10, pady=10)
        
        self.btn_pdf = ctk.CTkButton(
            action_frame,
            text="📄 Générer la brochure PDF",
            command=self.generer_pdf,
            fg_color="#27ae60",
            state="disabled",
            font=("Arial", 12, "bold")
        )
        self.btn_pdf.pack(side="left", padx=5)
        
        copy_btn = ctk.CTkButton(
            action_frame,
            text="📋 Copier le texte",
            command=self.copy_text,
            fg_color="#555"
        )
        copy_btn.pack(side="left", padx=5)
    
    def _setup_preview_tab(self):
        """Configuration de l'onglet Aperçu"""
        # === HEADER APERÇU ===
        header_frame = ctk.CTkFrame(self.tab_preview, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        preview_label = ctk.CTkLabel(
            header_frame,
            text="👁️ Aperçu de la brochure",
            font=("Arial", 13, "bold")
        )
        preview_label.pack(side="left", padx=5)
        
        # Boutons d'action
        refresh_btn = ctk.CTkButton(
            header_frame,
            text="🔄 Actualiser",
            command=self.refresh_preview,
            fg_color="#18355d",
            width=120
        )
        refresh_btn.pack(side="right", padx=5)
        
        # === ZONE D'APERÇU ===
        # Zone d'aperçu textbox
        self.preview_frame = ctk.CTkTextbox(self.tab_preview)
        self.preview_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Affichage du statut
        self.preview_status_label = ctk.CTkLabel(
            self.tab_preview,
            text="Cliquez sur 'Actualiser' pour voir l'aperçu",
            text_color="gray",
            font=("Arial", 10)
        )
        self.preview_status_label.pack(pady=5)
    
    def save_property_data(self):
        """Sauvegarde les données du bien"""
        # Récupérer toutes les données des entrées
        for key, entry in self.entries_1.items():
            self.property_data[key] = entry.get()
        for key, entry in self.entries_2.items():
            self.property_data[key] = entry.get()
        for key, entry in self.entries_3.items():
            self.property_data[key] = entry.get()
        
        self.update_status("✓ Informations sauvegardées", "green")
    
    def browse_images(self):
        """Parcourir et sélectionner des images"""
        files = filedialog.askopenfilenames(
            title="Sélectionnez les images",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.gif"), ("Tous", "*.*")]
        )
        if files:
            self.property_data["images"] = list(files)
            self.image_count_label.configure(text=f"{len(files)} image(s)")
            self.update_status(f"✓ {len(files)} image(s) ajoutée(s)", "green")
    
    def load_map(self):
        """Charger la carte avec les coordonnées"""
        lat = self.latitude_entry.get()
        lon = self.longitude_entry.get()
        
        if lat and lon:
            self.property_data["map_url"] = f"https://maps.google.com/?q={lat},{lon}"
            self.update_status(f"✓ Carte chargée pour {lat}, {lon}", "green")
        else:
            self.update_status("⚠️ Veuillez entrer les coordonnées", "orange")
    
    def copy_text(self):
        """Copier le texte de l'annonce"""
        text = self.resultat_textbox.get("0.0", "end").strip()
        if text:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.update_status("✓ Texte copié", "green")
        else:
            self.update_status("⚠️ Aucun texte à copier", "orange")
    
    def refresh_preview(self):
        """Actualiser l'aperçu de la brochure"""
        preview_text = self._generate_preview()
        self.preview_frame.delete("0.0", "end")
        self.preview_frame.insert("0.0", preview_text)
        self.update_status("✓ Aperçu généré", "green")
    
    def _generate_preview(self):
        """Générer le texte d'aperçu"""
        preview = "═══════════════════════════════════════════════════\n"
        preview += f"             BROCHURE - APERÇU\n"
        preview += "═══════════════════════════════════════════════════\n\n"
        
        preview += "📋 INFORMATIONS GÉNÉRALES\n"
        preview += f"  Type: {self.property_data.get('type', 'N/A')}\n"
        preview += f"  Titre: {self.property_data.get('title', 'N/A')}\n"
        preview += f"  Adresse: {self.property_data.get('address', 'N/A')}\n"
        preview += f"  Prix: {self.property_data.get('price', 'N/A')} €\n\n"
        
        preview += "🏠 CARACTÉRISTIQUES\n"
        preview += f"  Pièces: {self.property_data.get('rooms', 'N/A')}\n"
        preview += f"  Chambres: {self.property_data.get('bedrooms', 'N/A')}\n"
        preview += f"  Salles de bain: {self.property_data.get('bathrooms', 'N/A')}\n"
        preview += f"  Surface habitable: {self.property_data.get('habitable_area', 'N/A')} m²\n"
        preview += f"  Surface parcelle: {self.property_data.get('plot_area', 'N/A')} m²\n"
        preview += f"  Année de construction: {self.property_data.get('year_built', 'N/A')}\n\n"
        
        preview += "🔧 DÉTAILS SUPPLÉMENTAIRES\n"
        preview += f"  État: {self.property_data.get('condition', 'N/A')}\n"
        preview += f"  Chauffage: {self.property_data.get('heating', 'N/A')}\n"
        preview += f"  Classe énergétique: {self.property_data.get('energy_class', 'N/A')}\n\n"
        
        preview += "📸 IMAGES\n"
        preview += f"  Nombre d'images: {len(self.property_data.get('images', []))}\n\n"
        
        preview += "🗺️ LOCALISATION\n"
        preview += f"  Latitude: {self.latitude_entry.get() or 'N/A'}\n"
        preview += f"  Longitude: {self.longitude_entry.get() or 'N/A'}\n\n"
        
        preview += "✨ ANNONCE IA\n"
        annonce = self.resultat_textbox.get("0.0", "end").strip()
        if annonce:
            preview += annonce[:500] + ("..." if len(annonce) > 500 else "")
        else:
            preview += "[Pas encore générée]"
        
        return preview
    
    def update_preview_image(self):
        """Générer et afficher l'aperçu image temps réel"""
        if not WEASYPRINT_AVAILABLE:
            self.update_status("⚠️ Weasyprint non disponible", "orange")
            return
        
        self.preview_status_label.configure(text="⏳ Génération de l'aperçu...", text_color="yellow")
        threading.Thread(target=self._generate_preview_thread, daemon=True).start()
    
    def _generate_preview_thread(self):
        """Thread pour générer l'aperçu sans bloquer l'UI"""
        try:
            # Charger le template
            script_dir = os.path.dirname(os.path.abspath(__file__))
            template_path = os.path.join(script_dir, 'template.html')
            
            if not os.path.exists(template_path):
                self.preview_status_label.configure(
                    text="❌ template.html non trouvé",
                    text_color="red"
                )
                return
            
            with open(template_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Remplir les placeholders
            ann = self.resultat_textbox.get("0.0", "end").strip()
            if not ann:
                ann = "[Annonce non générée]"
            
            html_content = html_content.replace('{{TEXTE_IA}}', ann)
            
            # Remplir les autres placeholders
            placeholder_defaults = {
                'SUBTITLE': 'Au cœur de la campagne',
                'TITLE': self.property_data.get("title", 'Propriété de prestige'),
                'ADDRESS': self.property_data.get("address", 'À proximité'),
                'ROOMS': self.property_data.get("rooms", 'N/A'),
                'HABITABLE': self.property_data.get("habitable_area", 'N/A'),
                'PARCELLE': self.property_data.get("plot_area", 'N/A')
            }
            
            for key, value in placeholder_defaults.items():
                html_content = html_content.replace(f'{{{{{key}}}}}', str(value))
            
            # Générer l'image avec Weasyprint
            html = HTML(string=html_content)
            
            # Génération PNG (première page)
            png_bytes = html.write_png()
            
            # Charger l'image
            img = Image.open(io.BytesIO(png_bytes))
            
            # Appliquer le zoom
            width = int(img.width * self.preview_zoom)
            height = int(img.height * self.preview_zoom)
            img_resized = img.resize((width, height), Image.Resampling.LANCZOS)
            
            # Convertir pour tkinter
            self.preview_image_tk = ImageTk.PhotoImage(img_resized)
            
            # Afficher sur le canvas
            self.preview_canvas.delete("all")
            self.preview_canvas.create_image(
                self.preview_canvas.winfo_width() // 2,
                self.preview_canvas.winfo_height() // 2,
                image=self.preview_image_tk,
                anchor="center"
            )
            
            self.preview_status_label.configure(
                text="✓ Aperçu à jour",
                text_color="green"
            )
        except Exception as e:
            self.preview_status_label.configure(
                text=f"❌ Erreur : {str(e)[:50]}",
                text_color="red"
            )
    
    def zoom_preview(self, delta):
        """Ajuster le zoom de l'aperçu"""
        new_zoom = max(0.3, min(1.5, self.preview_zoom + delta))
        if new_zoom != self.preview_zoom:
            self.preview_zoom = new_zoom
            self.update_preview_image()
    
    def _generate_preview(self):
        """Générer le texte d'aperçu (fallback)"""
        preview = "═══════════════════════════════════════════════════\n"
        preview += f"             BROCHURE - APERÇU\n"
        preview += "═══════════════════════════════════════════════════\n\n"
        
        preview += "📋 INFORMATIONS GÉNÉRALES\n"
        preview += f"  Type: {self.property_data.get('type', 'N/A')}\n"
        preview += f"  Titre: {self.property_data.get('title', 'N/A')}\n"
        preview += f"  Adresse: {self.property_data.get('address', 'N/A')}\n"
        preview += f"  Prix: {self.property_data.get('price', 'N/A')} €\n\n"
        
        preview += "🏠 CARACTÉRISTIQUES\n"
        preview += f"  Pièces: {self.property_data.get('rooms', 'N/A')}\n"
        preview += f"  Chambres: {self.property_data.get('bedrooms', 'N/A')}\n"
        preview += f"  Salles de bain: {self.property_data.get('bathrooms', 'N/A')}\n"
        preview += f"  Surface habitable: {self.property_data.get('habitable_area', 'N/A')} m²\n"
        preview += f"  Surface parcelle: {self.property_data.get('plot_area', 'N/A')} m²\n"
        preview += f"  Année de construction: {self.property_data.get('year_built', 'N/A')}\n\n"
        
        preview += "🔧 DÉTAILS SUPPLÉMENTAIRES\n"
        preview += f"  État: {self.property_data.get('condition', 'N/A')}\n"
        preview += f"  Chauffage: {self.property_data.get('heating', 'N/A')}\n"
        preview += f"  Classe énergétique: {self.property_data.get('energy_class', 'N/A')}\n\n"
        
        preview += "📸 IMAGES\n"
        preview += f"  Nombre d'images: {len(self.property_data.get('images', []))}\n\n"
        
        preview += "🗺️ LOCALISATION\n"
        preview += f"  Latitude: {self.latitude_entry.get() or 'N/A'}\n"
        preview += f"  Longitude: {self.longitude_entry.get() or 'N/A'}\n\n"
        
        preview += "✨ ANNONCE IA\n"
        annonce = self.resultat_textbox.get("0.0", "end").strip()
        if annonce:
            preview += annonce[:500] + ("..." if len(annonce) > 500 else "")
        else:
            preview += "[Pas encore générée]"
        
        return preview
    
    
    def update_status(self, message, color="gray"):
        """Mettre à jour la barre de statut"""
        self.status_label.configure(text=message, text_color=color)
    
    def _check_server(self):
        """Vérifie la disponibilité du serveur"""
        try:
            r = requests.get(f"{self.server_url}/health", timeout=3)
            if r.status_code == 200:
                data = r.json()
                return {
                    "ok": True,
                    "message": f"✓ Serveur OK (Modèle: {data.get('model', 'N/A')})"
                }
        except requests.exceptions.ConnectionError:
            return {
                "ok": False,
                "message": f"Connexion refusée à {self.server_url}"
            }
        except requests.exceptions.Timeout:
            return {
                "ok": False,
                "message": "Timeout - Serveur non réactif"
            }
        except Exception as e:
            return {
                "ok": False,
                "message": str(e)[:50]
            }
        
        return {
            "ok": False,
            "message": "Serveur indisponible"
        }

    def lancer_generation(self):
        """Lance la génération d'annonce via thread"""
        if not self.server_status["ok"]:
            self.update_status("⚠️ Serveur non disponible", "red")
            return
        
        self.btn_gen.configure(state="disabled")
        self.generation_running = True
        self.generation_start_time = time.time()
        
        # Lance le thread de génération
        threading.Thread(target=self.action_generer, daemon=True).start()
        
        # Lance le thread d'affichage du temps écoulé
        threading.Thread(target=self._update_timer, daemon=True).start()
    
    def _update_timer(self):
        """Affiche le temps écoulé en temps réel"""
        while self.generation_running:
            elapsed = int(time.time() - self.generation_start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            
            if minutes > 0:
                time_str = f"({minutes}m {seconds}s)"
            else:
                time_str = f"({seconds}s)"
            
            self.update_status(f"🤖 L'IA réfléchit... {time_str}", "yellow")
            time.sleep(1)

    def action_generer(self):
        """Appelle le serveur pour générer l'annonce"""
        try:
            txt = self.description_textbox.get("0.0", "end").strip()
            
            if not txt:
                self.update_status("⚠️ Entrez une description", "orange")
                self.generation_running = False
                self.btn_gen.configure(state="normal")
                return
            
            try:
                r = requests.post(
                    f"{self.server_url}/generate",
                    json={"texte": txt},
                    timeout=600
                )
                r.raise_for_status()
            except requests.exceptions.ConnectionError:
                self.update_status("❌ Erreur : Serveur non accessible", "red")
                self.generation_running = False
                self.btn_gen.configure(state="normal")
                return
            except requests.exceptions.Timeout:
                self.update_status("❌ Erreur : Timeout (>10 min)", "red")
                self.generation_running = False
                self.btn_gen.configure(state="normal")
                return
            except requests.exceptions.HTTPError as e:
                self.update_status(f"❌ Erreur HTTP {r.status_code}", "red")
                self.generation_running = False
                self.btn_gen.configure(state="normal")
                return
            except Exception as e:
                self.update_status(f"❌ Erreur réseau", "red")
                self.generation_running = False
                self.btn_gen.configure(state="normal")
                return
            
            # Récupère la réponse
            try:
                data = r.json()
                annonce = data.get("annonce", "Erreur : pas de réponse")
            except:
                self.update_status("❌ Erreur : réponse JSON invalide", "red")
                self.generation_running = False
                self.btn_gen.configure(state="normal")
                return
            
            self.resultat_textbox.delete("0.0", "end")
            self.resultat_textbox.insert("0.0", annonce)
            self.btn_pdf.configure(state="normal")
            
            # Afficher le temps total écoulé
            elapsed = int(time.time() - self.generation_start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            if minutes > 0:
                time_str = f"({minutes}m {seconds}s)"
            else:
                time_str = f"({seconds}s)"
            
            self.update_status(f"✓ Annonce rédigée ! {time_str}", "green")
        except Exception as e:
            self.update_status(f"❌ Erreur inattendue", "red")
        finally:
            self.generation_running = False
            self.btn_gen.configure(state="normal")

    def generer_pdf(self):
        """Génère le PDF et l'ouvre (via thread)"""
        self.btn_pdf.configure(state="disabled")
        self.update_status("📄 Génération du PDF...", "yellow")
        threading.Thread(target=self.action_pdf, daemon=True).start()
    
    def action_pdf(self):
        """Appelle le serveur pour générer le PDF"""
        try:
            ann = self.resultat_textbox.get("0.0", "end").strip()
            
            if not ann:
                self.update_status("⚠️ Pas d'annonce à exporter", "orange")
                self.btn_pdf.configure(state="normal")
                return
            
            # Préparer les données pour le PDF
            pdf_data = {
                "annonce": ann,
                "title": self.property_data.get("title", "Propriété"),
                "address": self.property_data.get("address", ""),
                "rooms": self.property_data.get("rooms", "N/A"),
                "habitable": self.property_data.get("habitable_area", "N/A"),
                "parcelle": self.property_data.get("plot_area", "N/A"),
            }
            
            try:
                r = requests.post(
                    f"{self.server_url}/export_pdf",
                    json=pdf_data,
                    timeout=120
                )
                r.raise_for_status()
            except requests.exceptions.ConnectionError:
                self.update_status("❌ Erreur : Serveur non accessible", "red")
                self.btn_pdf.configure(state="normal")
                return
            except requests.exceptions.Timeout:
                self.update_status("❌ Erreur : Timeout PDF", "red")
                self.btn_pdf.configure(state="normal")
                return
            except requests.exceptions.HTTPError as e:
                self.update_status(f"❌ Erreur PDF", "red")
                self.btn_pdf.configure(state="normal")
                return
            
            if r.status_code == 200:
                # Sauvegarder le PDF
                output_path = "Brochure_Litos.pdf"
                with open(output_path, 'wb') as f:
                    f.write(r.content)
                
                self.update_status("✓ PDF généré ! Ouverture...", "green")
                try:
                    os.startfile(output_path)
                except:
                    pass
            else:
                self.update_status(f"❌ Erreur PDF : Status {r.status_code}", "red")
        except Exception as e:
            self.update_status(f"❌ Erreur : {str(e)[:50]}", "red")
        finally:
            self.btn_pdf.configure(state="normal")

if __name__ == "__main__":
    app = App()
    app.mainloop()