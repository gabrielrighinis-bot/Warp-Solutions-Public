# 🖥️ GUIDE INTERFACE CUSTOMTKINTER

**Spécifications complètes et code pour l'interface Substi.ai Litos**

---

## 📐 LAYOUT GLOBAL

```
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║                    SUBSTI.AI LITOS - Brochure Generator           ║
║                                                                   ║
╠═════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  ┌─ FRAME_MAIN (scrollable)                                    ║
║  │                                                              ║
║  │  ┌─────── SECTION 1 : NOTES BRUTES ───────┐               ║
║  │  │                                         │               ║
║  │  │  📝 Notes brutes du bien               │               ║
║  │  │  ┌─────────────────────────────────┐   │               ║
║  │  │  │ [TextBox multiline + scrollbar] │   │               ║
║  │  │  │ Collez les informations...      │   │               ║
║  │  │  └─────────────────────────────────┘   │               ║
║  │  │                                         │               ║
║  │  └─────────────────────────────────────────┘               ║
║  │                                                              ║
║  │  ┌─────── SECTION 2 : PHOTOS ───────┐                    ║
║  │  │                                   │                    ║
║  │  │  🖼️ Sélection des photos         │                    ║
║  │  │  Photos sélectionnées : 3/8      │                    ║
║  │  │                                   │                    ║
║  │  │  Cover :                          │                    ║
║  │  │  [X] cover.jpg                    │                    ║
║  │  │  [Edit] [Remove]                  │                    ║
║  │  │                                   │                    ║
║  │  │  Galerie :                        │                    ║
║  │  │  ☐ ↑  img1.jpg  ↓  [X]            │                    ║
║  │  │  ☐ ↑  img2.jpg  ↓  [X]            │                    ║
║  │  │  ☐ ↑  img3.jpg  ↓  [X]            │                    ║
║  │  │                                   │                    ║
║  │  │  [+ Ajouter photo]                │                    ║
║  │  │  [ou faire Drag & Drop]           │                    ║
║  │  │                                   │                    ║
║  │  └───────────────────────────────────┘                    ║
║  │                                                              ║
║  │  ┌─────── SECTION 3 : OPTIONS ───────┐                    ║
║  │  │                                   │                    ║
║  │  │ Type de bien :                    │                    ║
║  │  │ ╔═════════════════════════════╗   │                    ║
║  │  │ ║ Villa                   ▼ ║   │                    ║
║  │  │ ╚═════════════════════════════╝   │                    ║
║  │  │                                   │                    ║
║  │  │ Sections supplémentaires :        │                    ║
║  │  │ ☑ Distribution des pièces        │                    ║
║  │  │ ☐ Environnement proche           │                    ║
║  │  │ ☐ Points forts détaillés         │                    ║
║  │  │                                   │                    ║
║  │  └───────────────────────────────────┘                    ║
║  │                                                              ║
║  │  ┌─────── SECTION 4 : STATUS ───────┐                     ║
║  │  │                                   │                     ║
║  │  │ Status: Prêt                     │                     ║
║  │  │ [████░░░░░░░] 40%  0:05s         │                     ║
║  │  │ Étape : Génération PDF           │                     ║
║  │  │                                   │                     ║
║  │  └───────────────────────────────────┘                     ║
║  │                                                              ║
║  └───────────────────────────────────────────────────────────┘ ║
║                                                                  ║
╠═════════════════════════════════════════════════════════════════╣
║                                                                  ║
║   [🚀 RÉDIGER]   [📄 GÉNÉRER PDF]   [⬇️ TÉLÉCHARGER]   [🔄 RESET] ║
║                                                                  ║
╚═════════════════════════════════════════════════════════════════╝
```

---

## 🎨 COULEURS & THÈME

```python
# Palette de couleurs
COLORS = {
    'bg_primary': '#1a1a1a',        # Fond principal
    'bg_secondary': '#252525',      # Fond secondaire
    'bg_tertiary': '#2d2d2d',       # Fond tertiaire
    'text_primary': '#ffffff',      # Texte principal
    'text_secondary': '#b0b0b0',    # Texte secondaire
    'accent_primary': '#18355d',    # Bleu Litos
    'accent_secondary': '#2c5aa0',  # Bleu clair
    'success': '#4CAF50',           # Vert succès
    'warning': '#FFC107',           # Orange warning
    'error': '#F44336',             # Rouge erreur
    'border': '#404040',            # Bordures
}

# Font
FONTS = {
    'heading': ('Segoe UI', 16, 'bold'),
    'body': ('Segoe UI', 12),
    'small': ('Segoe UI', 10),
    'mono': ('Courier New', 11),
}
```

---

## 💻 CODE INTERFACE - STRUCTURE PRINCIPALE

```python
import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import requests
import json
from pathlib import Path
from datetime import datetime
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SubstaiApplication:
    def __init__(self, root):
        self.root = root
        self.root.title("Substi.ai Litos - Brochure Generator")
        self.root.geometry("1000x900")
        self.root.minsize(800, 700)
        
        # Variables d'état
        self.raw_notes = ""
        self.image_paths = []
        self.property_type = "Villa"
        self.is_generating = False
        self.ollama_result = None
        self.pdf_url = None
        
        # Serveur
        self.server_url = "http://127.0.0.1:5000"
        
        # Styles
        self.colors = {
            'bg_primary': '#1a1a1a',
            'bg_secondary': '#252525',
            'text_primary': '#ffffff',
            'accent': '#18355d',
            'success': '#4CAF50',
            'error': '#F44336',
        }
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configure la UI"""
        
        # Main frame
        self.main_frame = ctk.CTkScrollableFrame(
            self.root,
            fg_color=self.colors['bg_primary']
        )
        self.main_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Sections
        self.create_section_notes()
        self.create_section_photos()
        self.create_section_options()
        self.create_section_status()
        self.create_button_bar()
    
    # ========== SECTION 1 : NOTES BRUTES ==========
    
    def create_section_notes(self):
        """Section des notes brutes"""
        
        frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=self.colors['bg_secondary'],
            corner_radius=10
        )
        frame.pack(fill="x", padx=15, pady=15)
        
        # Title
        label = ctk.CTkLabel(
            frame,
            text="📝 Notes brutes du bien",
            font=("Segoe UI", 14, "bold"),
            text_color=self.colors['accent']
        )
        label.pack(anchor="w", padx=15, pady=(15, 10))
        
        # Instructions
        info = ctk.CTkLabel(
            frame,
            text="Collez ici les informations brutes du bien (notes, caractéristiques, etc.)",
            font=("Segoe UI", 10),
            text_color=self.colors['text_secondary']
        )
        info.pack(anchor="w", padx=15, pady=(0, 10))
        
        # TextBox
        self.notes_input = ctk.CTkTextbox(
            frame,
            height=120,
            font=("Segoe UI", 11),
            fg_color="#2d2d2d",
            text_color=self.colors['text_primary'],
            border_color=self.colors['accent'],
            border_width=1
        )
        self.notes_input.pack(fill="both", padx=15, pady=(0, 15))
        
        # Placeholder
        self.notes_input.insert("1.0", "Ex: Villa Chavannes, 7.5 pièces, 202m² habitables, 891m² terrain, 3 étages...")
        
        # Bind pour clear placeholder
        def on_focus_in(event):
            if self.notes_input.get("1.0", "end-1c") == "Ex: Villa Chavannes, 7.5 pièces, 202m² habitables, 891m² terrain, 3 étages...":
                self.notes_input.delete("1.0", "end")
                self.notes_input.configure(text_color=self.colors['text_primary'])
        
        self.notes_input.bind("<FocusIn>", on_focus_in)
    
    # ========== SECTION 2 : PHOTOS ==========
    
    def create_section_photos(self):
        """Section de sélection des photos"""
        
        frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=self.colors['bg_secondary'],
            corner_radius=10
        )
        frame.pack(fill="x", padx=15, pady=15)
        
        # Title
        label = ctk.CTkLabel(
            frame,
            text="🖼️ Sélection des photos",
            font=("Segoe UI", 14, "bold"),
            text_color=self.colors['accent']
        )
        label.pack(anchor="w", padx=15, pady=(15, 10))
        
        # Counter
        self.counter_label = ctk.CTkLabel(
            frame,
            text="Photos sélectionnées : 0/8",
            font=("Segoe UI", 10),
            text_color=self.colors['text_secondary']
        )
        self.counter_label.pack(anchor="w", padx=15, pady=(0, 15))
        
        # Photos list frame
        self.photos_frame = ctk.CTkFrame(
            frame,
            fg_color="#1a1a1a",
            corner_radius=5
        )
        self.photos_frame.pack(fill="both", padx=15, pady=(0, 15))
        
        # Placeholder
        self.photos_placeholder = ctk.CTkLabel(
            self.photos_frame,
            text="Aucune photo sélectionnée",
            text_color=self.colors['text_secondary']
        )
        self.photos_placeholder.pack(pady=30)
        
        # Boutons
        button_frame = ctk.CTkFrame(frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        add_btn = ctk.CTkButton(
            button_frame,
            text="+ Ajouter photo",
            command=self.add_photos,
            fg_color=self.colors['accent'],
            hover_color="#0f2847",
            height=35,
            corner_radius=5
        )
        add_btn.pack(side="left", padx=(0, 10))
        
        clear_btn = ctk.CTkButton(
            button_frame,
            text="🗑️ Effacer tout",
            command=self.clear_photos,
            fg_color="#F44336",
            hover_color="#d32f2f",
            height=35,
            corner_radius=5
        )
        clear_btn.pack(side="left")
    
    def add_photos(self):
        """Ajoute des photos"""
        files = filedialog.askopenfilenames(
            title="Sélectionner des photos",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.webp *.heic"), ("All", "*.*")]
        )
        
        if files:
            self.image_paths.extend(files)
            
            # Limiter à 8 images
            if len(self.image_paths) > 8:
                self.image_paths = self.image_paths[:8]
                messagebox.showwarning(
                    "Limite atteinte",
                    "Maximum 8 photos. Les photos supplémentaires ont été supprimées."
                )
            
            self.update_photos_display()
    
    def update_photos_display(self):
        """Met à jour l'affichage des photos"""
        
        # Clear frame
        for widget in self.photos_frame.winfo_children():
            widget.destroy()
        
        if not self.image_paths:
            self.photos_placeholder.pack(pady=30)
            self.counter_label.configure(text="Photos sélectionnées : 0/8")
            return
        
        # Afficher les photos
        for idx, path in enumerate(self.image_paths):
            photo_frame = ctk.CTkFrame(
                self.photos_frame,
                fg_color="#2d2d2d",
                corner_radius=5
            )
            photo_frame.pack(fill="x", padx=5, pady=5)
            
            # Label
            label_text = f"{'[COVER] ' if idx == 0 else ''}{Path(path).name}"
            label = ctk.CTkLabel(
                photo_frame,
                text=label_text,
                font=("Segoe UI", 11),
                text_color=self.colors['text_primary']
            )
            label.pack(side="left", padx=10, pady=8)
            
            # Buttons
            btn_frame = ctk.CTkFrame(photo_frame, fg_color="transparent")
            btn_frame.pack(side="right", padx=10, pady=8)
            
            if idx > 0:  # Pas de déplacement pour cover
                up_btn = ctk.CTkButton(
                    btn_frame,
                    text="↑",
                    width=30,
                    command=lambda i=idx: self.move_photo(i, -1),
                    fg_color=self.colors['accent']
                )
                up_btn.pack(side="left", padx=2)
                
                down_btn = ctk.CTkButton(
                    btn_frame,
                    text="↓",
                    width=30,
                    command=lambda i=idx: self.move_photo(i, 1),
                    fg_color=self.colors['accent']
                )
                down_btn.pack(side="left", padx=2)
            
            rm_btn = ctk.CTkButton(
                btn_frame,
                text="✕",
                width=30,
                command=lambda i=idx: self.remove_photo(i),
                fg_color="#F44336"
            )
            rm_btn.pack(side="left", padx=2)
        
        # Update counter
        self.counter_label.configure(text=f"Photos sélectionnées : {len(self.image_paths)}/8")
    
    def move_photo(self, idx, direction):
        """Réordonne les photos"""
        new_idx = idx + direction
        if 0 <= new_idx < len(self.image_paths):
            self.image_paths[idx], self.image_paths[new_idx] = self.image_paths[new_idx], self.image_paths[idx]
            self.update_photos_display()
    
    def remove_photo(self, idx):
        """Supprime une photo"""
        self.image_paths.pop(idx)
        self.update_photos_display()
    
    def clear_photos(self):
        """Efface toutes les photos"""
        self.image_paths = []
        self.update_photos_display()
    
    # ========== SECTION 3 : OPTIONS ==========
    
    def create_section_options(self):
        """Section des options"""
        
        frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=self.colors['bg_secondary'],
            corner_radius=10
        )
        frame.pack(fill="x", padx=15, pady=15)
        
        # Title
        label = ctk.CTkLabel(
            frame,
            text="⚙️ Options",
            font=("Segoe UI", 14, "bold"),
            text_color=self.colors['accent']
        )
        label.pack(anchor="w", padx=15, pady=(15, 10))
        
        # Type de bien
        type_frame = ctk.CTkFrame(frame, fg_color="transparent")
        type_frame.pack(fill="x", padx=15, pady=10)
        
        type_label = ctk.CTkLabel(
            type_frame,
            text="Type de bien :",
            font=("Segoe UI", 12)
        )
        type_label.pack(side="left", padx=(0, 10))
        
        self.property_type_var = ctk.StringVar(value="Villa")
        property_dropdown = ctk.CTkComboBox(
            type_frame,
            values=["Villa", "Maison", "Chalet", "Appartement", "Terrain"],
            variable=self.property_type_var,
            command=self.on_property_type_changed
        )
        property_dropdown.pack(side="left", fill="x", expand=True)
        
        # Checkboxes pour sections
        self.rooms_checkbox = ctk.CTkCheckBox(
            frame,
            text="Distribution des pièces",
            font=("Segoe UI", 11),
            onvalue=True,
            offvalue=False
        )
        self.rooms_checkbox.pack(anchor="w", padx=15, pady=5)
        self.rooms_checkbox.select()
        
        self.location_checkbox = ctk.CTkCheckBox(
            frame,
            text="Environnement proche",
            font=("Segoe UI", 11)
        )
        self.location_checkbox.pack(anchor="w", padx=15, pady=5)
        
        self.features_checkbox = ctk.CTkCheckBox(
            frame,
            text="Points forts détaillés",
            font=("Segoe UI", 11)
        )
        self.features_checkbox.pack(anchor="w", padx=15, pady=(5, 15))
    
    def on_property_type_changed(self, value):
        """Callback pour changement type de bien"""
        self.property_type = value
    
    # ========== SECTION 4 : STATUS ==========
    
    def create_section_status(self):
        """Section de status"""
        
        frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=self.colors['bg_secondary'],
            corner_radius=10
        )
        frame.pack(fill="x", padx=15, pady=15)
        
        # Status label
        self.status_label = ctk.CTkLabel(
            frame,
            text="Status : Prêt",
            font=("Segoe UI", 12),
            text_color=self.colors['success']
        )
        self.status_label.pack(anchor="w", padx=15, pady=(15, 10))
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            frame,
            height=8,
            corner_radius=4,
            fg_color="#3d3d3d",
            progress_color=self.colors['accent']
        )
        self.progress_bar.pack(fill="x", padx=15, pady=(0, 10))
        self.progress_bar.set(0)
        
        # Details
        self.details_label = ctk.CTkLabel(
            frame,
            text="",
            font=("Segoe UI", 9),
            text_color=self.colors['text_secondary']
        )
        self.details_label.pack(anchor="w", padx=15, pady=(0, 15))
    
    # ========== BOUTONS D'ACTION ==========
    
    def create_button_bar(self):
        """Barre de boutons d'action"""
        
        frame = ctk.CTkFrame(self.root, fg_color=self.colors['bg_secondary'])
        frame.pack(fill="x", side="bottom", padx=0, pady=0)
        
        button_frame = ctk.CTkFrame(frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=15, pady=15)
        
        # Bouton RÉDIGER
        self.btn_rediger = ctk.CTkButton(
            button_frame,
            text="🚀 RÉDIGER",
            command=self.on_rediger,
            fg_color=self.colors['accent'],
            hover_color="#0f2847",
            height=40,
            font=("Segoe UI", 12, "bold"),
            corner_radius=5
        )
        self.btn_rediger.pack(side="left", padx=5, fill="x", expand=True)
        
        # Bouton GÉNÉRER PDF
        self.btn_pdf = ctk.CTkButton(
            button_frame,
            text="📄 GÉNÉRER PDF",
            command=self.on_generate_pdf,
            fg_color=self.colors['success'],
            hover_color="#388E3C",
            height=40,
            font=("Segoe UI", 12, "bold"),
            corner_radius=5,
            state="disabled"
        )
        self.btn_pdf.pack(side="left", padx=5, fill="x", expand=True)
        
        # Bouton TÉLÉCHARGER
        self.btn_download = ctk.CTkButton(
            button_frame,
            text="⬇️ TÉLÉCHARGER",
            command=self.on_download,
            fg_color="#FF9800",
            hover_color="#E65100",
            height=40,
            font=("Segoe UI", 12, "bold"),
            corner_radius=5,
            state="disabled"
        )
        self.btn_download.pack(side="left", padx=5, fill="x", expand=True)
        
        # Bouton RESET
        self.btn_reset = ctk.CTkButton(
            button_frame,
            text="🔄 RESET",
            command=self.on_reset,
            fg_color="#9E9E9E",
            hover_color="#757575",
            height=40,
            font=("Segoe UI", 12, "bold"),
            corner_radius=5
        )
        self.btn_reset.pack(side="left", padx=5, fill="x", expand=True)
    
    # ========== ACTIONS BOUTONS ==========
    
    def on_rediger(self):
        """Action : RÉDIGER"""
        
        # Validations
        if not self.notes_input.get("1.0", "end-1c").strip():
            messagebox.showerror("Erreur", "Veuillez entrer les notes brutes du bien.")
            return
        
        if not self.image_paths:
            messagebox.showerror("Erreur", "Veuillez sélectionner au moins une photo.")
            return
        
        # Lancer rédaction en thread
        thread = threading.Thread(target=self._rediger_async)
        thread.daemon = True
        thread.start()
    
    def _rediger_async(self):
        """Rédaction asynchrone"""
        
        try:
            self.set_generating(True, "Génération du contenu...")
            self.progress_bar.set(0.3)
            self.details_label.configure(text="Appel Ollama...")
            
            # Récupérer les données
            raw_notes = self.notes_input.get("1.0", "end-1c").strip()
            property_type = self.property_type_var.get()
            
            # Appel API
            payload = {
                "raw_notes": raw_notes,
                "image_paths": self.image_paths,
                "property_type": property_type,
                "has_rooms_details": self.rooms_checkbox.get(),
            }
            
            response = requests.post(
                f"{self.server_url}/api/generate-brochure",
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                self.ollama_result = response.json()
                self.progress_bar.set(1.0)
                self.set_generating(False, "✓ Contenu généré ! Prêt pour PDF")
                self.status_label.configure(
                    text="Status : Contenu généré ✓",
                    text_color=self.colors['success']
                )
                self.btn_pdf.configure(state="normal")
                messagebox.showinfo("Succès", "Contenu généré avec succès !")
            else:
                error = response.json().get('error', 'Erreur serveur')
                raise Exception(error)
        
        except Exception as e:
            self.set_generating(False, f"❌ Erreur : {str(e)}")
            self.status_label.configure(
                text=f"Status : Erreur",
                text_color=self.colors['error']
            )
            messagebox.showerror("Erreur", f"Erreur lors de la génération :\n{str(e)}")
    
    def on_generate_pdf(self):
        """Action : GÉNÉRER PDF"""
        
        if not self.ollama_result:
            messagebox.showerror("Erreur", "Veuillez d'abord générer le contenu.")
            return
        
        thread = threading.Thread(target=self._generate_pdf_async)
        thread.daemon = True
        thread.start()
    
    def _generate_pdf_async(self):
        """Génération PDF asynchrone"""
        
        try:
            self.set_generating(True, "Génération du PDF...")
            self.progress_bar.set(0.5)
            self.details_label.configure(text="Création du fichier PDF...")
            
            # Les données sont déjà dans ollama_result
            # Le PDF a déjà été généré lors du RÉDIGER
            # Ici on simule juste pour l'UX
            
            self.progress_bar.set(1.0)
            self.set_generating(False, "✓ PDF généré !")
            self.status_label.configure(
                text="Status : PDF prêt ✓",
                text_color=self.colors['success']
            )
            self.btn_download.configure(state="normal")
            
            messagebox.showinfo(
                "Succès",
                f"PDF généré avec succès !\n"
                f"Pages : {self.ollama_result.get('page_count', '?')}"
            )
            
            self.pdf_url = self.ollama_result.get('pdf_url')
        
        except Exception as e:
            self.set_generating(False, f"❌ Erreur PDF")
            messagebox.showerror("Erreur", f"Erreur lors de la génération du PDF :\n{str(e)}")
    
    def on_download(self):
        """Action : TÉLÉCHARGER"""
        
        if not self.pdf_url:
            messagebox.showerror("Erreur", "Aucun PDF à télécharger.")
            return
        
        # Dialog sauvegarde
        filename = Path(self.pdf_url).name
        save_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=filename,
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")]
        )
        
        if not save_path:
            return
        
        thread = threading.Thread(target=self._download_async, args=(save_path,))
        thread.daemon = True
        thread.start()
    
    def _download_async(self, save_path):
        """Téléchargement asynchrone"""
        
        try:
            self.set_generating(True, "Téléchargement...")
            self.progress_bar.set(0.5)
            
            # Copier le fichier
            import shutil
            shutil.copy(self.pdf_url, save_path)
            
            self.progress_bar.set(1.0)
            self.set_generating(False, "✓ Téléchargé !")
            messagebox.showinfo("Succès", f"PDF téléchargé :\n{save_path}")
            
            # Ouvrir le fichier
            os.startfile(save_path)
        
        except Exception as e:
            self.set_generating(False, f"❌ Erreur téléchargement")
            messagebox.showerror("Erreur", f"Erreur lors du téléchargement :\n{str(e)}")
    
    def on_reset(self):
        """Action : RESET"""
        
        if messagebox.askyesno("Confirmation", "Réinitialiser tous les champs ?"):
            self.notes_input.delete("1.0", "end")
            self.notes_input.insert("1.0", "Ex: Villa Chavannes, 7.5 pièces, 202m² habitables, 891m² terrain, 3 étages...")
            self.image_paths = []
            self.update_photos_display()
            self.ollama_result = None
            self.pdf_url = None
            self.progress_bar.set(0)
            self.status_label.configure(text="Status : Prêt", text_color=self.colors['success'])
            self.details_label.configure(text="")
            self.btn_pdf.configure(state="disabled")
            self.btn_download.configure(state="disabled")
    
    # ========== UTILS ==========
    
    def set_generating(self, is_generating, status):
        """Met à jour l'état de génération"""
        self.is_generating = is_generating
        
        self.btn_rediger.configure(state="disabled" if is_generating else "normal")
        self.btn_pdf.configure(state="disabled")
        self.btn_download.configure(state="disabled" if is_generating else "normal")
        
        self.status_label.configure(text=f"Status : {status}")


if __name__ == "__main__":
    root = ctk.CTk()
    app = SubstaiApplication(root)
    root.mainloop()
```

---

## 📋 CHECKLIST ADAPTER L'INTERFACE

- [ ] Imports CustomTkinter correctement configurés
- [ ] Palette couleurs appliquée (#18355d pour accent)
- [ ] Sections principales : Notes, Photos, Options, Status
- [ ] TextBox pour notes avec placeholder
- [ ] Gestion photos (ajouter, retirer, réordonner)
- [ ] Dropdown type de bien
- [ ] Checkboxes options
- [ ] Barre de progress
- [ ] 4 boutons : RÉDIGER, PDF, TÉLÉCHARGER, RESET
- [ ] Threading pour appels API (non-bloquant)
- [ ] Gestion erreurs avec messagebox
- [ ] Validation données avant envoi

---

## 🔌 APPELS API DEPUIS L'INTERFACE

### POST /api/generate-brochure

**Moment** : Quand utilisateur clique "RÉDIGER"

**Request** :
```json
{
    "raw_notes": "Villa Chavannes, 7.5 pces, 202m² habitables...",
    "image_paths": [
        "/Users/jesus/Photos/cover.jpg",
        "/Users/jesus/Photos/img1.jpg",
        "/Users/jesus/Photos/img2.jpg"
    ],
    "property_type": "Villa",
    "has_rooms_details": true
}
```

**Response** (200) :
```json
{
    "success": true,
    "pdf_url": "/output/Brochure_Villa_Chavannes.pdf",
    "filename": "Brochure_Villa_Chavannes.pdf",
    "page_count": 7,
    "timestamp": "2026-04-30T19:30:15.123456"
}
```

**Response** (500) :
```json
{
    "error": "Description de l'erreur..."
}
```

---

**Interface prête pour développement ! 🚀**
