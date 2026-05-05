# 🚀 QUICK START - Substi.ai Litos v3

## 📦 Fichiers à utiliser

Tu as maintenant reçu **3 fichiers** :

### 1. `template_brochure_chavannes_style.html` 
**← C'EST TON TEMPLATE DE PRODUCTION**
- Variables Handlebars/Jinja2 pour remplissage automatique
- Structure flexible (1-8+ images)
- Design 100% match avec ton PDF Chavannes
- À utiliser dans `serveur.py` pour les vraies données

### 2. `template_brochure_demo_chavannes.html`
**← C'EST POUR TESTER LE DESIGN MAINTENANT**
- Données mockées (placeholder images)
- Ouvre dans navigateur
- Ctrl+P pour imprimer en PDF et valider le design
- Supprime ou ignore après validation

### 3. `IMPLEMENTATION_GUIDE_V3.md`
**← LA BIBLE D'INTÉGRATION**
- Structure JSON complète
- Code Flask exemple prêt à copier-coller
- Gestion des images
- Troubleshooting

---

## ✅ ÉTAPES IMMÉDIATEMENT (< 5 min)

### 1️⃣ Validation visuelle du design
```bash
# Ouvre cette URL dans ton navigateur :
file:///path/to/template_brochure_demo_chavannes.html

# PUIS :
- Compare visuellement avec Brochure_Chavannes.pdf
- Appuie sur Ctrl+P (Cmd+P sur Mac)
- Imprimer en PDF
- Valide que ça match
```

**Checklist :**
- ☐ Header bleu marine OK ?
- ☐ Photos prominentes OK ?
- ☐ Titres bleu marine OK ?
- ☐ Sections "Présentation générale" + "Distribution des pièces" OK ?
- ☐ Galerie 2 images par page OK ?
- ☐ Espacement général OK (pas trop serré) ?

### 2️⃣ Si APPROUVÉ → Passe à l'intégration
Si tout est OK visuellement, tu peux maintenant intégrer dans `serveur.py`.

### 3️⃣ Si NON APPROUVÉ → Dis-moi les différences
Si quelque chose cloche, **décris exactement** ce qui ne match pas et je fais les ajustements.

---

## 🔧 INTÉGRATION SERVEUR FLASK (Après validation)

### Étape 1 : Copie le code Flask

Dans ton `serveur.py`, remplace la section "generate-brochure" par le code complet dans `IMPLEMENTATION_GUIDE_V3.md`.

### Étape 2 : Adapte tes chemins

```python
# Remplace ces chemins par les tiens :
with open('template_brochure_chavannes_style.html', 'r', encoding='utf-8') as f:
    template_html = f.read()
```

### Étape 3 : Test l'API

```bash
curl -X POST http://127.0.0.1:5000/api/generate-brochure \
  -H "Content-Type: application/json" \
  -d '{
    "raw_notes": "Villa Chavannes, 7.5 pces, 202m² habitables...",
    "image_paths": ["/path/to/cover.jpg", "/path/to/img2.jpg"],
    "property_type": "Villa individuelle"
  }'
```

Résultat attendu :
```json
{
  "success": true,
  "pdf_url": "/output/Brochure_Villa.pdf",
  "filename": "Brochure_Villa.pdf",
  "message": "Brochure générée : Brochure_Villa.pdf"
}
```

---

## 🤖 OLLAMA PROMPT (Avant intégration)

### Test local d'abord :

```bash
# Terminal 1 : Lancer Ollama
ollama serve

# Terminal 2 : Tester le prompt
ollama run llama3.3
```

Puis copie-colle le prompt de `IMPLEMENTATION_GUIDE_V3.md` et teste avec les notes réelles.

**Objectif :** Llama doit générer du JSON VALIDE et structuré.

---

## 📋 STRUCTURE DES IMAGES

### Minimum
- **1 image** = Cover photo
- **3 images** = Cover + présentation + galerie

### Recommandé
- **5-6 images** = Cover + présentation + galerie + distribution + galerie supplémentaire

### Maximum
- **8+ images** = Couvert + plusieurs galeries complètes

Le template gère tout automatiquement. Aucune modification HTML nécessaire.

---

## 📝 POINTS CLÉS À RETENIR

| Aspect | Détail |
|--------|--------|
| **Header couverture** | Bleu marine (#18355d) avec texte blanc |
| **Photos** | Très prominentes (300px ou plus) |
| **Titre principal** | Multi-lignes, grande taille (48px) |
| **Description** | 2 colonnes, justifiée |
| **Sections** | Titres bleu marine, listes avec bullets |
| **Galerie** | 2 images par page |
| **Flexible** | Template adapte automatiquement 1-8+ images |
| **Colors** | #18355d (bleu), #2c2c2c (texte), blanc |

---

## 🎯 WORKFLOW COMPLET (Après intégration)

```
1. User ouvre CustomTkinter
   ↓
2. Saisit notes brutes (ou copie depuis PDF)
   ↓
3. Sélectionne photos (cover + galerie)
   ↓
4. Clique "RÉDIGER" 
   → Appelle Ollama
   → Génère JSON structuré
   ↓
5. Clique "GÉNÉRER PDF"
   → Flask remplit template
   → wkhtmltopdf convertit en PDF
   → Fichier prêt au téléchargement
   ↓
6. PDF est prêt à envoyer au client ✨
```

---

## 🚨 RED FLAGS À ÉVITER

❌ Ne change pas la couleur (#18355d) sans raison
❌ Ne diminue pas les marges (espace blanc = luxe)
❌ Ne réduis pas la taille des photos
❌ Ne change pas le layout des pages
❌ N'utilise pas de fonts exotiques (reste simple)

---

## 💡 PERSONNALISATIONS FUTURES

### Si tu veux ajouter une 3ème section (après Distribution) :

Voir `{{CUSTOM_SECTION}}` dans le template. Exemple :

```python
custom_section = {
    'title': 'Environnement proche',
    'image': 'url_image',
    'content': 'Texte description...'
}
```

### Si tu veux changer la couleur bleu :

```css
:root {
    --color-primary: #2c5aa0;  /* Nouvelle couleur */
}
```

### Si tu veux plus/moins de colonnes de texte :

```css
.section-description {
    column-count: 2;  /* Change 2 en 1 ou 3 */
}
```

---

## 📞 RÉSUMÉ FINAL

✅ **3 fichiers reçus et prêts :**
1. Template production
2. Template démo
3. Guide complet d'implémentation

✅ **Ce qu'il te reste à faire :**
1. Valider le design (DÉMO en navigateur)
2. Intégrer le code Flask
3. Tester avec Ollama
4. Connecter à ton interface CustomTkinter

✅ **Résultat final :**
- Brochures PDF de luxe générées automatiquement ✨
- Support 1-8+ images flexibly
- Texte généré par Ollama
- Design professionnel suisse
- 100% confidentiel (local sur ta RTX 5090)

---

**La magie du Substi.ai commence maintenant ! 🚀**

Des questions ? Des ajustements ? Je suis là pour.
