# 📋 Validation & Checklist - Template Litos v2

## Fichiers Créés

| Fichier | Usage | Priorité |
|---------|-------|----------|
| `template_brochure_litos_v2.html` | **PRODUCTION** - Template avec variables Handlebars/Jinja2 à remplir par le serveur Flask | 🔴 Critical |
| `template_brochure_demo.html` | **TEST** - Version avec données mockées pour vérifier le design visuellement | 🟡 High |
| `IMPLEMENTATION_GUIDE.md` | **REFERENCE** - Guide complet : variables, JSON, code Flask exemple, notes Llama | 🟡 High |
| Ce fichier | **VALIDATION** - Checklist pour validation et tests | 🟢 Info |

---

## 🎯 Étape 1 : Validation Visuelle (MAINTENANT)

### 1.1 Ouvrir la version DÉMO

Ouvre **`template_brochure_demo.html`** dans ton navigateur et **compare visuellement** avec **`Brochure_Chavannes.pdf`** :

```
Checklist visuelle :
☐ Header avec logo "LITOS IMMOBILIER" et contact (vérifier alignement)
☐ Photo principale avec bordure bleu marine #18355d (top & bottom)
☐ Titre "Villa Chavannes avec Vue Panoramique" (taille, peso, espacement)
☐ Adresse "Chavannes-près-Renens, Vaud" bien positionnée
☐ 4 carrés bleus (🏠 Pièces, 📐 Surface, 🌍 Parcelle, 💰 Prix) avec valeurs
☐ Espacement général (breathing room / negative space) - luxe ✓
☐ Galerie d'images (3 images en grille : 1 grande à gauche, 2 petites à droite)
☐ Section "Présentation générale" avec titre + carré bleu
☐ Texte descriptif bien justifié et lisible
☐ "Points forts" avec 3 items en grid (carrés bleus ✓)
☐ Footer avec logo, adresse, date
```

### 1.2 Imprimer la démo en PDF

Dans ton navigateur (démo), appuie sur **Ctrl+P** (ou Cmd+P sur Mac) :

```
Checklist impression :
☐ Les couleurs sont correctes en PDF (bleu #18355d visible)
☐ Les images se rendent bien (pas de white space vide)
☐ Les textes sont nets et lisibles
☐ Les carrés bleus sont parfaits (40x40px)
☐ L'espacement entre éléments est régulier
☐ Pas de texto qui se coupe maladroitement entre pages
☐ Footer apparaît correctement en bas
```

### 1.3 Comparer avec le PDF référence

**Question critique :** Le design correspond-il à **`Brochure_Chavannes.pdf`** ?

- ✅ SI OUI → Valide ! Passe à l'**Étape 2**.
- ❌ SI NON → Détaille les différences et je ferai des ajustements.

**Différences attendues :** Les données sont mockées (images placeholder, texte de démo), mais la **structure, les couleurs, et le layout** doivent être **100% identiques**.

---

## 🚀 Étape 2 : Intégration Flask/Ollama (APRÈS validation visuelle)

Une fois le design APPROUVÉ, tu dois adapter le serveur Flask (`serveur.py`) pour :

### 2.1 Remplir le template avec Handlebars

```python
from jinja2 import Template

with open('template_brochure_litos_v2.html', 'r', encoding='utf-8') as f:
    template_html = f.read()

template = Template(template_html)

context = {
    'PROPERTY_TITLE': 'Villa Moderne au Bord du Lac',
    'PROPERTY_TYPE': 'Villa',
    'PROPERTY_ADDRESS': 'Chavannes-près-Renens, Vaud',
    'COVER_IMAGE': 'https://your-server.com/images/villa-1.jpg',
    'ROOMS': '6',
    'HABITABLE': '280',
    'PARCELLE': '1200',
    'PRICE': "CHF 2'800'000",
    'DESCRIPTION_TEXT': 'Texte généré par Llama...',
    'GALLERY_IMAGES': ['img1.jpg', 'img2.jpg', 'img3.jpg'],
    'GALLERY_CLASS': 'multi-image',  # ou 'single-image', 'double-image'
    'HIGHLIGHTS': [
        {'title': 'Architecture', 'description': 'Design épuré...'},
        {'title': 'Vue', 'description': 'Lac Léman...'},
        {'title': 'Finitions', 'description': 'Premium...'}
    ],
    'GENERATION_DATE': '30.04.2026',
    'ADDITIONAL_CONTENT': '',
    'ADDITIONAL_TITLE': ''
}

html_output = template.render(**context)
```

### 2.2 Convertir en PDF avec wkhtmltopdf

```python
import pdfkit

options = {
    'page-size': 'A4',
    'margin-top': '0',
    'margin-right': '0',
    'margin-bottom': '0',
    'margin-left': '0',
    'encoding': 'UTF-8',
    'no-outline': None,
    'enable-local-file-access': None,  # Important pour images locales
}

pdfkit.from_string(html_output, 'output.pdf', options=options)
```

### 2.3 Intégrer Ollama pour la génération du texte

Voir le code exemple complet dans **`IMPLEMENTATION_GUIDE.md`** (section "Code Flask").

### 2.4 Gestion des images

**Stratégie A : Images stockées en local**
```python
image_paths = [
    '/static/uploads/villa-cover.jpg',
    '/static/uploads/villa-interieur.jpg',
    '/static/uploads/villa-chambre.jpg'
]
# Puis passer à wkhtmltopdf avec --enable-local-file-access
```

**Stratégie B : Images base64**
```python
import base64

def img_to_base64(path):
    with open(path, 'rb') as f:
        return f'data:image/jpeg;base64,{base64.b64encode(f.read()).decode()}'

image_urls = [img_to_base64(p) for p in image_paths]
```

---

## ✅ Étape 3 : Test Ollama Prompt (CRITICAL)

Avant d'intégrer au serveur, **test le prompt Llama3.3 directement** :

### 3.1 Lancer Ollama

```bash
# Terminal 1 : Lancer le serveur Ollama
ollama serve

# Terminal 2 : Tester le modèle
ollama run llama3.3

# Test simple
>>> Bonjour, tu es assistant immobilier. Génère une description de villa.
```

### 3.2 Tester le prompt JSON

```bash
ollama run llama3.3 << 'EOF'
Tu es un rédacteur immobilier suisse expert. À partir de ces notes brutes, 
génère une description luxueuse pour une brochure immobilière.

Notes brutes : Villa Mont-sur-Rolle, 2.8M CHF, vue lac, 6 pièces, 280m², 1200m² terrain

Réponds UNIQUEMENT en JSON avec cette structure :
{
    "title": "Titre du bien (max 6 mots)",
    "address": "Adresse complète",
    "rooms": "Nombre de pièces",
    "habitable": "Surface m²",
    "parcelle": "Surface parcelle m²",
    "price": "CHF X'XXX'XXX",
    "description": "Texte descriptif (3-5 paragraphes)",
    "highlights": [
        {"title": "Titre 1", "description": "Description courte"},
        {"title": "Titre 2", "description": "Description courte"},
        {"title": "Titre 3", "description": "Description courte"}
    ]
}
EOF
```

### 3.3 Checklist Llama Output

```
☐ Output est du JSON valide (parsable)
☐ "title" est court et élégant
☐ "address" est une adresse complète
☐ "description" contient 3+ paragraphes
☐ "highlights" a exactement 3 items
☐ Texte est en français suisse correct
☐ Pas de caractères bizarres (ü au lieu de ü, etc.)
☐ Pas de sauts de ligne \\n bizarres
```

Si des problèmes → **affine le prompt** (voir IMPLEMENTATION_GUIDE.md section "Prompt Optimization").

---

## 🔧 Étape 4 : Intégration API (Après Ollama validée)

### 4.1 Structure d'appel API

Ton interface CustomTkinter devra appeler :

```
POST http://127.0.0.1:5000/api/generate-brochure

Body JSON :
{
    "raw_notes": "Villa Mont-sur-Rolle, 2.8M CHF, vue lac, 6 pièces, 280m², 1200m² terrain",
    "image_paths": [
        "/path/to/cover.jpg",
        "/path/to/img2.jpg",
        "/path/to/img3.jpg"
    ],
    "property_type": "Villa"
}

Response JSON :
{
    "success": true,
    "pdf_url": "/output/Brochure_Villa_Moderne.pdf",
    "llama_data": { ... },
    "message": "Brochure générée : ..."
}
```

### 4.2 Points clés dans le serveur

```python
# 1. Réception des images
images = request.json.get('image_paths', [])

# 2. Appel Ollama
response = ollama.generate(model='llama3.3', prompt=...)
llama_data = json.loads(response['response'])

# 3. Détermination classe galerie
gallery_class = {
    1: 'single-image',
    2: 'double-image'
}.get(len(images), 'multi-image')

# 4. Remplissage template
context = {...}
html = template.render(**context)

# 5. Conversion PDF
pdfkit.from_string(html, output_path, options=options)

# 6. Retour URL PDF au client
return {'pdf_url': output_path, ...}
```

---

## 📊 Étape 5 : Test Bout-à-Bout (E2E)

Une fois tout intégré :

```bash
# Terminal 1: Ollama
ollama serve

# Terminal 2: Flask
python serveur.py

# Terminal 3: Test API
curl -X POST http://127.0.0.1:5000/api/generate-brochure \
  -H "Content-Type: application/json" \
  -d '{
    "raw_notes": "Villa Mont-sur-Rolle, 2.8M CHF, vue lac, 6 pièces, 280m², 1200m² terrain",
    "image_paths": ["/path/to/cover.jpg"],
    "property_type": "Villa"
  }'
```

Checklist :

```
☐ Réponse JSON reçue sans erreur
☐ PDF généré et sauvegardé
☐ PDF contient toutes les données correctement
☐ Images s'affichent correctement
☐ Texte Llama est bien formaté
☐ Pas de caractères bizarres en PDF
☐ Marges/spacing sont parfaits
```

---

## 🎨 Personnalisations & Fine-Tuning

### Si les carrés bleus ne te plaisent pas

Modifie la couleur primaire dans le CSS du template :

```css
:root {
    --color-primary: #18355d;  /* ← Change cette couleur */
}
```

Alternative : `#2c5aa0`, `#1a4d7a`, `#0f3a5d`

### Si tu veux plus/moins d'espacement

```css
.cover-info {
    padding: 50px;  /* ← Augmente/diminue */
}

.specs-section {
    gap: 20px;  /* ← Espacement entre specs */
}
```

### Si tu veux changer la typographie

```css
:root {
    --font-body: 'Garamond', serif;  /* Essaye serif pour plus luxe */
}
```

### Si tu veux une galerie différente

CSS gère déjà :
- 1 image → Full width
- 2 images → 2 colonnes égales
- 3+ images → 2 colonnes, 1ère image sur 2 lignes

Pour **4 images** : Modifie le CSS `.gallery.multi-image .gallery-grid` :

```css
/* Pour 4 images en grille 2x2 sans accent */
.gallery.multi-image .gallery-grid {
    grid-template-columns: 1fr 1fr;
}

.gallery.multi-image .gallery-grid > :first-child {
    grid-row: span 1;  /* Pas d'accent */
}
```

---

## 🐛 Troubleshooting

### Problème : Images ne s'affichent pas en PDF

**Solution :**
```python
# Ajoute cette option à wkhtmltopdf
options = {
    'enable-local-file-access': None,  # ← IMPORTANT
    'load-error-handling': 'skip',
}
```

Ou utilise des URLs complètes plutôt que des chemins locaux.

### Problème : Texte Llama a des caractères bizarres

**Solution :**
```python
# Encode explicitement UTF-8
llama_text = response.encode('utf-8').decode('utf-8')
```

### Problème : PDF a des pages blanches

**Solution :**
```python
options = {
    'page-break-before': 'always',  # Force les page breaks
    'margin-top': '0',
    'margin-bottom': '0',
}
```

### Problème : Llama génère du texte pas assez luxueux

**Solution :** Affine le prompt. Ajoute :
```
"Utilise un ton sophistiqué, discret et professionnel.
Mentionne toujours : architecture, vue, finitions, proximité.
Évite les superlatifs excessifs ; reste suisse et élégant."
```

---

## 📋 Résumé des Actions

### Court terme (maintenant)

- [ ] Ouvre `template_brochure_demo.html` dans le navigateur
- [ ] Compare avec ton PDF de référence `Brochure_Chavannes.pdf`
- [ ] Valide le design (couleurs, layout, espacements)
- [ ] Imprime en PDF pour tester les images et marges

### Moyen terme (cette semaine)

- [ ] Teste le prompt Ollama directement
- [ ] Affine le prompt jusqu'à avoir du JSON propre
- [ ] Intègre le remplissage de template dans `serveur.py`
- [ ] Teste la conversion PDF avec wkhtmltopdf

### Long terme (production)

- [ ] Teste l'API bout-à-bout
- [ ] Connecte l'interface CustomTkinter au serveur
- [ ] Teste avec plusieurs biens réels
- [ ] Affine Llama prompt pour chaque type de bien (Villa, Maison, Chalet, etc.)

---

## 💬 Questions pour toi

1. **Le design visuel du template correspond-il à `Brochure_Chavannes.pdf` ?**
2. **Comment stockeras-tu les images ?** (local vs cloud)
3. **Veux-tu ajouter d'autres sections** (Location, Régime, etc.) ?
4. **Combien d'images typiquement par bien ?** (1, 2, 3, 5+)
5. **Veux-tu une page 3 optionnelle** pour "Détails techniques" ?

---

**Développé pour l'excellence immobilière. 🏗️✨**
