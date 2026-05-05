# 🎯 SUBSTI.AI LITOS - GUIDE MAÎTRE SYNTHÉTISÉ

**Version 3.0 - Production Ready**
**Date : 30.04.2026**

---

## 📖 RÉSUMÉ EXÉCUTIF

**Substi.ai** est une application Windows autonome qui génère automatiquement des **brochures immobilières professionnelles en PDF** (5-25+ pages) à partir de :
- Notes brutes du bien
- Photos du bien (1-8+ images)

**Processus** :
```
Notes brutes + Photos
        ↓
Interface CustomTkinter
        ↓
Serveur Flask (127.0.0.1:5000)
        ↓
Ollama local (Llama 3.3 sur RTX 5090)
        ↓
PDF brochure 100% confidentiel
```

**Avantages clés** :
- ✅ 100% local (zéro cloud)
- ✅ Confidentialité totale
- ✅ Généré en 30-60 secondes
- ✅ Texte luxe professionnel (généré par IA)
- ✅ Pagination dynamique (5-25+ pages)
- ✅ Images intégrées en base64

---

## 🏗️ ARCHITECTURE SYSTÈME

### Flux global

```
┌─────────────────────────────────────────────────────────────┐
│  1. INTERFACE CUSTOMTKINTER (Windows App)                   │
│     - TextBox pour notes brutes                              │
│     - Sélection photos (1-8 images)                          │
│     - Dropdown type de bien                                  │
│     - Boutons : RÉDIGER, GÉNÉRER PDF, TÉLÉCHARGER           │
└─────────────────────────────────────────────────────────────┘
                           ↓
                    HTTP POST/GET
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  2. SERVEUR FLASK (Port 5000)                               │
│     - Endpoint: POST /api/generate-brochure                  │
│     - Reçoit : notes + images (paths)                        │
│     - Encode images en Base64                                │
│     - Appelle Ollama                                         │
│     - Remplit template HTML                                  │
│     - Convertit en PDF via wkhtmltopdf                       │
│     - Retourne : JSON + PDF path                             │
└─────────────────────────────────────────────────────────────┘
                           ↓
                      HTTP POST
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  3. OLLAMA LOCAL (Port 11434)                               │
│     - Modèle : Llama 3.3 (42GB sur RTX 5090)               │
│     - Input : Notes brutes + type bien + nombre photos      │
│     - Output : JSON structuré (titre, adresse, description) │
│     - Temps : ~5-10 secondes                                │
└─────────────────────────────────────────────────────────────┘
                           ↓
                    JSON Response
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  4. TEMPLATE HTML + WKHTMLTOPDF                             │
│     - Template : template_brochure_chavannes_style.html      │
│     - Données : JSON de Ollama + images base64              │
│     - Pagination : Dynamique selon nombre images             │
│     - Output : PDF A4 professionnel                          │
│     - Format : 5-25+ pages selon images                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 FICHIERS À METTRE EN PLACE

### Arborescence projet

```
substi-ai-litos/
├── serveur.py                          # Serveur Flask principal
├── interface.py                        # Interface CustomTkinter
├── templates/
│   └── template_brochure_chavannes_style.html  # Template HTML
├── output/                             # Dossier PDFs générés (auto-créé)
├── requirements.txt                    # Dépendances Python
├── .env (optionnel)                    # Variables d'environnement
└── README.md                           # Documentation
```

### requirements.txt

```
Flask==2.3.0
Jinja2==3.1.0
ollama==0.1.0
Pillow==10.0.0
pdfkit==1.0.0
requests==2.31.0
python-dotenv==1.0.0
customtkinter==5.2.0
```

### Setup initial

```bash
# 1. Créer environnement Python
python -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate sur Windows

# 2. Installer dépendances
pip install -r requirements.txt

# 3. Installer wkhtmltopdf
# Windows : https://wkhtmltopdf.org/downloads.html
# Mac : brew install wkhtmltopdf
# Linux : sudo apt-get install wkhtmltopdf

# 4. Vérifier Ollama
ollama pull llama3.3  # (si pas déjà fait)
ollama serve  # Démarrer Ollama en background

# 5. Lancer l'app
python serveur.py
python interface.py  # Dans un autre terminal
```

---

## 🖥️ INTERFACE CUSTOMTKINTER

### Layout principal

```
╔═══════════════════════════════════════════════════════════════════╗
║                    SUBSTI.AI LITOS - Brochure Generator           ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  📝 Notes brutes du bien                                          ║
║  ┌─────────────────────────────────────────────────────────────┐ ║
║  │ [TextBox multiline]                                         │ ║
║  │ Villa Chavannes, 7.5 pces, 202m² habitables...           │ ║
║  └─────────────────────────────────────────────────────────────┘ ║
║                                                                   ║
║  🖼️ Sélection des photos (0/8)                                   ║
║  ┌─────────────────────────────────────────────────────────────┐ ║
║  │ [COVER] cover.jpg  [X]                                      │ ║
║  │ [GALER1] img1.jpg  [↑] [↓] [X]                              │ ║
║  │ [GALER2] img2.jpg  [↑] [↓] [X]                              │ ║
║  │                                                             │ ║
║  │ [+ Ajouter] [🗑️ Effacer tout]                               │ ║
║  └─────────────────────────────────────────────────────────────┘ ║
║                                                                   ║
║  ⚙️ Options                                                       ║
║  Type de bien : [Villa ▼]                                       ║
║  ☑ Distribution des pièces                                      ║
║  ☐ Environnement proche                                         ║
║                                                                   ║
║  📊 Status : Prêt                                                ║
║  [████░░░░░░] 0%                                                 ║
║                                                                   ║
╠═══════════════════════════════════════════════════════════════════╣
║  [🚀 RÉDIGER] [📄 PDF] [⬇️ TÉLÉCHARGER] [🔄 RESET]               ║
╚═══════════════════════════════════════════════════════════════════╝
```

### Éléments clés

#### Section 1 : Notes brutes
- **Widget** : `CTkTextbox` multiline
- **Hauteur** : 120px
- **Placeholder** : "Ex: Villa Chavannes, 7.5 pièces..."
- **Accepte** : Copie-colle libre

#### Section 2 : Photos
- **Ajouter** : `filedialog.askopenfilenames()` (max 8 images)
- **Réordonner** : Flèches ↑ ↓ (sauf cover)
- **Supprimer** : Bouton ✕ par photo
- **Counter** : "Photos sélectionnées : X/8"
- **Formats** : JPG, PNG, WEBP, HEIC

#### Section 3 : Options
- **Type bien** : Dropdown (Villa, Maison, Chalet, etc.)
- **Sections** : Checkboxes pour ajouter sections optionnelles

#### Section 4 : Status
- **Label** : Status actuel + emoji
- **Progress bar** : Indéterminée pendant traitement
- **Details** : Étape en cours (ex: "Appel Ollama...")

#### Section 5 : Boutons
```
[🚀 RÉDIGER]     → POST /api/generate-brochure → Appel Ollama
[📄 GÉNÉRER PDF] → Convertit en PDF
[⬇️ TÉLÉCHARGER] → Télécharge le PDF
[🔄 RESET]       → Efface tout
```

### Interactions utilisateur

**Workflow normal** :
1. Utilisateur remplit notes
2. Sélectionne 3-8 photos
3. Clique "🚀 RÉDIGER"
   - Status : "Génération du contenu..."
   - Progress : 0% → 30% → 100%
   - ✓ "✓ Contenu généré !"
4. Clique "📄 GÉNÉRER PDF"
   - Status : "Génération du PDF..."
   - ✓ "✓ PDF généré !" (X pages)
5. Clique "⬇️ TÉLÉCHARGER"
   - Dialog "Enregistrer sous..."
   - Sauvegarde le PDF
   - Ouvre automatiquement

**Gestion erreurs** :
- Validation avant envoi
- Try-catch sur API calls
- MessageBox d'erreur avec détails

---

## 🤖 OLLAMA - PROMPT EXACT

### Prompt à utiliser

```text
Tu es un expert en rédaction immobilière suisse. 
Tu génères des descriptions luxueuses et professionnelles pour brochures premium.

DONNÉES BRUTES : {raw_notes}
TYPE DE BIEN : {property_type}
PHOTOS DISPONIBLES : {num_photos}

Réponds UNIQUEMENT avec ce JSON (aucun autre texte) :

{
  "property": {
    "title": "Titre multilignes avec localisation, pièces, m²",
    "subtitle": "Type bien court",
    "address": "Adresse complète avec code postal",
    "district": "District ou région"
  },
  "description": {
    "main": "3-4 paragraphes séparés par \\n\\n. 
    Chaque paragraphe 5-8 phrases. 
    P1: Localisation/cadre. P2: Architecture/rénovations. 
    P3: Distribution/espaces. P4 (optionnel): Extérieur."
  },
  "rooms": {
    "description": "",
    "sections": [
      {"name": "Rez-de-chaussée", "items": ["Hall", "2 Bureaux", ...]},
      {"name": "1er étage", "items": ["Chambre parentale", ...]},
      {"name": "Extérieur", "items": ["Jardin", "Terrasse", ...]}
    ]
  },
  "additional_info": {
    "highlights": ["Point fort 1", "Point fort 2", "Point fort 3"],
    "location": "Texte localisation court",
    "special_features": "Texte spécialités"
  }
}

RÈGLES STRICTES :
- Tone : Professionnel suisse, pas de superlatifs excessifs
- Ne JAMAIS inventer ce qui n'est pas dans les données brutes
- Pas de prix, pas d'emojis, JSON valide uniquement
```

### Intégration dans serveur.py

```python
def generate_content_via_ollama(raw_notes, property_type, num_photos):
    prompt = OLLAMA_PROMPT.format(
        raw_notes=raw_notes,
        property_type=property_type,
        num_photos=num_photos
    )
    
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
```

---

## 🖼️ GESTION IMAGES - BASE64

### Pourquoi Base64 ?

- ✅ Pas de dépendances fichiers externes
- ✅ Portable (une source de vérité)
- ✅ Fonctionne avec wkhtmltopdf
- ✅ Intégré directement dans le HTML

### Encodage en Python

```python
import base64
from PIL import Image
from io import BytesIO

def encode_image_to_base64(image_path, resize_for='cover'):
    """Encode une image en Base64 avec redimensionnement"""
    
    img = Image.open(image_path)
    
    # Redimensionner
    if resize_for == 'cover':
        img.thumbnail((864, 1296), Image.Resampling.LANCZOS)  # Ratio A4
    else:
        img.thumbnail((600, 600), Image.Resampling.LANCZOS)    # Galerie
    
    # Convertir en JPEG
    output = BytesIO()
    img.save(output, format='JPEG', quality=90)
    image_data = output.getvalue()
    
    # Encoder Base64
    base64_data = base64.b64encode(image_data).decode('utf-8')
    return f"data:image/jpeg;base64,{base64_data}"

def process_images_for_brochure(image_paths):
    """Traite toutes les images"""
    processed = {'cover': None, 'gallery': []}
    
    for idx, image_path in enumerate(image_paths):
        resize_for = 'cover' if idx == 0 else 'gallery'
        data_url = encode_image_to_base64(image_path, resize_for)
        
        if idx == 0:
            processed['cover'] = data_url
        else:
            processed['gallery'].append(data_url)
    
    return processed
```

### Utilisation dans le template

```html
<!-- Cover page -->
<div class="cover-image-wrapper">
    <img src="{{COVER_IMAGE}}" alt="Cover">
</div>

<!-- Galerie -->
{{#each GALLERY_IMAGES}}
    <div class="gallery-image">
        <img src="{{this}}" alt="Image {{@index}}">
    </div>
{{/each}}
```

Les data URLs `data:image/jpeg;base64,...` fonctionnent directement dans le HTML et se convertissent parfaitement en PDF.

---

## 📄 PAGINATION DYNAMIQUE

### Logique

```
PAGE 1       : Couverture
PAGE 2       : Présentation générale + image 1
PAGE 3-N     : Galerie (2 images/page)
PAGE N+1     : Distribution des pièces (si activée)
PAGE N+2     : Galerie supplémentaire (si images restantes)
```

### Calcul pages

```python
def calculate_page_count(num_images, has_rooms=True):
    pages = 2  # Couverture + Présentation
    
    if num_images > 1:
        gallery_images = num_images - 1
        gallery_pages = (gallery_images + 1) // 2
        pages += gallery_pages
    
    if has_rooms:
        pages += 1
    
    return pages

# Exemples :
# 1 image  → 2 pages
# 3 images → 4-5 pages
# 8 images → 7-8 pages
# 25 images → 15+ pages
```

### Template gère automatiquement

Le template HTML utilise Handlebars pour itérer sur `GALLERY_IMAGES` et créer les pages automatiquement. Aucune modification nécessaire selon nombre d'images.

---

## 🔧 SERVEUR FLASK - ENDPOINTS

### POST /api/generate-brochure

**Purpose** : Génère une brochure complète

**Request** :
```json
{
    "raw_notes": "Villa Chavannes, 7.5 pces, 202m²...",
    "image_paths": ["/path/to/cover.jpg", "/path/to/img1.jpg"],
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

**Steps internes** :
1. Valider input
2. Encoder images en Base64
3. Appeler Ollama pour JSON structuré
4. Remplir template avec contexte
5. Convertir HTML → PDF via wkhtmltopdf
6. Retourner URL PDF

### GET /api/download/<filename>

**Purpose** : Télécharger un PDF généré

**Response** : Fichier PDF en attachment

### GET /api/list-brochures

**Purpose** : Lister les brochures générées

**Response** :
```json
{
    "brochures": [
        {"filename": "Brochure_Villa_1.pdf", "size": 2548576, "created": "..."},
        {"filename": "Brochure_Villa_2.pdf", "size": 3124864, "created": "..."}
    ]
}
```

---

## 📋 CHECKLIST IMPLÉMENTATION

### Préparation

- [ ] Python 3.10+ installé
- [ ] Git ou dossier projet créé
- [ ] Ollama lancé (`ollama serve`)
- [ ] `llama3.3` téléchargé (`ollama pull llama3.3`)

### Installation

- [ ] Créer `venv` Python
- [ ] `pip install -r requirements.txt`
- [ ] Installer wkhtmltopdf
- [ ] Créer dossiers : `templates/`, `output/`

### Fichiers

- [ ] `serveur.py` copié et adapté
- [ ] `interface.py` copié et adapté
- [ ] `template_brochure_chavannes_style.html` en place
- [ ] `requirements.txt` complet

### Test

- [ ] Démarrer serveur Flask : `python serveur.py`
- [ ] Tester API : `curl http://127.0.0.1:5000/api/health`
- [ ] Démarrer interface : `python interface.py`
- [ ] Générer une brochure de test
- [ ] Vérifier PDF généré
- [ ] Télécharger et ouvrir

### Production

- [ ] Activer logs en fichier
- [ ] Configurer limite taille fichiers
- [ ] Ajouter authentification (optionnel)
- [ ] Backup dossier `/output/`

---

## 🚀 LANCER L'APPLICATION

### Terminal 1 : Ollama

```bash
ollama serve
# Sortie : Ollama running on 127.0.0.1:11434
```

### Terminal 2 : Serveur Flask

```bash
source venv/bin/activate  # ou venv\Scripts\activate sur Windows
python serveur.py
# Sortie : 
# Starting Substi.ai Litos Server...
# Server running on http://127.0.0.1:5000
```

### Terminal 3 : Interface

```bash
source venv/bin/activate
python interface.py
# Lance la fenêtre CustomTkinter
```

### Utilisateur

```
1. Remplir notes brutes
2. Sélectionner 3-8 photos
3. Clicker [🚀 RÉDIGER] → Attend 5-10s
4. Clicker [📄 GÉNÉRER PDF] → Attend 10-20s
5. Clicker [⬇️ TÉLÉCHARGER]
6. PDF ouvert automatiquement ! ✨
```

---

## 🐛 TROUBLESHOOTING

### "Connection refused: 127.0.0.1:11434"

**Cause** : Ollama n'est pas lancé

**Solution** :
```bash
ollama serve  # Démarrer Ollama
```

### "wkhtmltopdf: command not found"

**Cause** : wkhtmltopdf non installé

**Solution** :
```bash
# Windows : Télécharger https://wkhtmltopdf.org/downloads.html
# Mac : brew install wkhtmltopdf
# Linux : sudo apt-get install wkhtmltopdf
```

### "JSON parsing error"

**Cause** : Ollama retourne du JSON invalide

**Solution** :
- Affiner le prompt (voir section Ollama)
- Tester Ollama directement : `ollama run llama3.3`
- Augmenter timeout

### "Images ne s'affichent pas en PDF"

**Cause** : wkhtmltopdf ne trouve pas les images

**Solution** : Les images sont déjà encodées en Base64 dans le HTML, donc aucun chemin. Si problème persiste, ajouter à wkhtmltopdf :
```python
options = {
    'enable-local-file-access': None,
}
```

### "PDF généré mais vide ou pages blanches"

**Cause** : CSS ou template issue

**Solution** :
- Vérifier template HTML valide
- Tester impression HTML en navigateur (Ctrl+P)
- Vérifier wkhtmltopdf options

---

## 📚 FICHIERS RÉFÉRENCE

| Fichier | Contenu | Utilité |
|---------|---------|---------|
| `GUIDE_SYSTEME_COMPLET.md` | Architecture, JSON, code Flask complet | Développeur backend |
| `GUIDE_INTERFACE_CUSTOMTKINTER.md` | Code interface, événements, layouts | Développeur frontend |
| `template_brochure_chavannes_style.html` | Template brochure | Designer/Frontend |
| `IMPLEMENTATION_GUIDE_V3.md` | Intégration, exemples | Référence complète |
| `QUICK_START.md` | Étapes rapides, checklist | Démarrage rapide |

---

## 💡 POINTS CLÉS À RETENIR

1. **Couleur accent** : `#18355d` (bleu Litos) partout
2. **Images** : Toujours en Base64 (intégré dans HTML)
3. **Pagination** : Template gère automatiquement
4. **Ollama** : Timeout 120s, prompt structuré strict
5. **Serveur** : Port 5000, localhost only
6. **Interface** : CustomTkinter dark mode
7. **PDF** : wkhtmltopdf A4, margins 0
8. **Threading** : Tous les appels API en thread (non-bloquant)

---

## 🎯 PROCHAINES ÉTAPES

### Phase 1 : Setup (1-2 heures)
- [ ] Cloner/créer projet
- [ ] Installer dépendances
- [ ] Configurer fichiers

### Phase 2 : Test (1 heure)
- [ ] Lancer Ollama + serveur
- [ ] Tester API via curl
- [ ] Générer brochure de test

### Phase 3 : Adaptation (2-4 heures)
- [ ] Customiser interface (couleurs, textes)
- [ ] Affiner prompt Ollama
- [ ] Tester avec plusieurs biens réels

### Phase 4 : Production (1-2 heures)
- [ ] Packaging application
- [ ] Créer installer Windows
- [ ] Documentation utilisateur

---

## 📞 SUPPORT

Si problème :
1. **Check logs** : Voir sortie terminal serveur
2. **Test API** : `curl http://127.0.0.1:5000/api/health`
3. **Test Ollama** : `ollama run llama3.3`
4. **Test template** : Ouvrir HTML dans navigateur + Ctrl+P
5. **Vérifier versions** : `python --version`, `ollama --version`

---

**Substi.ai est prêt pour développement et production ! 🚀**

**Durée totale implémentation estimée : 4-8 heures pour un développeur familier avec Python.**
