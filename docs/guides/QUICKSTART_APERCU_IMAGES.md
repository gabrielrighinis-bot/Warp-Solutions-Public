# 🎬 QUICKSTART - Aperçu des Images (v3.1)

**⏱️ Temps de lecture** : 2 minutes  
**🎯 Objectif** : Comprendre et utiliser le preview des images

---

## ✅ AVANT DE COMMENCER

```
✓ LITOS interface lancée (python interface.py)
✓ Serveur Flask actif (port 5000)
✓ Images préparées (JPG, PNG, ou GIF)
```

---

## 🚀 EN 5 ÉTAPES

### 1️⃣ Cliquez "📋 Brochures"
Depuis le menu latéral, sélectionnez "📋 Brochures"

### 2️⃣ Trouvez "📸 Photos du bien"
Scrollez jusqu'à la section "📸 Photos du bien"

### 3️⃣ Cliquez "📁 Sélectionner les images"
```
Avant :  "0 image(s) sélectionnée(s)"
         [📁 Sélectionner les images]

Après :  "5 image(s) sélectionnée(s)"
         [📁 Sélectionner les images]
         
         Aperçu des images :
         ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐
         │#1│ │#2│ │#3│ │#4│ │#5│
         └──┘ └──┘ └──┘ └──┘ └──┘
```

### 4️⃣ Vérifiez l'ordre
- Images numérotées #1, #2, #3, etc.
- Vérifiez que l'ordre est correct
- Regardez les miniatures pour la qualité

### 5️⃣ Continuez avec la génération
Si OK → Remplissez le reste et générez !  
Si NON → Cliquez à nouveau "📁 Sélectionner les images"

---

## 🎨 CE QUE VOUS VERREZ

### Miniatures
```
Taille : 120x120 pixels
Format : Miniatures scrollables horizontales
Numéros : #1, #2, #3, etc.
Scroll : Glissez vers la gauche/droite si > 20 images
```

### Si trop d'images
```
Exemple : 50 images sélectionnées

Affichage :
┌──┐ ┌──┐ ... ┌──┐  +45 images
│#1│ │#2│     │#20│
└──┘ └──┘ ... └──┘
```

### Si erreur
```
❌ Erreur img #7
```
→ Cette image est corrompue ou format non supporté

---

## ⏱️ DURÉES

| Action | Temps |
|--------|-------|
| Cliquer "Sélectionner images" | 1-2s |
| Dialog fichiers s'ouvre | <1s |
| Charger 20 images | <1s |
| Afficher miniatures | <1s |
| **TOTAL** | **~3-5s** |

---

## 📝 CAS D'USAGE

### ✅ BON : Vérifier l'ordre
```
Je sélectionne : photo couverture, 3 extérieurs, 4 intérieurs
Je vois : #1 couverture (OK), #2-4 extérieurs (OK), #5-8 intérieurs (OK)
Je peux : Générer en confiance
```

### ✅ BON : Identifier une mauvaise image
```
Je sélectionne : 10 photos
Je vois : #7 est trop sombre (visible dans miniature)
Je peux : Relancer la sélection et en choisir une meilleure
```

### ✅ BON : Compter rapidement
```
Je sélectionne : Plusieurs images
Je vois : "+15 images" (= 20+15 = 35 total)
Je sais : Combien d'images pour la brochure
```

### ❌ MAUVAIS : Modifier l'ordre après
```
❌ Pas possible dans le preview
✅ Solution : Relancer "Sélectionner images" dans le bon ordre
```

### ❌ MAUVAIS : Zoom sur miniature
```
❌ Pas possible de zoomer sur la miniature
✅ Solution : Ouvrir l'image dans l'explorateur si besoin
```

---

## 🆘 PROBLÈMES COURANTS

### Les miniatures ne s'affichent pas
```
→ Attendre 1-2 secondes
→ Vérifier que les images sont JPG/PNG
→ Vérifier qu'aucune image n'est corrompue
```

### "❌ Erreur img #5"
```
→ Image #5 est corrompue ou format non supporté
→ Solution : Enlever cette image et en choisir une autre
```

### Le scroll n'apparaît pas
```
→ C'est normal si < 20 images
→ Le scroll apparaît automatiquement si > 20 images
```

### Miniatures trop petites pour voir les détails
```
→ C'est normal (120x120px = aperçu rapide)
→ Relancer la sélection si besoin de voir plus de détails
```

---

## 🎯 WORKFLOW COMPLET

```
START
 │
 └─ Aller sur "📋 Brochures"
     │
     └─ Scrollez jusqu'à "📸 Photos du bien"
         │
         └─ Cliquez "📁 Sélectionner images"
             │
             └─ Dialog fichiers s'ouvre
                 │
                 ├─ Sélectionnez 1-100+ images
                 │
                 └─ Cliquez "Ouvrir"
                     │
                     └─ Miniatures s'affichent
                         │
                         ├─ VÉRIFIEZ l'ordre et qualité
                         │
                         ├─ Si OK :
                         │  └─ Continuez (remplissez autres sections)
                         │
                         └─ Si NON :
                            └─ Re-cliquez "Sélectionner images"
                                 │
                                 └─ Choisissez d'autres images
                                     │
                                     └─ Retour à VÉRIFIEZ
 │
 └─ Générez la brochure (🤖 + 📄)
     │
     └─ Brochure prête !
END
```

---

## 💡 TIPS & TRICKS

### Tip 1 : Sélection multiple
```
Windows :
- Ctrl+Click pour sélectionner plusieurs fichiers
- Shift+Click pour sélectionner une plage

Mac :
- Cmd+Click pour sélectionner plusieurs fichiers
- Shift+Click pour sélectionner une plage
```

### Tip 2 : Ordre des fichiers
```
Important : Préparez vos images dans le bon ordre AVANT de les sélectionner
- Nommez-les : 01_couverture.jpg, 02_exterieur.jpg, etc.
- Cliquez-les dans cet ordre
- Vérifiez dans le preview
```

### Tip 3 : Qualité
```
Pour le meilleur résultat :
- Photos en haute résolution (2MB+ par photo)
- Bien éclairées
- Sans watermark (si possible)
- Formats : JPG (OK), PNG (OK), GIF (OK)
```

### Tip 4 : Réutiliser
```
Si vous allez générer plusieurs brochures du même bien :
- Notepad : Sauvegardez le chemin des images
- Windows Explorer : Créez un dossier "Bien_XYZ" avec toutes les photos
- Sélectionnez-les dans le même ordre chaque fois
```

---

## 📊 INFOS TECHNIQUES (Pour curieux)

### Formats supportés
```
✅ JPG/JPEG
✅ PNG
✅ GIF
⚠️ BMP/TIFF (dépend de Pillow)
❌ SVG, PDF, HEIC
```

### Miniatures
```
Taille : 120x120 pixels
Qualité : Réduite (pour rapidité d'affichage)
Nombre max affichées : 20 (scrollable)
Gestion mémoire : Efficace (~10KB par miniature)
```

### Performance
```
Affichage : < 1 seconde
Scroll : Fluide (CTK ScrollableFrame)
Erreurs : Gestion gracieuse (affiche "❌ Erreur")
```

---

## ✨ AVANTAGES DE LA NOUVELLE FEATURE

✅ Voir avant de générer = **Économise du temps**  
✅ Vérifier l'ordre = **Qualité garantie**  
✅ Repérer les mauvaises images = **Moins d'erreurs**  
✅ Compter rapidement = **Planification rapide**  
✅ Interface moderne = **Meilleure UX**  

---

## 🎉 C'EST BON !

Vous savez maintenant comment utiliser le preview des images.  
Prochaines étapes :

1. Testez-le vous-même
2. Si questions → Consultez GUIDE_APERCU_IMAGES.md (complet)
3. Commencez à générer des brochures !

---

**Document** : Quickstart Aperçu Images  
**Version** : v3.1  
**Temps** : 2-3 min à lire  
**Prêt** : ✅ Oui, utilisez-le maintenant !

🚀 **Happy brochuring!**
