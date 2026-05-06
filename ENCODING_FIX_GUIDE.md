# Fix Encodage UTF-8 - WARP Solutions

## Problème Détecté
L'interface affichait des caractères mal codés (par exemple "CrÃ©er" au lieu de "Créer").

## Solutions Appliquées

### 1. ✅ Directive d'Encodage UTF-8
Tous les fichiers Python contiennent maintenant:
```python
# -*- coding: utf-8 -*-
```

Fichiers corrigés:
- `src/frontend/interface.py`
- `src/backend/serveur.py`
- `src/core/updater.py`
- `src/core/analytics.py`
- `launcher.py`

### 2. ✅ Nettoyage des Caractères Corrompus
Les caractères de décoration UTF-8 mal encodés ont été remplacés par des tirets simples.

### 3. ✅ Fichier Batch avec Support UTF-8
Un nouveau fichier a été créé:
- `LANCER_WARP_UTF8.bat`

Utilisation:
```batch
LANCER_WARP_UTF8.bat  # Lance WARP avec support UTF-8 activé
```

## Comment Utiliser

### Pour Windows Console (Cmd)
```batch
chcp 65001
python launcher.py
```

### Recommandé: Utiliser le fichier batch
```batch
LANCER_WARP_UTF8.bat
```

### Alternative: Configuration Système
Windows 10/11 (Version 1909+):
1. Paramètres → Horloge et langue → Langue
2. Cochez "Utiliser Unicode UTF-8 pour la prise en charge multilingue"
3. Redémarrez l'ordinateur

## Vérification

Pour vérifier que l'encodage fonctionne:
```python
python -c "print('✅ Caractères spéciaux: Créer, générales, Caractéristiques')"
```

Vous devriez voir les caractères français s'afficher correctement.

## Code Page Windows

- `chcp 850` = Latin (DOS)
- `chcp 1252` = Western European (Windows)
- **`chcp 65001` = UTF-8** ← Recommandé

## Problèmes Potentiels

Si l'affichage est toujours incorrect:
1. Vérifiez que le terminal support UTF-8 (Windows Terminal recommandé)
2. Utilisez `LANCER_WARP_UTF8.bat` au lieu de cmd.exe classique
3. Mettez à jour Windows à la dernière version
4. Changez la police de la console en "Consolas" ou "Cascadia Code"

## Fichiers Modifiés

```
src/frontend/interface.py       → Directive UTF-8 + nettoyage
src/backend/serveur.py          → Directive UTF-8
src/core/updater.py             → Directive UTF-8
src/core/analytics.py           → Directive UTF-8
launcher.py                     → Directive UTF-8
LANCER_WARP_UTF8.bat            → Nouveau fichier (lanceur UTF-8)
```

---

**Status:** ✅ Encodage UTF-8 Correctif Appliqué
**Date:** 2026-05-06
