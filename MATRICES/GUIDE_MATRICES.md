# ðŸ“‹ Guide des Matrices de Programmation

## Objectif

Les **matrices de programmation** sont des documents de suivi du contexte et de l'Ã©tat du projet. Elles conservent:
- L'historique des dÃ©cisions
- Les tÃ¢ches complÃ©tÃ©es et en cours
- Les dÃ©pendances et prioritÃ©s
- Les points bloquants
- Les validations

Quand tu dis **"lis les matrices"** ou **"consulte la derniÃ¨re matrice"**, je dois:
1. Lire ce guide
2. Lire la matrice la plus rÃ©cente du dossier
3. RÃ©diger une nouvelle matrice basÃ©e sur l'Ã©tat actuel + tÃ¢ches demandÃ©es

---

## Structure d'une Matrice

### Nom du fichier
```
MATRICE_YYYYMMDD_HHMM.md
```

Exemple: `MATRICE_20260505_1805.md`

### En-tÃªte (obligatoire)
```markdown
# Matrice de Programmation - WARP
**Date**: 2026-05-05  
**Heure**: 18:05 UTC+2  
**Version**: 1.0.0  
**Statut Global**: [INITIAL / IN_PROGRESS / REVIEW / COMPLETE]
```

### Sections Ã  inclure

#### 1. Contexte Actuel
RÃ©sumÃ© court de l'Ã©tat du projet:
- Milestones complÃ©tÃ©s
- Ã‰tat des modules clÃ©s
- Blocages connus

#### 2. TÃ¢ches DemandÃ©es
Ce qui a Ã©tÃ© demandÃ© dans cette session:
- [ ] TÃ¢che 1
- [ ] TÃ¢che 2
- [ ] TÃ¢che 3

#### 3. Plan d'Action
Ã‰tapes pour accomplir les tÃ¢ches:
1. Ã‰tape 1
2. Ã‰tape 2
3. Ã‰tape 3

#### 4. Ã‰tat des Modules
Tableau rÃ©capitulatif:
| Module | Statut | ValidÃ© | Notes |
|--------|--------|--------|-------|
| backend | âœ… | OUI | PrÃªt prod |
| frontend | ðŸ”„ | NON | En intÃ©gration |

#### 5. Blocages / Risques
Lister les problÃ¨mes connus:
- ðŸ”´ **Critique**: ...
- ðŸŸ¡ **Important**: ...
- ðŸ”µ **Informatif**: ...

#### 6. Validations EffectuÃ©es
```
âœ… Linter (no errors)
âœ… Tests (12/12 passed)
âœ… Compilation (all OK)
â³ Build (pending)
```

#### 7. Prochaines Ã‰tapes
AprÃ¨s cette session:
- Quoi faire ensuite
- DÃ©pendances externes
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
- RÃ©organisation projet: âœ… COMPLETE
- IntÃ©gration updater: âœ… COMPLETE
- Documentation release: âœ… COMPLETE
- Tests: âœ… 12/12 passing

## TÃ¢ches DemandÃ©es
- [x] CrÃ©er dossier matrices
- [x] Ã‰crire guide matrices
- [ ] CrÃ©er premiÃ¨re matrice

## Plan d'Action
1. CrÃ©er structure dossier
2. Ã‰crire ce guide
3. CrÃ©er exemple

## Blocages
Aucun blocage identifiÃ©.

## Validations
âœ… Tous les tests passent
âœ… Aucune erreur linter

## Prochaines Ã‰tapes
- CrÃ©er matrice v1.0.1 planning
- Configurer Kdrive
- Tester auto-update
```

---

## Quand CrÃ©er une Matrice ?

CrÃ©e une matrice:
- [OK] En fin de session (rÃ©sumer ce qui a Ã©tÃ© fait)
- [OK] Avant de dÃ©marrer gros changement (planifier)
- [OK] Quand statut change (INITIAL â†’ IN_PROGRESS)
- [OK] AprÃ¨s validation (tests, build)
- [OK] Avant release (checklist finale)

**RAPPEL IMPORTANT**: Aucun emoji dans la matrice elle-mÃªme!

---

## Organisation du Dossier

```
MATRICES/                                 # ROOT CHILD - Tout les matrices et rapports
â”œâ”€â”€ GUIDE_MATRICES.md                    # CE FICHIER
â”œâ”€â”€ INDEX.md                             # Index de toutes les matrices
â”œâ”€â”€ LAUNCHER_SUMMARY.md                  # RÃ©sumÃ© launcher
â”‚
â”œâ”€â”€ MATRICE_latest/                      # ðŸ“Œ DOSSIER COURANT
â”‚   â””â”€â”€ MATRICE_20260506_0221.md         # MATRICE ACTIVE UNIQUEMENT
â”‚
â”œâ”€â”€ MATRICES_old/                        # ðŸ“¦ ARCHIVES MATRICES EXÃ‰CUTÃ‰ES
â”‚   â”œâ”€â”€ MATRICE_20260505_1852.md
â”‚   â”œâ”€â”€ MATRICE_20260505_1850.md
â”‚   â”œâ”€â”€ MATRICE_20260505_1831.md
â”‚   â””â”€â”€ ... (max 5 derniÃ¨res conservÃ©es)
â”‚
â”œâ”€â”€ RAPPORTS/                            # ðŸ“‹ RAPPORTS D'EXÃ‰CUTION (tests, validations)
â”‚   â”œâ”€â”€ TEST_REPORT_20260505_1827.md
â”‚   â”œâ”€â”€ COMPLETION_REPORT.md
â”‚   â””â”€â”€ VERIFICATION_CORRECTIONS.md
â”‚
â”œâ”€â”€ RAPPORTS_PHASE/                      # ðŸ“Š RAPPORTS RÃ‰SUMÃ‰ PAR PHASE
â”‚   â”œâ”€â”€ RAPPORT_PHASE1_*.md
â”‚   â”œâ”€â”€ RAPPORT_PHASE2_20260505.md
â”‚   â””â”€â”€ RAPPORT_PHASE3_*.md              (sera crÃ©Ã© aprÃ¨s Phase 3)
â”‚
â””â”€â”€ PHASE3_EXECUTION/                    # ðŸš€ GUIDES OPÃ‰RATIONNELS PHASE 3
    â”œâ”€â”€ START_HERE_JOUR_J1.md            (DÃ©marrage Phase 3)
    â”œâ”€â”€ JOUR_J1_QUICK_START.md           (RÃ©sumÃ© rapide)
    â”œâ”€â”€ CHECKLIST_JOUR_J1.md             (Checklist d'exÃ©cution)
    â”œâ”€â”€ INDEX_JOUR_J1.md                 (Index Phase 3)
    â”œâ”€â”€ LAUNCHER_GUIDE.md                (Guide launcher dÃ©taillÃ©)
    â””â”€â”€ LAUNCHER_README.txt              (Doc launcher - format txt)
```

### âš ï¸ RÃˆGLE DE ZÃ‰RO TOLÃ‰RANCE AUX FICHIERS VOLANTS

**S'applique Ã ** :
- ðŸ“Š **Matrices** (fichiers `MATRICE_*.md`) â†’ MATRICES/MATRICE_latest/ + MATRICES/MATRICES_old/
- ðŸ“‹ **Rapports exÃ©cution** (fichiers `*REPORT*.md`, `*VERIFICATION*.md`) â†’ MATRICES/RAPPORTS/
- ðŸ“Š **Rapports phase** (fichiers `RAPPORT_PHASE*.md`) â†’ MATRICES/RAPPORTS_PHASE/
- ðŸš€ **Guides Phase 3** (fichiers JOUR_J1, LAUNCHER) â†’ MATRICES/PHASE3_EXECUTION/

**Tous les fichiers doivent Ãªtre rangÃ©s dans cette structure. AUCUN fichier matrix/report/guide Ã  la racine ou en dehors de MATRICES/.**

---

## Nomenclature des Sections

Utilise ces tags pour les statuts:

**Module Status**:
- âœ… COMPLETE
- ðŸ”„ IN_PROGRESS
- â³ PENDING
- âŒ FAILED
- ðŸ”µ ON_HOLD

**Blocages**:
- ðŸ”´ CRITIQUE (empÃªche avancer)
- ðŸŸ¡ IMPORTANT (ralentit)
- ðŸ”µ INFO (note)
- ðŸŸ¢ RESOLVED (Ã©tait blocage, rÃ©solu)

**Validations**:
- âœ… PASS
- âŒ FAIL
- â³ PENDING
- âš ï¸ WARNING

---

## ðŸš¨ RÃˆGLE STRICTE : PAS D'EMOJIS DANS LES MATRICES

### â›” INTERDICTION ABSOLUE

**Tu ne dois JAMAIS utiliser d'emojis dans les matrices.**

Les emojis sont UNIQUEMENT autorisÃ©s dans:
- Les commentaires privÃ©s (notes personnelles)
- Les logs interactifs (terminal)
- Les rapports non-techniques

### Pourquoi?

1. **Professionnalisme** : Les matrices sont des documents formels
2. **CompatibilitÃ©** : Les emojis peuvent causer des problÃ¨mes d'encodage
3. **LisibilitÃ©** : Sur certains systÃ¨mes, les emojis s'affichent mal
4. **Archivage** : Les matrices doivent rester stables dans le temps

### Alternative: Utilise les symboles texte

**Au lieu de :**
```
âœ… COMPLETE
ðŸ”´ CRITIQUE
ðŸ“‹ TÃ¢che
```

**Utilise :**
```
[OK] COMPLETE
[CRITICAL] CRITIQUE
[TASK] TÃ¢che
```

---

## Nomenclature des Sections

---

## ðŸš¨ PROCÃ‰DURE DE NETTOYAGE AUTOMATIQUE

**Ã€ CHAQUE FOIS que tu lis ce guide**, tu DOIS:**

### 1ï¸âƒ£ GÃ©nÃ©rer une nouvelle matrice
```
1. CrÃ©er un fichier: MATRICE_YYYYMMDD_HHMM.md
   - YYYY = annÃ©e actuelle (ex: 2026)
   - MM = mois (ex: 05)
   - DD = jour (ex: 06)
   - HH = heure UTC+2 (ex: 15)
   - MM = minutes (ex: 48)
   
   Exemple: MATRICE_20260506_1548.md

2. Ranger IMMÃ‰DIATEMENT dans: MATRICES/MATRICE_latest/
3. Remplacer la prÃ©cÃ©dente matrice dans MATRICE_latest/
4. L'ancienne matrice va automatiquement Ã  MATRICES_old/
```

### 2ï¸âƒ£ Nettoyer MATRICES_old/ (garder les 5 derniÃ¨res)
```
1. Lister tous les fichiers dans MATRICES_old/
2. Trier par date dÃ©croissante (les plus rÃ©centes d'abord)
3. Garder les 5 DERNIÃˆRES matrices seulement
4. Supprimer TOUTES les autres
5. Exemple:
   âœ… MATRICE_20260506_0221.md (plus rÃ©cente)
   âœ… MATRICE_20260505_1852.md
   âœ… MATRICE_20260505_1850.md
   âœ… MATRICE_20260505_1831.md
   âœ… MATRICE_20260505_1805.md
   âŒ Supprimer les autres
```

### 3ï¸âƒ£ Centraliser TOUS les rapports
```
1. Chercher tous les fichiers rapports:
   - TEST_REPORT_*.md â†’ MATRICES/RAPPORTS/
   - COMPLETION_REPORT.md â†’ MATRICES/RAPPORTS/
   - VERIFICATION_*.md â†’ MATRICES/RAPPORTS/
   - RAPPORT_PHASE*.md â†’ MATRICES/RAPPORTS_PHASE/
   
2. Les dÃ©placer TOUS vers le bon dossier
3. NO fichiers rapports en dehors de MATRICES/RAPPORTS/ ou MATRICES/RAPPORTS_PHASE/
```

### 4ï¸âƒ£ VÃ©rifier guides Phase 3
```
âœ… Tous les guides Phase 3 dans MATRICES/PHASE3_EXECUTION/:
   - START_HERE_JOUR_J1.md
   - JOUR_J1_QUICK_START.md
   - CHECKLIST_JOUR_J1.md
   - INDEX_JOUR_J1.md
   - LAUNCHER_GUIDE.md
   - LAUNCHER_README.txt
```

### 5ï¸âƒ£ VÃ©rifier zÃ©ro tolÃ©rance
```
âœ… Aucun fichier MATRICE_*.md Ã  la racine
âœ… Aucun fichier MATRICE_*.md dans docs/ ou ailleurs
âœ… Aucun fichier *REPORT*.md en dehors de MATRICES/RAPPORTS/
âœ… Aucun fichier RAPPORT_PHASE*.md en dehors de MATRICES/RAPPORTS_PHASE/
âœ… Aucun fichier JOUR_J1 en dehors de MATRICES/PHASE3_EXECUTION/
âœ… Aucun fichier LAUNCHER_* en dehors de MATRICES/PHASE3_EXECUTION/
âœ… Aucun fichier volant (orphelin)
```

---

## Nomenclature des Sections

---

## Comment Je Dois Agir (pour l'assistant)

Quand l'utilisateur dit:
> "Lis les matrices"  
> "Consulte la derniÃ¨re matrice"  
> "Regarde les matrices"  

Je dois:
1. Lire `MATRICES/GUIDE_MATRICES.md` (CE GUIDE)
2. ExÃ©cuter la **PROCÃ‰DURE DE NETTOYAGE AUTOMATIQUE** (voir section prÃ©cÃ©dente)
3. Lire la matrice active dans `MATRICES/MATRICE_latest/`
4. Comprendre le contexte passÃ©
5. CrÃ©er une **nouvelle matrice** basÃ©e sur:
   - L'Ã©tat de la matrice actuelle
   - Les nouvelles tÃ¢ches demandÃ©es
   - Les validations effectuÃ©es
6. Ranger dans `MATRICES/MATRICE_latest/` avec timestamp actuel (date + heure UTC+2)
7. VÃ©rifier la procÃ©dure nettoyage (5 derniÃ¨res dans MATRICES_old/, rapports dans RAPPORTS/)

---

## ProcÃ©dure Exacte: CrÃ©er et Ranger une Matrice

```markdown
# Ã‰tape 1: LIRE ce guide
Fichier: MATRICES/GUIDE_MATRICES.md

# Ã‰tape 2: NETTOYER
- VÃ©rifier MATRICES_old/ (max 5)
- VÃ©rifier MATRICES/RAPPORTS/ (tous les rapports)
- Supprimer fichiers volants

# Ã‰tape 3: CRÃ‰ER la matrice
Nom: MATRICE_YYYYMMDD_HHMM.md (avec date+heure actuelles)
Contenu: Ã‰tat projet + tÃ¢ches + plan d'action

# Ã‰tape 4: RANGER
Destination: MATRICES/MATRICE_latest/MATRICE_YYYYMMDD_HHMM.md
(remplace la prÃ©cÃ©dente)

# Ã‰tape 5: ARCHIVER ancien
Si une matrice existe dans MATRICE_latest/:
â†’ La dÃ©placer dans MATRICES_old/

# Ã‰tape 6: VALIDER
âœ… Aucun fichier volant
âœ… MATRICE_latest/ a 1 fichier seulement
âœ… Tous les rapports dans RAPPORTS/
âœ… MATRICES_old/ a max 5 fichiers (et on supprime les autres)
```

---

## Avantages

- ðŸ“ **ContinuitÃ©**: Pas de perte de contexte entre sessions
- ðŸŽ¯ **TracabilitÃ©**: Historique complet des dÃ©cisions
- âœ… **Validation**: Ã‰tat des tests/build Ã  chaque Ã©tape
- ðŸ—‚ï¸ **Organisation**: Tout centralisÃ© au mÃªme endroit
- ðŸš€ **Release-ready**: Checklist avant dÃ©ploiement

---

## Exemples de Noms

```
MATRICE_20260505_1805.md  # 2026-05-05 Ã  18:05
MATRICE_20260506_0900.md  # 2026-05-06 Ã  09:00
MATRICE_20260506_1430.md  # 2026-05-06 Ã  14:30 (aprÃ¨s midi)
```

---

## Format ISO 8601 (rÃ©fÃ©rence)

- **Date**: YYYYMMDD (ex: 20260505)
- **Heure**: HHMM (ex: 1805 = 18:05)
- **Exemple complet**: 20260505_1805 = 2026-05-05 Ã  18h05

---

## Conseils

1. **Sois concis**: Les matrices ne sont pas des romans
2. **Utilise les tableaux**: Plus lisible que du texte
3. **Utilise les emojis**: Aidez pour scanner rapidement
4. **Inclus des checksums**: OK/FAIL/PENDING pour rapiditÃ©
5. **Relie au code**: Cite les fichiers/PR concernÃ©s

---

## Format Suggested pour Checklist

```
## Ã‰tat des TÃ¢ches

### Backend
- [x] API /api/config
- [x] API /api/analytics  
- [ ] Logging amÃ©liorÃ©
- [x] CORS restreint

### Frontend
- [x] IntÃ©gration updater
- [x] IntÃ©gration analytics
- [ ] Dark mode 2.0
```

---

**Version du Guide**: 2.0 (RestructurÃ© pour organisation MATRICES/)  
**DerniÃ¨re mise Ã  jour**: 2026-05-06  
**Auteur**: Gabriel (Assistant IA)  
**Dernier nettoyage**: 2026-05-06 - Structure centralisÃ©e dans MATRICES/

---

ðŸ’¡ **Note**: Ce guide est vivant et s'auto-applique Ã  chaque lecture!

ðŸš¨ **IMPORTANT**: Ã€ chaque fois que tu lis ce guide, applique la procÃ©dure de nettoyage automatique!

