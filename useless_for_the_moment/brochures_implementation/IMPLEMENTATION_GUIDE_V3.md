# Template Litos v3 - Guide d'Implémentation (Design Chavannes)

## 📋 Résumé des Changements

Le nouveau template (`template_brochure_chavannes_style.html`) est rédessiné pour correspondre **EXACTEMENT** au design de ta brochure de référence (Brochure_Chavannes.pdf).

### Structure des pages :

| Page | Contenu | Flexible |
|------|---------|----------|
| **1** | COUVERTURE (Header bleu + grande photo) | ✅ Photo custom |
| **2** | Présentation générale (Photo + texte 2 colonnes) | ✅ 1ère image galerie |
| **3** | Galerie (2 images) | ✅ Images 2-3 |
| **4** | Distribution des pièces (Photo + listes) | ✅ Images + listes |
| **5+** | Galerie supplémentaire (pairs 2 images) | ✅ Images 4-8+ |

---

## 📐 Structure JSON Complète

```json
{
  "property": {
    "title": "Au coeur de la campagne entre Lausanne et Payerne\n7,5 pces\n202 m² habitable",
    "type": "Villa individuelle",
    "address": "1512 Chavannes-sur-Moudon (VD)",
    "district": "District de la Broye",
    "subtitle": "Sublime villa individuelle"
  },
  "cover": {
    "image": "url_or_base64_image"
  },
  "description": {
    "text": "Texte complet en 3-4 paragraphes..."
  },
  "gallery": {
    "images": [
      "url_image_1",
      "url_image_2",
      "url_image_3",
      "url_image_4",
      "url_image_5",
      "url_image_6",
      "url_image_7",
      "url_image_8"
    ]
  },
  "rooms_details": {
    "description": "Texte optionnel d'introduction",
    "sections": [
      {
        "name": "Rez-de-chaussée",
        "items": [
          "Hall d'entrée avec vestiule",
          "2 Bureaux",
          "Séjour avec grande baie vitrée donnant accès à la terrasse",
          "Cuisine ouverte sur la salle à manger",
          "Salle à manger donnant accès à la terrasse",
          "WC visiteurs"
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
        "name": "2ème étage",
        "items": [
          "Studio indépendant avec cuisine et salle de bain (douche, lavabo, WC)",
          "2 disponibles de 36.58 m² et 16.12 m²",
          "Sauna de 5 m²",
          "Buanderie de 15.55 m²"
        ]
      },
      {
        "name": "Combles",
        "items": ["Disponible"]
      },
      {
        "name": "Extérieur",
        "items": [
          "Grand jardin arboré et soigné",
          "Terrasse en bois de 53.34 m²",
          "Espace pour brasero intégré",
          "Garage + 3 places de parc extérieures"
        ]
      }
    ]
  },
  "custom_section": {
    "title": "Titre optionnel pour page custom",
    "image": "url_image_optionnel",
    "content": "Contenu texte optionnel"
  }
}
```

---

## 🔧 Variables Template Handlebars

Toutes les variables que tu dois fournir au template :

### Obligatoires

| Variable | Type | Description | Exemple |
|----------|------|-------------|---------|
| `{{PROPERTY_TITLE}}` | string (multiline) | Titre + infos clés | `"Au coeur de la campagne\n7,5 pces\n202 m² habitable"` |
| `{{PROPERTY_TYPE}}` | string | Type de bien | `"Villa individuelle"` |
| `{{PROPERTY_ADDRESS}}` | string | Adresse complète | `"1512 Chavannes-sur-Moudon (VD)"` |
| `{{PROPERTY_DISTRICT}}` | string | District/région | `"District de la Broye"` |
| `{{COVER_IMAGE}}` | string (URL/base64) | Photo couverture | `/images/cover.jpg` |
| `{{DESCRIPTION_TEXT}}` | string (multiline) | Description générale | Texte long (voir exemple) |

### Optionnels mais recommandés

| Variable | Type | Description | Exemple |
|----------|------|-------------|---------|
| `{{GALLERY_IMAGES}}` | array | URLs des images (max 8) | `["img1.jpg", "img2.jpg", ...]` |
| `{{ROOMS_DETAILS}}` | object | Section "Distribution des pièces" | Voir structure JSON |
| `{{CUSTOM_SECTION}}` | object | Page supplémentaire custom | Voir structure JSON |

---

## 💾 Code Flask - Exemple Complet

```python
from flask import Flask, render_template, jsonify, request
from jinja2 import Template
import json
from datetime import datetime
import pdfkit
import ollama

app = Flask(__name__)

@app.route('/api/generate-brochure', methods=['POST'])
def generate_brochure():
    """
    Génère une brochure PDF à partir des notes brutes
    
    Body JSON attendu :
    {
        "raw_notes": "Villa Chavannes, 7.5 pces, 202m² habitables, 891m² terrain...",
        "image_paths": ["/path/to/cover.jpg", "/path/to/img2.jpg", ...],
        "property_type": "Villa individuelle"
    }
    """
    
    data = request.json
    raw_notes = data.get('raw_notes')
    image_paths = data.get('image_paths', [])
    property_type = data.get('property_type', 'Villa')
    
    # === 1. APPEL OLLAMA POUR GÉNÉRER LES DONNÉES ===
    
    prompt = f"""Tu es un expert en rédaction immobilière suisse. À partir de ces notes brutes,
    génère une description luxueuse et professionnelle pour une brochure immobilière premium.
    
    Notes brutes : {raw_notes}
    Type de bien : {property_type}
    
    Réponds UNIQUEMENT en JSON avec cette structure EXACTE :
    {{
        "property_title": "Titre avec infos clés (max 3 lignes, incluant pces et m² habitables)",
        "property_address": "Adresse complète (ex: 1512 Chavannes-sur-Moudon (VD))",
        "property_district": "District ou région (ex: District de la Broye)",
        "property_subtitle": "Sous-titre court (ex: Sublime villa individuelle)",
        "description": "Description générale en 3-4 paragraphes, texte justifié suisse",
        "rooms_sections": [
            {{
                "name": "Rez-de-chaussée",
                "items": ["Item 1", "Item 2", ...]
            }},
            {{
                "name": "1er étage",
                "items": ["Item 1", "Item 2", ...]
            }},
            ...
        ]
    }}
    
    Règles IMPORTANTES :
    - Ton : Professionnel, luxueux, discret - approche suisse
    - Contenu : Mentionne toujours localisation, commodités, agencement, finitions
    - Format : Chaque paragraphe séparé par \\n\\n
    - Listes : Détaille par étage/zone
    - Pas de superlatifs excessifs - laisse les photos parler
    """
    
    response = ollama.generate(
        model='llama3.3',
        prompt=prompt,
        stream=False
    )
    
    response_text = response.get('response', '{}')
    
    # Nettoyer le JSON (supprimer les backticks Markdown si présents)
    response_text = response_text.replace('```json', '').replace('```', '').strip()
    llama_data = json.loads(response_text)
    
    # === 2. CONSTRUIRE LE CONTEXTE TEMPLATE ===
    
    # Formater title avec sauts de ligne pour HTML
    title_html = llama_data.get('property_title', '').replace('\n', '<br>')
    
    # Préparer les sections salle
    rooms_details = None
    if llama_data.get('rooms_sections'):
        rooms_details = {
            'description': llama_data.get('rooms_description', ''),
            'sections': llama_data.get('rooms_sections', [])
        }
    
    template_context = {
        'PROPERTY_TITLE': llama_data.get('property_title', ''),
        'PROPERTY_TYPE': llama_data.get('property_subtitle', property_type),
        'PROPERTY_ADDRESS': llama_data.get('property_address', ''),
        'PROPERTY_DISTRICT': llama_data.get('property_district', ''),
        'COVER_IMAGE': image_paths[0] if image_paths else '',
        'DESCRIPTION_TEXT': llama_data.get('description', ''),
        'GALLERY_IMAGES': image_paths[1:] if len(image_paths) > 1 else [],  # Exclut la cover
        'ROOMS_DETAILS': rooms_details,
        'CUSTOM_SECTION': ''
    }
    
    # === 3. RENDRE LE TEMPLATE ===
    
    with open('template_brochure_chavannes_style.html', 'r', encoding='utf-8') as f:
        template_html = f.read()
    
    template = Template(template_html)
    html_content = template.render(**template_context)
    
    # === 4. CONVERTIR EN PDF ===
    
    output_filename = f"Brochure_{llama_data.get('property_title', 'Bien').split()[0]}.pdf"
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
    
    # === 5. RETOUR ===
    
    return jsonify({
        'success': True,
        'pdf_url': output_path,
        'filename': output_filename,
        'message': f'Brochure générée : {output_filename}'
    })

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
```

---

## 🎯 Flux d'utilisation

### Depuis l'interface CustomTkinter :

1. **User entre les notes brutes** :
   ```
   "Villa Chavannes, 7.5 pièces, 202m² habitables, 891m² terrain, 
    3 étages, garage, terrasse, jardin, district Broye, vue campagne"
   ```

2. **User sélectionne les images** :
   - Cover photo (première image)
   - Galerie (2-8 images supplémentaires)

3. **Bouton RÉDIGER** → Appelle Ollama → Génère JSON structuré

4. **Bouton GÉNÉRER PDF** → Flask remplit template → Crée PDF

5. **PDF téléchargeable** → Affichage dans l'interface

---

## 🖼️ Gestion des images

### Nombre d'images flexible

- **1 image** → Cover seulement (pages 1)
- **2-3 images** → Cover + présentation + galerie (pages 1-3)
- **4-5 images** → Cover + présentation + galerie + distribution + galerie (pages 1-4)
- **6-8+ images** → Toutes les pages + galéries multiples (pages 1-5+)

### Format des images

**Option A : URLs statiques** (recommandé pour wkhtmltopdf)
```python
image_paths = [
    '/static/uploads/property-123-cover.jpg',
    '/static/uploads/property-123-img1.jpg',
    ...
]
```

**Option B : Base64** (si images générées en mémoire)
```python
import base64
with open('image.jpg', 'rb') as f:
    base64_str = base64.b64encode(f.read()).decode()
    image_url = f'data:image/jpeg;base64,{base64_str}'
```

---

## 🔍 Points clés de Llama prompt

### Ce que Llama DOIT générer :

1. **Title** : Titre + nombre de pièces + m² habitables sur plusieurs lignes
2. **Description** : 3-4 paragraphes justifiés, ton suisse professionnel
3. **Rooms sections** : Listes détaillées par étage/zone (avec items clés)

### Ce que Llama NE DOIT PAS faire :

❌ Générer du texte trop commercial/exagéré
❌ Inventer des caractéristiques non mentionnées
❌ Ajouter des tirets ou caractères bizarres
❌ Inclure des prix ou estimations

---

## 📝 Exemples de données réelles

### Exemple Chavannes (du PDF) :

```json
{
  "property_title": "Au coeur de la campagne entre Lausanne et Payerne\n7,5 pces\n202 m² habitable",
  "property_type": "Sublime villa individuelle",
  "property_address": "1512 Chavannes-sur-Moudon (VD)",
  "property_district": "District de la Broye",
  "description": "Située à Chavannes-sur-Moudon, cette villa individuelle de 7,5 pièces offre un cadre de vie idéal pour une famille...",
  "rooms_sections": [
    {
      "name": "Rez-de-chaussée",
      "items": ["Hall d'entrée", "2 Bureaux", "Séjour", "Cuisine", "Salle à manger", "WC visiteurs"]
    },
    ...
  ]
}
```

---

## ⚙️ Configuration wkhtmltopdf

Important pour images et marges :

```python
options = {
    'page-size': 'A4',
    'margin-top': '0',
    'margin-right': '0',
    'margin-bottom': '0',
    'margin-left': '0',
    'encoding': 'UTF-8',
    'no-outline': None,
    'enable-local-file-access': None,  # ← CRITICAL pour images locales
    'load-error-handling': 'skip',      # ← Ignore les erreurs d'images
    'load-error-skipping': True,
}
```

---

## 🚀 Prochaines étapes

1. ✅ **Valider le design DÉMO** (`template_brochure_demo_chavannes.html`)
   - Ouvrir dans navigateur
   - Comparer avec `Brochure_Chavannes.pdf`
   - Imprimer en PDF (Ctrl+P)

2. **Tester Ollama prompt** en local
   - Vérifier que le JSON généré est valide
   - Affiner le prompt si nécessaire

3. **Intégrer dans serveur Flask**
   - Utiliser le code exemple ci-dessus
   - Tester l'API `POST /api/generate-brochure`

4. **Connecter l'interface CustomTkinter**
   - Envoyer les notes + images au serveur
   - Recevoir l'URL du PDF
   - Télécharger/afficher le résultat

---

## 🐛 Troubleshooting

### Les images ne s'affichent pas

**Solution :** Ajoute `enable-local-file-access` aux options wkhtmltopdf (voir ci-dessus)

### Le texte Llama a des retours à la ligne bizarres

**Solution :** Llama génère `\n` mais tu dois traiter en vrai sauts de ligne :
```python
description = llama_data.get('description', '').replace('\\n', '\n')
```

### Le PDF a des pages blanches

**Solution :** CSS issue. Vérifie que `.section-content` a `flex: 1` et structure correcte.

### Llama génère un JSON mal formé

**Solution :** Améliore le prompt avec plus de contraintes :
```
"Réponds UNIQUEMENT avec du JSON valide, rien d'autre.
Pas de texte avant ou après. Pas de ```json. Juste l'objet JSON."
```

---

**Design créé pour l'excellence immobilière suisse. 🏗️✨**
