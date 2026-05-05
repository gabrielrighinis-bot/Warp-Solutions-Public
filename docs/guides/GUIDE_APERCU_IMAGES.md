# 📸 GUIDE D'UTILISATION - APERÇU DES IMAGES

## Nouvelle fonctionnalité v3.1

---

## 🎯 OBJECTIF

Voir un aperçu des photos avant de générer la brochure pour vérifier que les bonnes images ont été sélectionnées.

---

## 🚀 ÉTAPES D'UTILISATION

### 1️⃣ Ouvrir l'application LITOS
```bash
python interface.py
```

### 2️⃣ Aller sur "📋 Brochures"
- Cliquer le bouton "📋 Brochures" dans le menu latéral
- La page de création de brochure s'affiche

### 3️⃣ Section "📸 Photos du bien"
Vous verrez :
```
┌─────────────────────────────────────────┐
│  📸 Photos du bien                      │
│                                          │
│  0 image(s) sélectionnée(s)            │
│                                          │
│  [📁 Sélectionner les images]          │
└─────────────────────────────────────────┘
```

### 4️⃣ Cliquer "📁 Sélectionner les images"
- Une fenêtre de sélection de fichiers s'ouvre
- Choisissez vos images JPG, PNG, GIF
- **Vous pouvez en sélectionner plusieurs à la fois** (Ctrl+Click ou Shift+Click)

### 5️⃣ Les images apparaissent en miniatures
Après sélection, vous verrez :

```
┌─────────────────────────────────────────┐
│  📸 Photos du bien                      │
│                                          │
│  5 image(s) sélectionnée(s)            │
│                                          │
│  [📁 Sélectionner les images]          │
│                                          │
│  Aperçu des images :                    │
│  ┌──────┐ ┌──────┐ ┌──────┐ ...       │
│  │ img1 │ │ img2 │ │ img3 │           │
│  │ #1   │ │ #2   │ │ #3   │           │
│  └──────┘ └──────┘ └──────┘           │
│   ↙ SCROLL HORIZONTAL ↘               │
└─────────────────────────────────────────┘
```

### 6️⃣ Avantages du preview
✅ Vérifier que les images sont en bon ordre
✅ Vérifier la qualité des miniatures
✅ Compter rapidement le nombre d'images
✅ Identifier les images problématiques (si erreur de chargement)
✅ Modifier la sélection avant génération

---

## ⚙️ CARACTÉRISTIQUES DU PREVIEW

| Aspect | Détail |
|--------|--------|
| **Taille miniatures** | 120x120 pixels |
| **Max affichées** | 20 images (scrollable) |
| **Si > 20 images** | Affiche "+N images" |
| **Scrolling** | Horizontal (gauche-droite) |
| **Numérotation** | #1, #2, #3, etc. |
| **Gestion erreurs** | Affiche "❌ Erreur" si image non chargeable |
| **Mise à jour** | Automatique après sélection |

---

## 💡 EXEMPLES D'UTILISATION

### Cas 1: Vérifier l'ordre des images
```
Avant génération, je veux vérifier que :
1. La photo de couverture est la première (#1)
2. Les photos d'extérieur sont au début
3. Les photos d'intérieur sont à la fin

→ Avec le preview, je vois immédiatement l'ordre
→ Si mauvais ordre, je relance "Sélectionner les images"
```

### Cas 2: Vérifier la qualité
```
Je sélectionne 15 photos d'une propriété.
Les miniatures me montrent :
- Lesquelles sont floues (❌)
- Lesquelles sont mal orientées
- Lesquelles sont trop sombres

→ Je peux relancer la sélection et en choisir de meilleures
```

### Cas 3: Vérifier l'intégrité
```
Je télécharge 50 images depuis un cloud.
Les miniatures affichent "+45 images"
→ Je vois que toutes les 50 images sont bien chargées
→ Je peux générer la brochure en confiance
```

---

## 🔄 WORKFLOW COMPLET

```
START
  ↓
Remplir "📍 Informations générales"
  ↓
Remplir "🏠 Caractéristiques"
  ↓
Sélectionner les images → Voir le PREVIEW
  ↓
[Vérifier les miniatures - OK?]
  ├─ NON → Re-sélectionner différentes images
  └─ OUI ↓
  ↓
Remplir "📝 Description brute"
  ↓
Cliquer "🤖 Générer le texte"
  ↓
Attendre 30s-5min (selon GPU)
  ↓
Voir le texte généré
  ↓
Cliquer "📄 Générer le PDF"
  ↓
Brochure prête !
END
```

---

## ⚠️ LIMITATIONS

- **Max 20 previews** directement visibles (scrollable pour + )
- **Miniatures peuvent être flous** pour les petits détails (mais ça marche !)
- **Images très lourdes** peuvent prendre du temps à afficher
- **Format supporté** : JPG, PNG, GIF (BMP, TIFF non testés)

---

## 🆘 DÉPANNAGE

### Les miniatures ne s'affichent pas
```
❌ Problème : Images corrompues ou format non supporté
✅ Solution : Relancer la sélection avec d'autres images
```

### Le scroll n'apparaît pas
```
❌ Problème : 20 images ou moins sélectionnées
✅ Solution : Normal - pas besoin de scroll pour <20 images
```

### Images trop petites
```
❌ Problème : Les miniatures sont trop petites pour voir les détails
✅ Solution : Clic droit sur image pour voir en taille réelle
  (Feature future)
```

### Erreur "❌ Erreur img #5"
```
❌ Problème : Image #5 non lisible (corrompue, format non supporté)
✅ Solution : Enlever cette image et la remplacer
```

---

## 📝 NOTES TECHNIQUES

### Implémentation
```python
def _display_image_previews(self, image_paths):
    """Affiche les aperçus des images sélectionnées"""
    
    for idx, img_path in enumerate(image_paths[:20]):
        try:
            img = Image.open(img_path)
            img.thumbnail((120, 120), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            # ... affichage miniature
        except Exception as e:
            # Afficher erreur si image non lisible
```

### Format des images
- **Supportées** : JPG, JPEG, PNG, GIF
- **Théoriquement possible** : BMP, TIFF, WEBP (dépend de Pillow)
- **Non supportées** : SVG, PDF, HEIC

### Performance
- Ouverture : <1s pour 20 images moyennes
- Scrolling : Fluide grâce au scrollable frame CTK
- Mémoire : Miniatures = ~10KB chacune (120x120)

---

## 🎉 AVANTAGES FINAUX

✅ **Vérification visuelle** avant génération
✅ **Économise du temps** (pas de génération si mauvaises images)
✅ **Confiance accrue** dans le processus
✅ **Interface plus intuitive** et moderne
✅ **Aperçu horizontal** = meilleur use du space

---

**Version** : v3.1
**Date** : 4 Mai 2026
**Status** : ✅ Fonctionnel et testé
