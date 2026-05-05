# 📋 SUBSTI.AI LITOS - GUIDE SYSTÈME COMPLET

**Document de référence pour l'adaptation de l'interface et l'implémentation du serveur.**

Destiné à : Développeurs, VSCode AI, Architectes logiciels.

Date : 30.04.2026
Version : 3.0 - Production-Ready

---

## 🎯 OBJECTIF SYSTÈME

Créer une **application Windows autonome** qui transforme :

```
Notes brutes (text)
    ↓
Photos (fichiers locaux)
    ↓
Interface CustomTkinter
    ↓
Serveur Flask local (127.0.0.1:5000)
    ↓
Ollama local (Llama 3.3 sur RTX 5090)
    ↓
PDF brochure immobilière professionnelle (5-25+ pages)
    ↓
Téléchargement dans l'interface
```

**Contrainte clé** : 100% local, aucune API cloud, confidentialité totale.

---

## 📐 ARCHITECTURE SYSTÈME

```
┌─────────────────────────────────────────────────────────┐
│            CustomTkinter Interface (Frontend)            │
├─────────────────────────────────────────────────────────┤
│  - Input : Notes brutes + sélection photos              │
│  - Actions : [RÉDIGER] [GÉNÉRER PDF] [TÉLÉCHARGER]     │
│  - Output : PDF prêt / URL de téléchargement            │
└─────────────────────────────────────────────────────────┘
                          ↕ (HTTP POST/GET)
┌─────────────────────────────────────────────────────────┐
│          Flask Server (Port 5000, 127.0.0.1)            │
├─────────────────────────────────────────────────────────┤
│ Endpoints:                                              │
│  POST /api/generate-brochure                            │
│  GET  /api/download/<filename>                          │
└─────────────────────────────────────────────────────────┘
                          ↕
┌─────────────────────────────────────────────────────────┐
│  Ollama Local (Port 11434, Llama 3.3 - 42GB)            │
├─────────────────────────────────────────────────────────┤
│  - Génère JSON structuré à partir des notes brutes      │
│  - Analyse photos via descriptions                      │
│  - Rédige textes en français suisse professionnel       │
└─────────────────────────────────────────────────────────┘
                          ↕
┌─────────────────────────────────────────────────────────┐
│   Template HTML + wkhtmltopdf → PDF                     │
├─────────────────────────────────────────────────────────┤
│  - Remplit template avec données Ollama + images b64    │
│  - Convertit en PDF via wkhtmltopdf                     │
│  - Pages dynamiques selon nombre images                 │
└─────────────────────────────────────────────────────────┘
```

---

## 🖥️ INTERFACE CUSTOMTKINTER - SPÉCIFICATIONS

### Layout principal

```
╔════════════════════════════════════════════════════╗
║                    SUBSTI.AI LITOS                  ║
║              Générateur de Brochures                ║
╠════════════════════════════════════════════════════╣
║                                                    ║
║  📝 NOTES BRUTES                                   ║
║  ┌──────────────────────────────────────────────┐ ║
║  │ [TextBox Multiline]                          │ ║
║  │ Villa Chavannes, 7.5 pces, 202m² habit...   │ ║
║  │ ...                                          │ ║
║  └──────────────────────────────────────────────┘ ║
║                                                    ║
║  🖼️  PHOTOS                                        ║
║  ┌──────────────────────────────────────────────┐ ║
║  │ [Bouton] Sélectionner photos                 │ ║
║  │ Photos sélectionnées : 3/8                   │ ║
║  │ ├─ cover.jpg (COVER)        [X]              │ ║
║  │ ├─ img1.jpg (GALERIE 1)     [X]              │ ║
║  │ └─ img2.jpg (GALERIE 2)     [X]              │ ║
║  │                                              │ ║
║  │ [Bouton] Ajouter photo                       │ ║
║  │ [Drag & drop zone]                           │ ║
║  └──────────────────────────────────────────────┘ ║
║                                                    ║
║  ⚙️  OPTIONS                                       ║
║  ┌──────────────────────────────────────────────┐ ║
║  │ Type de bien : [Dropdown: Villa/Maison/...] │ ║
║  │ □ Ajouter section "Distribution des pièces" │ ║
║  │ □ Ajouter section "Environnement proche"    │ ║
║  └──────────────────────────────────────────────┘ ║
║                                                    ║
║  📊 STATUS                                         ║
║  ┌──────────────────────────────────────────────┐ ║
║  │ Status: Prêt                                 │ ║
║  │ [Progress bar] 0%                            │ ║
║  └──────────────────────────────────────────────┘ ║
║                                                    ║
║  [🚀 RÉDIGER]  [📄 GÉNÉRER PDF]  [⬇️  TÉLÉCHARGER]║
║                                                    ║
╚════════════════════════════════════════════════════╝
```

### Éléments clés de l'interface

#### 1. TextBox Notes brutes
```python
# Accepte :
- Notes libres (ex: "Villa, 7.5 pces, 202m² habitables, ...")
- Copie-colle depuis PDF/Word
- Multi-ligne avec scrollbar

# Code CustomTkinter exemple :
notes_input = ctk.CTkTextbox(
    master=frame_notes,
    height=150,
    width=450,
    font=("Arial", 12),
    text_color="#ffffff",
    fg_color="#1a1a1a"
)
notes_input.pack(pady=10, padx=10, fill="both", expand=True)
```

#### 2. Sélection photos
```python
# Interface de gestion photos :
# - File dialog pour sélectionner multiples images
# - Affiche liste avec preview thumbnails
# - Permet réordonner (drag-drop ou flèches)
# - Marque la première comme "COVER"
# - Support : JPG, PNG, WEBP, HEIC (DJI, Canon)

# Code exemple :
def select_photos():
    files = filedialog.askopenfilenames(
        filetypes=[("Images", "*.jpg *.jpeg *.png *.webp")]
    )
    if files:
        photos_list.extend(files)
        update_photo_display()

# Affichage liste photos :
for i, photo_path in enumerate(photos_list):
    label = ctk.CTkLabel(
        text=f"{'[COVER] ' if i == 0 else ''}{os.path.basename(photo_path)}"
    )
```

#### 3. Boutons d'action

**[🚀 RÉDIGER]**
- Action : `POST /api/generate-brochure` au serveur
- Input : notes + photos (via base64 ou path)
- Output : JSON structuré (title, address, description, rooms_sections, etc.)
- Status : Affiche progress bar + "Rédaction en cours..."
- Temps : ~5-10s (Ollama génération)

**[📄 GÉNÉRER PDF]**
- Action : `POST /api/generate-pdf` au serveur
- Input : JSON structuré + images (base64 ou paths)
- Output : Chemin fichier PDF généré
- Status : Progress bar → "PDF généré !"
- Temps : ~10-20s (wkhtmltopdf conversion)

**[⬇️ TÉLÉCHARGER]**
- Action : `GET /api/download/<filename>`
- Output : Ouvre file dialog "Enregistrer sous"
- Sauvegarde PDF sur disque local
- Ouvrir le fichier automatiquement après

#### 4. Status & Progress
```python
# Affiche :
# - État actuel (Prêt, Rédaction..., Génération PDF..., Erreur)
# - Barre de progression (indéterminée pendant traitement)
# - Temps estimé
# - Messages d'erreur détaillés si problème

status_label = ctk.CTkLabel(master=status_frame, text="Prêt")
progress_bar = ctk.CTkProgressBar(master=status_frame)
```

---

## 🤖 OLLAMA PROMPT - SPÉCIFICATIONS EXACTES

### Structure JSON attendue

Ollama DOIT générer **EXACTEMENT** ce JSON :

```json
{
  "property": {
    "title": "Au coeur de la campagne entre Lausanne et Payerne\n7,5 pces\n202 m² habitable",
    "subtitle": "Sublime villa individuelle",
    "address": "1512 Chavannes-sur-Moudon (VD)",
    "district": "District de la Broye"
  },
  "description": {
    "main": "Paragraphe 1 de présentation générale...\n\nParagraphe 2...\n\nParagraphe 3...\n\nParagraphe 4 (optionnel)..."
  },
  "rooms": {
    "description": "Texte optionnel d'introduction sur la distribution",
    "sections": [
      {
        "name": "Rez-de-chaussée",
        "items": [
          "Hall d'entrée avec vestiule",
          "2 Bureaux",
          "Séjour avec grande baie vitrée donnant accès à la terrasse",
          "Cuisine ouverte sur la salle à manger"
        ]
      },
      {
        "name": "1er étage",
        "items": [
          "Chambre parentale avec salle de bain privative (douche, lavabo, WC)",
          "3 Chambres",
          "Salle de bain (baignoire, lavabo, WC)"
        ]
      },
      {
        "name": "Extérieur",
        "items": [
          "Grand jardin arboré et soigné",
          "Terrasse en bois de 53.34 m²",
          "Garage + 3 places de parc"
        ]
      }
    ]
  },
  "additional_info": {
    "highlights": [
      "Point fort 1",
      "Point fort 2",
      "Point fort 3"
    ],
    "location": "Texte court sur la localisation et proximités",
    "special_features": "Texte sur caractéristiques spéciales"
  }
}
```

### Prompt Ollama exact à utiliser

```text
Tu es un expert en rédaction immobilière suisse. Tu génères des descriptions luxueuses 
et professionnelles pour brochures immobilières premium basées sur des données brutes.

DONNÉES BRUTES (à partir desquelles tu travailles) :
{raw_notes}

TYPE DE BIEN : {property_type}

PHOTOS DISPONIBLES : {num_photos} images

---

INSTRUCTIONS CRITIQUES :

1. TONE & STYLE :
   - Professionnel, sophistiqué, discret - approche suisse
   - Pas de superlatifs excessifs ("meilleur", "unique", "extraordinaire")
   - Laisse les photos parler, le texte doit être élégant et factuel
   - Évite les promesses non justifiées par les données

2. STRUCTURE OBLIGATOIRE :
   Réponds UNIQUEMENT avec le JSON suivant (aucun texte avant ou après) :

{
  "property": {
    "title": "Titre multilignes incluant : localisation + nombre pièces + m² habitables",
    "subtitle": "Type bien avec un ou deux adjectifs (ex: Sublime villa individuelle)",
    "address": "Adresse complète avec code postal et canton",
    "district": "District ou région administrative"
  },
  "description": {
    "main": "3-4 paragraphes bien structurés, séparés par \\n\\n. 
    Chaque paragraphe 5-8 phrases. Contenu :
    - P1: Localisation, environnement, cadre de vie
    - P2: Architecture, époque, rénovations
    - P3: Distribution, espaces, agencement
    - P4 (optionnel): Extérieur, terrasse, jardin
    
    Utilise le français suisse standard (pas de belgicismes, pas de québécismes)."
  },
  "rooms": {
    "description": "",
    "sections": [
      {
        "name": "Étage ou Zone (ex: Rez-de-chaussée)",
        "items": [
          "Description courte pièce/zone (max 15 mots)",
          "Détails supplémentaires si présents"
        ]
      }
    ]
  },
  "additional_info": {
    "highlights": [
      "Point fort 1 (max 10 mots)",
      "Point fort 2",
      "Point fort 3"
    ],
    "location": "Texte court (2-3 phrases) sur localisation, proximités",
    "special_features": "Texte court (2-3 phrases) sur caractéristiques spéciales"
  }
}

3. RÈGLES DE CONTENU :

   ✅ FAIS :
   - Mentionne TOUJOURS : localisation, vue/horizon, proximités, agencement, finitions
   - Cite des surfaces exactes si données brutes les incluent
   - Décris l'esprit du bien (calme, lumineux, spacieux, etc.)
   - Pour "Extérieur" : détaille terrasse, jardin, parking
   - Sépare les étages/zones clairement

   ❌ NE FAIS PAS :
   - N'invente RIEN qui n'est pas dans les données brutes
   - N'utilise pas "parfait", "idéal", "magnifique" de manière excessive
   - N'ajoute pas de prix ou d'estimations
   - N'utilise pas de tirets bizarres (-, --, —)
   - N'inclus pas d'emojis ou symboles spéciaux

4. FORMAT STRICT :

   - JSON valide et parseable
   - Caractères spéciaux échappés : " → \" , \n → \\n
   - Pas de backticks ou ```json
   - Pas de texte avant ou après le JSON

5. EXEMPLE DE SORTIE ATTENDUE (structure uniquement) :

{
  "property": {
    "title": "Au coeur de la campagne entre Lausanne et Payerne\n7,5 pces\n202 m² habitable",
    "subtitle": "Sublime villa individuelle",
    "address": "1512 Chavannes-sur-Moudon (VD)",
    "district": "District de la Broye"
  },
  "description": {
    "main": "Située à Chavannes-sur-Moudon... [4 paragraphes bien écrits]"
  },
  "rooms": {
    "description": "",
    "sections": [
      {
        "name": "Rez-de-chaussée",
        "items": ["Hall d'entrée avec vestibule", "2 Bureaux", ...]
      }
    ]
  },
  "additional_info": {
    "highlights": ["Point fort 1", "Point fort 2", "Point fort 3"],
    "location": "Texte localisation",
    "special_features": "Texte spécial"
  }
}

---

Génère maintenant le JSON pour ce bien.
```

### Intégration dans le serveur

```python
# Dans serveur.py

OLLAMA_PROMPT_TEMPLATE = """[Voir prompt complet ci-dessus]"""

def generate_content_via_ollama(raw_notes, property_type, num_photos):
    """
    Appelle Ollama pour générer le contenu structuré
    """
    prompt = OLLAMA_PROMPT_TEMPLATE.format(
        raw_notes=raw_notes,
        property_type=property_type,
        num_photos=num_photos
    )
    
    response = ollama.generate(
        model='llama3.3',
        prompt=prompt,
        stream=False,
        timeout=60
    )
    
    response_text = response['response'].strip()
    
    # Nettoyer les backticks Markdown si présents
    response_text = response_text.replace('```json', '').replace('```', '').strip()
    
    # Parser le JSON
    try:
        data = json.loads(response_text)
        return data
    except json.JSONDecodeError as e:
        raise Exception(f"JSON parsing error: {e}\nResponse: {response_text[:500]}")
```

---

## 🖼️ GESTION DES IMAGES - BASE64

### Encodage des images en Base64

Les images **DOIVENT** être encodées en Base64 et intégrées directement dans le HTML pour la conversion PDF.

#### Pourquoi Base64 ?
- ✅ Pas de dépendances de fichiers externes
- ✅ Portable (une seule source de vérité : le HTML)
- ✅ Fonctionne avec wkhtmltopdf sans chemin local
- ✅ Parfait pour archivage/partage

#### Fonction d'encodage en Python

```python
import base64
import os
from pathlib import Path

def encode_image_to_base64(image_path):
    """
    Encode une image en Base64 avec détection du type MIME
    
    Args:
        image_path (str): Chemin vers le fichier image
    
    Returns:
        str: Data URL au format "data:image/jpeg;base64,..."
    """
    
    # Déterminer le type MIME
    ext = os.path.splitext(image_path)[1].lower()
    mime_types = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp',
        '.heic': 'image/heic',
        '.gif': 'image/gif'
    }
    
    mime_type = mime_types.get(ext, 'image/jpeg')
    
    # Lire et encoder l'image
    with open(image_path, 'rb') as f:
        image_data = f.read()
        base64_data = base64.b64encode(image_data).decode('utf-8')
    
    # Retourner data URL
    return f"data:{mime_type};base64,{base64_data}"


def process_images_for_brochure(image_paths):
    """
    Traite plusieurs images et les redimensionne si nécessaire
    
    Args:
        image_paths (list): List de chemins vers images
    
    Returns:
        dict: {
            'cover': 'data:image/jpeg;base64,...',
            'gallery': ['data:image/jpeg;base64,...', ...]
        }
    """
    
    from PIL import Image
    from io import BytesIO
    
    processed = {
        'cover': None,
        'gallery': []
    }
    
    for idx, image_path in enumerate(image_paths):
        try:
            # Ouvrir l'image
            img = Image.open(image_path)
            
            # Redimensionner selon position
            if idx == 0:  # Cover photo
                # Cover : 864x1296px (ratio A4)
                img.thumbnail((864, 1296), Image.Resampling.LANCZOS)
            else:  # Gallery photos
                # Gallery : max 600px largeur ou hauteur
                img.thumbnail((600, 600), Image.Resampling.LANCZOS)
            
            # Convertir en JPEG (compatible partout)
            output = BytesIO()
            img.save(output, format='JPEG', quality=90)
            image_data = output.getvalue()
            
            # Encoder en Base64
            base64_data = base64.b64encode(image_data).decode('utf-8')
            data_url = f"data:image/jpeg;base64,{base64_data}"
            
            # Classer
            if idx == 0:
                processed['cover'] = data_url
            else:
                processed['gallery'].append(data_url)
        
        except Exception as e:
            print(f"Error processing image {image_path}: {e}")
            continue
    
    return processed
```

#### Intégration dans le template HTML

```html
<!-- Dans template_brochure_chavannes_style.html -->

<!-- COVER PAGE -->
<div class="cover-image-wrapper">
    {{#if COVER_IMAGE}}
        <img src="{{COVER_IMAGE}}" alt="Cover">
    {{else}}
        <div class="cover-image-placeholder">[ PHOTO ]</div>
    {{/if}}
</div>

<!-- GALLERY IMAGES -->
{{#each GALLERY_IMAGES}}
    <div class="gallery-image">
        <img src="{{this}}" alt="Image {{@index}}">
    </div>
{{/each}}
```

Avec les data URLs Base64 (`data:image/jpeg;base64,...`), tout fonctionne directement.

---

## 📄 PAGINATION DYNAMIQUE (5-25+ pages)

### Logique de pagination

Chaque bien génère un nombre de pages variable selon :

```
PAGE 1 : COUVERTURE (toujours)
PAGE 2 : PRÉSENTATION GÉNÉRALE + 1ère image
PAGE 3 : GALERIE (2 images)
PAGE 4 : GALERIE (2 images) [si 4+ images]
...
PAGE N-1 : DISTRIBUTION DES PIÈCES
PAGE N : GALERIE FINALE ou SECTION CUSTOM
```

### Formule de pagination

```python
def calculate_page_count(num_images):
    """
    Calcule le nombre de pages en fonction des images
    
    Structure :
    - P1 : Couverture
    - P2 : Présentation + image 1
    - P3 onwards : Galerie (2 images/page)
    - PN : Distribution des pièces
    - PN+1 : Galerie finale (optionnel)
    """
    
    base_pages = 2  # Couverture + Présentation
    
    if num_images <= 1:
        pages = base_pages  # Juste couverture
    else:
        gallery_images = num_images - 1  # Exclut cover utilisée en P1
        gallery_pages = (gallery_images + 1) // 2  # 2 images par page
        pages = base_pages + gallery_pages
    
    # +1 si section Distribution des pièces
    if has_rooms_details:
        pages += 1
    
    return pages
```

### Exemple : 8 images

```
Page 1 : Couverture
Page 2 : Présentation générale + image 1
Page 3 : Galerie (images 2-3)
Page 4 : Galerie (images 4-5)
Page 5 : Galerie (images 6-7)
Page 6 : Galerie (image 8)
Page 7 : Distribution des pièces
─────
Total : 7 pages
```

### Exemple : 25 images

```
Page 1 : Couverture
Page 2 : Présentation + image 1
Page 3-14 : Galerie (images 2-25, 2 images/page = 12 pages)
Page 15 : Distribution des pièces
─────
Total : 15 pages
```

### Implémentation template

Le template HTML gère déjà la pagination dynamique avec Handlebars :

```html
<!-- PAGE 1 : COUVERTURE -->
<div class="cover-page">...</div>

<!-- PAGE 2 : PRÉSENTATION GÉNÉRALE -->
<div class="content-page page-break">
    {{#if GALLERY_IMAGES.0}}
    <div class="section-image">
        <img src="{{GALLERY_IMAGES.0}}" alt="Image 1">
    </div>
    {{/if}}
    ...
</div>

<!-- PAGES 3+: GALERIE (2 images/page) -->
{{#each GALLERY_IMAGES}}
    {{#if @index > 0}}  <!-- Exclut image 0 (déjà utilisée) -->
        {{#if @index % 2 == 1}}  <!-- Images 1, 3, 5, 7...  -->
        <div class="gallery-page page-break">
        {{/if}}
        
        <div class="gallery-image">
            <img src="{{this}}" alt="Image {{@index}}">
        </div>
        
        {{#if @index % 2 == 0 || @last}}  <!-- Images 2, 4, 6... ou dernière -->
        </div>
        {{/if}}
    {{/if}}
{{/each}}
```

---

## 🔄 FLUX COMPLET D'EXÉCUTION

### Étape 1 : Utilisateur remplit l'interface

```python
# CustomTkinter capture :
raw_notes = "Villa Chavannes, 7.5 pces, 202m² habitables..."
image_paths = [
    "/Users/jesus/Photos/cover.jpg",
    "/Users/jesus/Photos/img1.jpg",
    "/Users/jesus/Photos/img2.jpg",
    # ... jusqu'à 8+ images
]
property_type = "Villa individuelle"
```

### Étape 2 : Envoi au serveur Flask

```python
# POST /api/generate-brochure

import requests
import json

payload = {
    "raw_notes": raw_notes,
    "image_paths": image_paths,  # Ou les images directement
    "property_type": property_type,
    "has_rooms_details": True,  # Checkbox
    "additional_sections": ["location", "special_features"]
}

response = requests.post(
    "http://127.0.0.1:5000/api/generate-brochure",
    json=payload,
    timeout=120
)

result = response.json()
print(f"PDF généré : {result['pdf_url']}")
```

### Étape 3 : Serveur traite les données

```python
@app.route('/api/generate-brochure', methods=['POST'])
def generate_brochure():
    data = request.json
    
    # 3A. Encoder les images en Base64
    images_base64 = process_images_for_brochure(data['image_paths'])
    
    # 3B. Appeler Ollama pour générer le contenu
    ollama_data = generate_content_via_ollama(
        raw_notes=data['raw_notes'],
        property_type=data['property_type'],
        num_photos=len(data['image_paths'])
    )
    
    # 3C. Remplir le contexte template
    context = {
        'PROPERTY_TITLE': ollama_data['property']['title'],
        'PROPERTY_TYPE': ollama_data['property']['subtitle'],
        'PROPERTY_ADDRESS': ollama_data['property']['address'],
        'PROPERTY_DISTRICT': ollama_data['property']['district'],
        'COVER_IMAGE': images_base64['cover'],
        'DESCRIPTION_TEXT': ollama_data['description']['main'],
        'GALLERY_IMAGES': images_base64['gallery'],
        'ROOMS_DETAILS': {
            'description': ollama_data['rooms'].get('description', ''),
            'sections': ollama_data['rooms']['sections']
        }
    }
    
    # 3D. Rendre le template HTML
    from jinja2 import Template
    with open('template_brochure_chavannes_style.html', 'r', encoding='utf-8') as f:
        template_html = f.read()
    
    template = Template(template_html)
    html_content = template.render(**context)
    
    # 3E. Convertir en PDF
    import pdfkit
    output_filename = f"Brochure_{slugify(ollama_data['property']['title'])}.pdf"
    output_path = f'/output/{output_filename}'
    
    options = {
        'page-size': 'A4',
        'margin-top': '0',
        'margin-right': '0',
        'margin-bottom': '0',
        'margin-left': '0',
        'encoding': 'UTF-8',
        'no-outline': None,
        'enable-local-file-access': None,
    }
    
    pdfkit.from_string(html_content, output_path, options=options)
    
    return jsonify({
        'success': True,
        'pdf_url': output_path,
        'filename': output_filename,
        'page_count': calculate_page_count(len(data['image_paths']))
    })
```

### Étape 4 : Utilisateur télécharge le PDF

```python
@app.route('/api/download/<filename>', methods=['GET'])
def download_pdf(filename):
    """Télécharge le PDF généré"""
    file_path = os.path.join('/output', filename)
    
    if not os.path.exists(file_path):
        return {'error': 'File not found'}, 404
    
    return send_file(
        file_path,
        as_attachment=True,
        download_name=filename,
        mimetype='application/pdf'
    )
```

---

## 💻 CODE PRODUCTION - SERVEUR FLASK COMPLET

```python
# serveur.py

from flask import Flask, request, jsonify, send_file
from jinja2 import Template
import json
import base64
import os
from pathlib import Path
from datetime import datetime
import pdfkit
import ollama
from PIL import Image
from io import BytesIO
import requests
import logging

# Configuration
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB pour images

OLLAMA_API = "http://127.0.0.1:11434/api/generate"
OUTPUT_DIR = Path("./output")
TEMPLATES_DIR = Path("./templates")

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Créer dossiers
OUTPUT_DIR.mkdir(exist_ok=True)
TEMPLATES_DIR.mkdir(exist_ok=True)

# ========== FONCTIONS UTILITAIRES ==========

def slugify(text):
    """Convertit un texte en slug valide pour filename"""
    import re
    text = text.split('\n')[0]  # Prendre première ligne
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-').lower()[:50]

def encode_image_to_base64(image_path, resize_for='cover'):
    """
    Encode une image en Base64 avec redimensionnement
    
    Args:
        image_path: Chemin vers l'image
        resize_for: 'cover' (864x1296) ou 'gallery' (600x600)
    
    Returns:
        str: Data URL
    """
    try:
        img = Image.open(image_path)
        
        # Redimensionner
        if resize_for == 'cover':
            img.thumbnail((864, 1296), Image.Resampling.LANCZOS)
        else:
            img.thumbnail((600, 600), Image.Resampling.LANCZOS)
        
        # Convertir en JPEG
        output = BytesIO()
        img.save(output, format='JPEG', quality=90)
        image_data = output.getvalue()
        
        # Encoder
        base64_data = base64.b64encode(image_data).decode('utf-8')
        return f"data:image/jpeg;base64,{base64_data}"
    
    except Exception as e:
        logger.error(f"Error encoding image {image_path}: {e}")
        return None

def process_images_for_brochure(image_paths):
    """Traite toutes les images pour la brochure"""
    processed = {
        'cover': None,
        'gallery': []
    }
    
    for idx, image_path in enumerate(image_paths):
        resize_for = 'cover' if idx == 0 else 'gallery'
        data_url = encode_image_to_base64(image_path, resize_for)
        
        if data_url:
            if idx == 0:
                processed['cover'] = data_url
            else:
                processed['gallery'].append(data_url)
    
    return processed

def generate_content_via_ollama(raw_notes, property_type, num_photos):
    """
    Appelle Ollama pour générer le contenu structuré
    
    Returns:
        dict: Données structurées JSON
    """
    
    prompt = f"""Tu es un expert en rédaction immobilière suisse. Tu génères des descriptions 
luxueuses et professionnelles pour brochures immobilières premium.

DONNÉES BRUTES : {raw_notes}
TYPE DE BIEN : {property_type}
PHOTOS DISPONIBLES : {num_photos}

Génère UNIQUEMENT ce JSON (sans ```json ni texte avant/après) :

{{
  "property": {{
    "title": "Titre multilignes avec localisation, pièces et m²",
    "subtitle": "Sous-titre court",
    "address": "Adresse complète avec code postal",
    "district": "District ou région"
  }},
  "description": {{
    "main": "3-4 paragraphes séparés par \\n\\n"
  }},
  "rooms": {{
    "description": "",
    "sections": [
      {{"name": "Rez-de-chaussée", "items": ["Item 1", "Item 2"]}},
      {{"name": "1er étage", "items": ["Item 1", "Item 2"]}}
    ]
  }},
  "additional_info": {{
    "highlights": ["Point 1", "Point 2", "Point 3"],
    "location": "Texte localisation",
    "special_features": "Texte spécial"
  }}
}}

RÈGLES STRICTES :
- Tone professionnel suisse, pas de superlatifs excessifs
- N'invente RIEN qui n'est pas dans les données brutes
- Pas de prix, pas d'emojis, pas de caractères bizarres
- JSON parseable et valide uniquement"""
    
    try:
        response = ollama.generate(
            model='llama3.3',
            prompt=prompt,
            stream=False,
            timeout=120
        )
        
        response_text = response['response'].strip()
        response_text = response_text.replace('```json', '').replace('```', '').strip()
        
        data = json.loads(response_text)
        return data
    
    except json.JSONDecodeError as e:
        logger.error(f"JSON parse error: {e}")
        raise Exception(f"Ollama generated invalid JSON: {str(e)}")

def calculate_page_count(num_images, has_rooms=True):
    """Calcule le nombre de pages"""
    pages = 2  # Couverture + Présentation
    
    if num_images > 1:
        gallery_images = num_images - 1
        gallery_pages = (gallery_images + 1) // 2
        pages += gallery_pages
    
    if has_rooms:
        pages += 1
    
    return pages

# ========== API ENDPOINTS ==========

@app.route('/api/health', methods=['GET'])
def health():
    """Vérifier que le serveur est opérationnel"""
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})

@app.route('/api/generate-brochure', methods=['POST'])
def generate_brochure():
    """
    Génère une brochure PDF
    
    Body JSON :
    {
        "raw_notes": "Notes brutes...",
        "image_paths": ["/path/to/image1.jpg", ...],
        "property_type": "Villa",
        "has_rooms_details": true
    }
    """
    
    try:
        data = request.json
        raw_notes = data.get('raw_notes')
        image_paths = data.get('image_paths', [])
        property_type = data.get('property_type', 'Propriété')
        has_rooms = data.get('has_rooms_details', True)
        
        if not raw_notes:
            return {'error': 'raw_notes required'}, 400
        if not image_paths:
            return {'error': 'At least one image required'}, 400
        
        logger.info(f"Generating brochure with {len(image_paths)} images")
        
        # Étape 1 : Encoder images en Base64
        logger.info("Encoding images...")
        images_base64 = process_images_for_brochure(image_paths)
        
        # Étape 2 : Appeler Ollama
        logger.info("Calling Ollama...")
        ollama_data = generate_content_via_ollama(
            raw_notes=raw_notes,
            property_type=property_type,
            num_photos=len(image_paths)
        )
        
        # Étape 3 : Préparer contexte template
        context = {
            'PROPERTY_TITLE': ollama_data['property']['title'],
            'PROPERTY_TYPE': ollama_data['property']['subtitle'],
            'PROPERTY_ADDRESS': ollama_data['property']['address'],
            'PROPERTY_DISTRICT': ollama_data['property']['district'],
            'COVER_IMAGE': images_base64['cover'],
            'DESCRIPTION_TEXT': ollama_data['description']['main'],
            'GALLERY_IMAGES': images_base64['gallery'],
            'ROOMS_DETAILS': {
                'description': ollama_data['rooms'].get('description', ''),
                'sections': ollama_data['rooms']['sections']
            } if has_rooms else None
        }
        
        # Étape 4 : Rendre template
        logger.info("Rendering template...")
        with open(TEMPLATES_DIR / 'template_brochure_chavannes_style.html', 'r', encoding='utf-8') as f:
            template_html = f.read()
        
        template = Template(template_html)
        html_content = template.render(**context)
        
        # Étape 5 : Convertir en PDF
        logger.info("Converting to PDF...")
        output_filename = f"Brochure_{slugify(ollama_data['property']['title'])}.pdf"
        output_path = OUTPUT_DIR / output_filename
        
        options = {
            'page-size': 'A4',
            'margin-top': '0',
            'margin-right': '0',
            'margin-bottom': '0',
            'margin-left': '0',
            'encoding': 'UTF-8',
            'no-outline': None,
            'enable-local-file-access': None,
        }
        
        pdfkit.from_string(html_content, str(output_path), options=options)
        
        page_count = calculate_page_count(len(image_paths), has_rooms)
        
        logger.info(f"✓ Brochure generated: {output_filename} ({page_count} pages)")
        
        return jsonify({
            'success': True,
            'pdf_url': str(output_path),
            'filename': output_filename,
            'page_count': page_count,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error: {str(e)}", exc_info=True)
        return {'error': str(e)}, 500

@app.route('/api/download/<filename>', methods=['GET'])
def download_pdf(filename):
    """Télécharge un PDF généré"""
    try:
        file_path = OUTPUT_DIR / filename
        
        if not file_path.exists():
            return {'error': 'File not found'}, 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
    
    except Exception as e:
        return {'error': str(e)}, 500

@app.route('/api/list-brochures', methods=['GET'])
def list_brochures():
    """Liste les brochures générées"""
    try:
        brochures = sorted(OUTPUT_DIR.glob('*.pdf'), key=lambda x: x.stat().st_mtime, reverse=True)
        
        return jsonify({
            'brochures': [
                {
                    'filename': b.name,
                    'size': b.stat().st_size,
                    'created': datetime.fromtimestamp(b.stat().st_mtime).isoformat()
                }
                for b in brochures
            ]
        })
    
    except Exception as e:
        return {'error': str(e)}, 500

# ========== MAIN ==========

if __name__ == '__main__':
    logger.info("Starting Substi.ai Litos Server...")
    logger.info("Ollama API: http://127.0.0.1:11434")
    logger.info("Server running on http://127.0.0.1:5000")
    
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=False,
        threaded=True
    )
```

---

## 🎯 CHECKLIST IMPLÉMENTATION

### Avant de lancer

- [ ] Python 3.10+ installé
- [ ] `pip install flask jinja2 ollama pillow pdfkit requests`
- [ ] wkhtmltopdf installé (`brew install wkhtmltopdf` sur Mac)
- [ ] Ollama lancé (`ollama serve` - port 11434)
- [ ] Template `template_brochure_chavannes_style.html` dans `./templates/`
- [ ] Dossier `./output/` créé

### Démarrage

```bash
# Terminal 1 : Ollama
ollama serve

# Terminal 2 : Flask
python serveur.py

# Terminal 3 : Interface CustomTkinter (ou client HTTP)
python interface.py
```

### Test API

```bash
curl -X POST http://127.0.0.1:5000/api/health
# Réponse : {"status":"ok","timestamp":"2026-04-30T..."}
```

---

## 📚 DOSSIER FINAL À LIVRER

```
substi-ai-litos/
├── serveur.py                                  # Serveur Flask
├── interface.py                                # Interface CustomTkinter
├── templates/
│   └── template_brochure_chavannes_style.html  # Template HTML
├── output/                                     # PDFs générés (auto-créé)
├── requirements.txt                            # Dépendances Python
└── README.md                                   # Documentation
```

**requirements.txt** :
```
Flask==2.3.0
Jinja2==3.1.0
ollama==0.1.0
Pillow==10.0.0
pdfkit==1.0.0
requests==2.31.0
```

---

**Document créé pour l'implémentation complète de Substi.ai. Prêt pour développement. 🚀**
