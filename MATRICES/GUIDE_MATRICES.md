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
# Matrice de Programmation - WARP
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
# Matrice de Programmation - WARP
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
- [OK] En fin de session (résumer ce qui a été fait)
- [OK] Avant de démarrer gros changement (planifier)
- [OK] Quand statut change (INITIAL → IN_PROGRESS)
- [OK] Après validation (tests, build)
- [OK] Avant release (checklist finale)

**RAPPEL IMPORTANT**: Aucun emoji dans la matrice elle-même!

---

## Organisation du Dossier

```
MATRICES/                                 # ROOT CHILD - Tout les matrices et rapports
├── GUIDE_MATRICES.md                    # CE FICHIER
├── INDEX.md                             # Index de toutes les matrices
├── LAUNCHER_SUMMARY.md                  # Résumé launcher
│
├── MATRICE_latest/                      # 📌 DOSSIER COURANT
│   └── MATRICE_20260506_0221.md         # MATRICE ACTIVE UNIQUEMENT
│
├── MATRICES_old/                        # 📦 ARCHIVES MATRICES EXÉCUTÉES
│   ├── MATRICE_20260505_1852.md
│   ├── MATRICE_20260505_1850.md
│   ├── MATRICE_20260505_1831.md
│   └── ... (max 5 dernières conservées)
│
├── RAPPORTS/                            # 📋 RAPPORTS D'EXÉCUTION (tests, validations)
│   ├── TEST_REPORT_20260505_1827.md
│   ├── COMPLETION_REPORT.md
│   └── VERIFICATION_CORRECTIONS.md
│
├── RAPPORTS_PHASE/                      # 📊 RAPPORTS RÉSUMÉ PAR PHASE
│   ├── RAPPORT_PHASE1_*.md
│   ├── RAPPORT_PHASE2_20260505.md
│   └── RAPPORT_PHASE3_*.md              (sera créé après Phase 3)
│
└── PHASE3_EXECUTION/                    # 🚀 GUIDES OPÉRATIONNELS PHASE 3
    ├── START_HERE_JOUR_J1.md            (Démarrage Phase 3)
    ├── JOUR_J1_QUICK_START.md           (Résumé rapide)
    ├── CHECKLIST_JOUR_J1.md             (Checklist d'exécution)
    ├── INDEX_JOUR_J1.md                 (Index Phase 3)
    ├── LAUNCHER_GUIDE.md                (Guide launcher détaillé)
    └── LAUNCHER_README.txt              (Doc launcher - format txt)
```

### ⚠️ RÈGLE DE ZÉRO TOLÉRANCE AUX FICHIERS VOLANTS

**S'applique à** :
- 📊 **Matrices** (fichiers `MATRICE_*.md`) → MATRICES/MATRICE_latest/ + MATRICES/MATRICES_old/
- 📋 **Rapports exécution** (fichiers `*REPORT*.md`, `*VERIFICATION*.md`) → MATRICES/RAPPORTS/
- 📊 **Rapports phase** (fichiers `RAPPORT_PHASE*.md`) → MATRICES/RAPPORTS_PHASE/
- 🚀 **Guides Phase 3** (fichiers JOUR_J1, LAUNCHER) → MATRICES/PHASE3_EXECUTION/

**Tous les fichiers doivent être rangés dans cette structure. AUCUN fichier matrix/report/guide à la racine ou en dehors de MATRICES/.**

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

## 🚨 RÈGLE STRICTE : PAS D'EMOJIS DANS LES MATRICES

### â›" INTERDICTION ABSOLUE

**Tu ne dois JAMAIS utiliser d'emojis dans les matrices.**

Les emojis sont UNIQUEMENT autorisés dans:
- Les commentaires privés (notes personnelles)
- Les logs interactifs (terminal)
- Les rapports non-techniques

### Pourquoi?

1. **Professionnalisme** : Les matrices sont des documents formels
2. **Compatibilité** : Les emojis peuvent causer des problèmes d'encodage
3. **Lisibilité** : Sur certains systèmes, les emojis s'affichent mal
4. **Archivage** : Les matrices doivent rester stables dans le temps

### Alternative: Utilise les symboles texte

**Au lieu de :**
```
✅ COMPLETE
🔴 CRITIQUE
📋 Tâche
```

**Utilise :**
```
[OK] COMPLETE
[CRITICAL] CRITIQUE
[TASK] Tâche
```

---

## Nomenclature des Sections

---

## 🚨 PROCÉDURE DE NETTOYAGE AUTOMATIQUE

**À CHAQUE FOIS que tu lis ce guide**, tu DOIS:**

### 1️⃣ Générer une nouvelle matrice
```
1. Créer un fichier: MATRICE_YYYYMMDD_HHMM.md
   - YYYY = année actuelle (ex: 2026)
   - MM = mois (ex: 05)
   - DD = jour (ex: 06)
   - HH = heure UTC+2 (ex: 15)
   - MM = minutes (ex: 48)
   
   Exemple: MATRICE_20260506_1548.md

2. Ranger IMMÉDIATEMENT dans: MATRICES/MATRICE_latest/
3. Remplacer la précédente matrice dans MATRICE_latest/
4. L'ancienne matrice va automatiquement à MATRICES_old/
```

### 2️⃣ Nettoyer MATRICES_old/ (garder les 5 dernières)
```
1. Lister tous les fichiers dans MATRICES_old/
2. Trier par date décroissante (les plus récentes d'abord)
3. Garder les 5 DERNIÈRES matrices seulement
4. Supprimer TOUTES les autres
5. Exemple:
   ✅ MATRICE_20260506_0221.md (plus récente)
   ✅ MATRICE_20260505_1852.md
   ✅ MATRICE_20260505_1850.md
   ✅ MATRICE_20260505_1831.md
   ✅ MATRICE_20260505_1805.md
   ❌ Supprimer les autres
```

### 3️⃣ Centraliser TOUS les rapports
```
1. Chercher tous les fichiers rapports:
   - TEST_REPORT_*.md → MATRICES/RAPPORTS/
   - COMPLETION_REPORT.md → MATRICES/RAPPORTS/
   - VERIFICATION_*.md → MATRICES/RAPPORTS/
   - RAPPORT_PHASE*.md → MATRICES/RAPPORTS_PHASE/
   
2. Les déplacer TOUS vers le bon dossier
3. NO fichiers rapports en dehors de MATRICES/RAPPORTS/ ou MATRICES/RAPPORTS_PHASE/
```

### 4️⃣ Vérifier guides Phase 3
```
✅ Tous les guides Phase 3 dans MATRICES/PHASE3_EXECUTION/:
   - START_HERE_JOUR_J1.md
   - JOUR_J1_QUICK_START.md
   - CHECKLIST_JOUR_J1.md
   - INDEX_JOUR_J1.md
   - LAUNCHER_GUIDE.md
   - LAUNCHER_README.txt
```

### 5️⃣ Vérifier zéro tolérance
```
✅ Aucun fichier MATRICE_*.md à la racine
✅ Aucun fichier MATRICE_*.md dans docs/ ou ailleurs
✅ Aucun fichier *REPORT*.md en dehors de MATRICES/RAPPORTS/
✅ Aucun fichier RAPPORT_PHASE*.md en dehors de MATRICES/RAPPORTS_PHASE/
✅ Aucun fichier JOUR_J1 en dehors de MATRICES/PHASE3_EXECUTION/
✅ Aucun fichier LAUNCHER_* en dehors de MATRICES/PHASE3_EXECUTION/
✅ Aucun fichier volant (orphelin)
```

---

## Nomenclature des Sections

---

## Comment Je Dois Agir (pour l'assistant)

Quand l'utilisateur dit:
> "Lis les matrices"  
> "Consulte la dernière matrice"  
> "Regarde les matrices"  

Je dois:
1. Lire `MATRICES/GUIDE_MATRICES.md` (CE GUIDE)
2. Exécuter la **PROCÉDURE DE NETTOYAGE AUTOMATIQUE** (voir section précédente)
3. Lire la matrice active dans `MATRICES/MATRICE_latest/`
4. Comprendre le contexte passé
5. Créer une **nouvelle matrice** basée sur:
   - L'état de la matrice actuelle
   - Les nouvelles tâches demandées
   - Les validations effectuées
6. Ranger dans `MATRICES/MATRICE_latest/` avec timestamp actuel (date + heure UTC+2)
7. Vérifier la procédure nettoyage (5 dernières dans MATRICES_old/, rapports dans RAPPORTS/)

---

## Procédure Exacte: Créer et Ranger une Matrice

```markdown
# Étape 1: LIRE ce guide
Fichier: MATRICES/GUIDE_MATRICES.md

# Étape 2: NETTOYER
- Vérifier MATRICES_old/ (max 5)
- Vérifier MATRICES/RAPPORTS/ (tous les rapports)
- Supprimer fichiers volants

# Étape 3: CRÉER la matrice
Nom: MATRICE_YYYYMMDD_HHMM.md (avec date+heure actuelles)
Contenu: État projet + tâches + plan d'action

# Étape 4: RANGER
Destination: MATRICES/MATRICE_latest/MATRICE_YYYYMMDD_HHMM.md
(remplace la précédente)

# Étape 5: ARCHIVER ancien
Si une matrice existe dans MATRICE_latest/:
→ La déplacer dans MATRICES_old/

# Étape 6: VALIDER
✅ Aucun fichier volant
✅ MATRICE_latest/ a 1 fichier seulement
✅ Tous les rapports dans RAPPORTS/
✅ MATRICES_old/ a max 5 fichiers (et on supprime les autres)
```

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

**Version du Guide**: 2.0 (Restructuré pour organisation MATRICES/)  
**Dernière mise à jour**: 2026-05-06  
**Auteur**: Gabriel (Assistant IA)  
**Dernier nettoyage**: 2026-05-06 - Structure centralisée dans MATRICES/

---

💡 **Note**: Ce guide est vivant et s'auto-applique à chaque lecture!

🚨 **IMPORTANT**: À chaque fois que tu lis ce guide, applique la procédure de nettoyage automatique!

