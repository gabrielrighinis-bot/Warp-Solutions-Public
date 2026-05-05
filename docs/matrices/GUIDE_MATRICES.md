# 📋 Guide des Matrices de Programmation

## Objectif

Les **matrices de programmation** sont des documents de suivi du contexte et de l'état du projet. Elles conservent:
- L'historique des décisions
- Les tâches complétées et en cours
- Les dépendances et priorités
- Les points bloquants
- Les validations

Quand tu dis **"lis les matrices"** ou **"consulte la dernière matrice"**, je dois:
1. Lire ce guide
2. Lire la matrice la plus récente du dossier
3. Rédiger une nouvelle matrice basée sur l'état actuel + tâches demandées

---

## Structure d'une Matrice

### Nom du fichier
```
MATRICE_YYYYMMDD_HHMM.md
```

Exemple: `MATRICE_20260505_1805.md`

### En-tête (obligatoire)
```markdown
# Matrice de Programmation - IAS
**Date**: 2026-05-05  
**Heure**: 18:05 UTC+2  
**Version**: 1.0.0  
**Statut Global**: [INITIAL / IN_PROGRESS / REVIEW / COMPLETE]
```

### Sections à inclure

#### 1. Contexte Actuel
Résumé court de l'état du projet:
- Milestones complétés
- État des modules clés
- Blocages connus

#### 2. Tâches Demandées
Ce qui a été demandé dans cette session:
- [ ] Tâche 1
- [ ] Tâche 2
- [ ] Tâche 3

#### 3. Plan d'Action
Étapes pour accomplir les tâches:
1. Étape 1
2. Étape 2
3. Étape 3

#### 4. État des Modules
Tableau récapitulatif:
| Module | Statut | Validé | Notes |
|--------|--------|--------|-------|
| backend | ✅ | OUI | Prêt prod |
| frontend | 🔄 | NON | En intégration |

#### 5. Blocages / Risques
Lister les problèmes connus:
- 🔴 **Critique**: ...
- 🟡 **Important**: ...
- 🔵 **Informatif**: ...

#### 6. Validations Effectuées
```
✅ Linter (no errors)
✅ Tests (12/12 passed)
✅ Compilation (all OK)
⏳ Build (pending)
```

#### 7. Prochaines Étapes
Après cette session:
- Quoi faire ensuite
- Dépendances externes
- Dates cibles

---

## Exemple de Matrice Minimale

```markdown
# Matrice de Programmation - IAS
**Date**: 2026-05-05  
**Heure**: 18:05 UTC+2  
**Version**: 1.0.0  
**Statut Global**: IN_PROGRESS

## Contexte
- Réorganisation projet: ✅ COMPLETE
- Intégration updater: ✅ COMPLETE
- Documentation release: ✅ COMPLETE
- Tests: ✅ 12/12 passing

## Tâches Demandées
- [x] Créer dossier matrices
- [x] Écrire guide matrices
- [ ] Créer première matrice

## Plan d'Action
1. Créer structure dossier
2. Écrire ce guide
3. Créer exemple

## Blocages
Aucun blocage identifié.

## Validations
✅ Tous les tests passent
✅ Aucune erreur linter

## Prochaines Étapes
- Créer matrice v1.0.1 planning
- Configurer Kdrive
- Tester auto-update
```

---

## Quand Créer une Matrice ?

Crée une matrice:
- ✅ **En fin de session** (résumer ce qui a été fait)
- ✅ **Avant de démarrer gros changement** (planifier)
- ✅ **Quand statut change** (INITIAL → IN_PROGRESS)
- ✅ **Après validation** (tests, build)
- ✅ **Avant release** (checklist finale)

---

## Organisation du Dossier

```
docs/matrices/
├── GUIDE_MATRICES.md              # CE FICHIER
├── MATRICE_20260505_1805.md       # Création du système
├── MATRICE_20260505_1810.md       # Première release prep
├── MATRICE_20260506_0900.md       # Daily standup
├── ...
└── INDEX.md                       # Index de toutes les matrices (optionnel)
```

---

## Nomenclature des Sections

Utilise ces tags pour les statuts:

**Module Status**:
- ✅ COMPLETE
- 🔄 IN_PROGRESS
- ⏳ PENDING
- ❌ FAILED
- 🔵 ON_HOLD

**Blocages**:
- 🔴 CRITIQUE (empêche avancer)
- 🟡 IMPORTANT (ralentit)
- 🔵 INFO (note)
- 🟢 RESOLVED (était blocage, résolu)

**Validations**:
- ✅ PASS
- ❌ FAIL
- ⏳ PENDING
- ⚠️ WARNING

---

## Comment Je Dois Agir (pour l'assistant)

Quand l'utilisateur dit:
> "Lis les matrices"  
> "Consulte la dernière matrice"  
> "Regarde les matrices"  

Je dois:
1. Lire `docs/matrices/GUIDE_MATRICES.md` (CE GUIDE)
2. Lire la matrice la plus récente du dossier
3. Comprendre le contexte passé
4. Créer une **nouvelle matrice** basée sur:
   - L'état de la dernière matrice
   - Les nouvelles tâches demandées
   - Les validations effectuées
5. Sauvegarder avec timestamp (date + heure actuelles)

---

## Avantages

- 📝 **Continuité**: Pas de perte de contexte entre sessions
- 🎯 **Tracabilité**: Historique complet des décisions
- ✅ **Validation**: État des tests/build à chaque étape
- 🗂️ **Organisation**: Tout centralisé au même endroit
- 🚀 **Release-ready**: Checklist avant déploiement

---

## Exemples de Noms

```
MATRICE_20260505_1805.md  # 2026-05-05 à 18:05
MATRICE_20260506_0900.md  # 2026-05-06 à 09:00
MATRICE_20260506_1430.md  # 2026-05-06 à 14:30 (après midi)
```

---

## Format ISO 8601 (référence)

- **Date**: YYYYMMDD (ex: 20260505)
- **Heure**: HHMM (ex: 1805 = 18:05)
- **Exemple complet**: 20260505_1805 = 2026-05-05 à 18h05

---

## Conseils

1. **Sois concis**: Les matrices ne sont pas des romans
2. **Utilise les tableaux**: Plus lisible que du texte
3. **Utilise les emojis**: Aidez pour scanner rapidement
4. **Inclus des checksums**: OK/FAIL/PENDING pour rapidité
5. **Relie au code**: Cite les fichiers/PR concernés

---

## Format Suggested pour Checklist

```
## État des Tâches

### Backend
- [x] API /api/config
- [x] API /api/analytics  
- [ ] Logging amélioré
- [x] CORS restreint

### Frontend
- [x] Intégration updater
- [x] Intégration analytics
- [ ] Dark mode 2.0
```

---

**Version du Guide**: 1.0  
**Dernière mise à jour**: 2026-05-05  
**Auteur**: Gabriel (Assistant IA)

---

💡 **Note**: Ce guide est vivant. Mets-le à jour si tu veux ajouter/changer des sections!
