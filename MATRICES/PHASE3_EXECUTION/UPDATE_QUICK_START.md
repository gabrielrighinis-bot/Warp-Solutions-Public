# Quick Start - Mise Ã  Jour Auto WARP en 5 minutes

## Situation Actuelle

âœ… **WARP 1.1.0-PHASE3 est dÃ©ployÃ©**
- ExÃ©cutable: `dist/WARP.exe` (26.42 MB)
- Installer: `dist/WARP-setup-1.1.0.exe` (25.88 MB)
- Config: `config/config.json` (release_server configurÃ© pour local_http)

âŒ **Ã€ Faire:**
- Mettre en place le serveur de releases

---

## 5 Minutes - Setup Local (pour tester)

### Ã‰tape 1: CrÃ©er le Dossier (30 secondes)

```bash
# Windows PowerShell
mkdir C:\releases
cd C:\releases
```

### Ã‰tape 2: Copier les Fichiers (1 minute)

```bash
# Copier depuis dist/
copy "C:\Users\gabri\Desktop\WARP_SW\project_ WARP\dist\WARP-setup-1.1.0.exe" "C:\releases\"
```

### Ã‰tape 3: CrÃ©er manifest.json (1 minute)

CrÃ©er `C:\releases\manifest.json`:

```json
{
  "latest_version": "1.1.0",
  "releases": {
    "1.1.0": {
      "url": "http://localhost:8080/releases/WARP-setup-1.1.0.exe",
      "sha256": "",
      "notes": "WARP 1.1.0 - Phase 3 Initial Release",
      "date": "2026-05-06"
    }
  }
}
```

### Ã‰tape 4: DÃ©marrer le Serveur (1 minute 30 secondes)

```bash
# Depuis C:\releases
python -m http.server 8080

# RÃ©sultat:
# Serving HTTP on 0.0.0.0 port 8080 (http://0.0.0.0:8080/) ...
```

### Ã‰tape 5: Tester dans un autre Terminal (1 minute)

```bash
# Ouvrir un nouveau PowerShell
curl http://localhost:8080/releases/manifest.json

# RÃ©sultat attendu:
# {"latest_version": "1.1.0", "releases": {...}}
```

**âœ… TerminÃ©! Local HTTP est opÃ©rationnel!**

---

## Tester l'Auto-Update Manuellement

Pour forcer un test d'update sans attendre 1 heure:

```python
# Dans Python REPL
from src.core.updater import WARPUpdater

updater = WARPUpdater()
updater.check_for_updates()  # Doit retourner (False, "")

# Changer config.json: "latest_version": "1.1.1" (simul nouvelle version)
# Relancer:
updater = WARPUpdater()
check_result, version = updater.check_for_updates()  # (True, "1.1.1")
```

---

## CrÃ©er une Nouvelle Version pour Tester

### ScÃ©nario: Version 1.1.1 avec UI AmÃ©liorÃ©

1. **Modifier le code:**

```python
# src/frontend/interface.py
# Changer une couleur, ajouter un bouton, etc.
```

2. **Bumper la version:**

```json
// config/config.json
{
  "app_version": "1.1.1",  // WAS: 1.1.0-PHASE3
  ...
}
```

3. **Recompiler:**

```bash
python -m PyInstaller --onefile --name WARP --icon assets/WARP_launcher_icon.png --add-data "src/core:core" --add-data "config:config" src/frontend/interface.py
```

4. **CrÃ©er le setup:**

```bash
cd build_scripts
makensis.exe warp-setup.nsi
```

5. **Copier dans releases:**

```bash
copy dist\WARP-setup-1.1.1.exe C:\releases\
```

6. **Mettre Ã  jour manifest.json:**

```json
{
  "latest_version": "1.1.1",
  "releases": {
    "1.1.1": {
      "url": "http://localhost:8080/releases/WARP-setup-1.1.1.exe",
      "sha256": "",
      "notes": "UI Improvements",
      "date": "2026-05-06"
    },
    "1.1.0": {
      "url": "http://localhost:8080/releases/WARP-setup-1.1.0.exe",
      "sha256": "",
      "notes": "Initial Release",
      "date": "2026-05-06"
    }
  }
}
```

7. **Tester:**

Lancer WARP avec le serveur HTTP local en arriÃ¨re-plan. Dans ~1 heure (ou modifiez `check_update_interval_seconds` Ã  60), une notification d'update apparaÃ®tra.

---

## Migrer vers GitHub (Quand PrÃªt)

### Ã‰tape 1: CrÃ©er le Repository

```bash
# Sur https://github.com/new
# Name: WARP
# Visibility: Public (ou Private)
# Initialize with README
```

### Ã‰tape 2: Pousser le Code

```bash
git remote add github https://github.com/votre-username/WARP.git
git branch -M main
git push -u github main
```

### Ã‰tape 3: CrÃ©er une Release

```bash
# CrÃ©er le tag
git tag v1.1.1
git push github v1.1.1

# Sur GitHub.com:
# - Releases â†’ Create a new release
# - Tag: v1.1.1
# - Title: "Version 1.1.1"
# - Upload: WARP-setup-1.1.1.exe
# - Publish
```

### Ã‰tape 4: Modifier config.json

```json
{
  "release_server": {
    "type": "github",
    "repo": "votre-username/WARP",
    "token": ""
  }
}
```

### Ã‰tape 5: Recompiler et DÃ©ployer

```bash
# Recompiler
python -m PyInstaller ...

# CrÃ©er setup 1.1.2
makensis.exe warp-setup.nsi

# Upload sur GitHub release v1.1.2
# (via GitHub website ou GitHub CLI)
```

**âœ… TerminÃ©! GitHub est maintenant le backend!**

---

## Checklist de DÃ©ploiement

### Avant de DÃ©ployer

- [ ] Tester localement avec Local HTTP
- [ ] Version bumped dans config.json
- [ ] RecompilÃ© WARP.exe
- [ ] Setup crÃ©Ã©
- [ ] manifest.json mis Ã  jour
- [ ] Tests fonctionnels rÃ©ussis

### DÃ©ploiement

- [ ] Copier WARP-setup-X.X.X.exe vers le serveur
- [ ] Copier/mettre Ã  jour manifest.json
- [ ] VÃ©rifier URLs dans manifest.json
- [ ] Tester: `curl https://releases.../manifest.json`

### Post-DÃ©ploiement

- [ ] Monitorer les logs d'update (`~/.local/WARP/update.log`)
- [ ] VÃ©rifier que les utilisateurs reÃ§oivent la notification
- [ ] Collecter les feedbacks

---

## Structure Finale

```
Votre Serveur de Releases:
/releases/
  â”œâ”€â”€ manifest.json           (Version actuelle + historique)
  â”œâ”€â”€ WARP-setup-1.1.1.exe    (DerniÃ¨re version)
  â”œâ”€â”€ WARP-setup-1.1.0.exe    (Versions antÃ©rieures)
  â””â”€â”€ ...

Votre Projet:
/project/
  â”œâ”€â”€ config/
  â”‚   â””â”€â”€ config.json         (release_server configurÃ©)
  â”œâ”€â”€ src/core/
  â”‚   â””â”€â”€ updater.py          (Updater flexible)
  â”œâ”€â”€ dist/
  â”‚   â”œâ”€â”€ WARP.exe            (ExÃ©cutable)
  â”‚   â””â”€â”€ WARP-setup-1.1.0.exe (Installer)
  â””â”€â”€ MATRICES/PHASE3_EXECUTION/
      â”œâ”€â”€ UPDATE_BACKENDS_GUIDE.md
      â”œâ”€â”€ UPDATE_BACKENDS_EXAMPLES.md
      â””â”€â”€ UPDATE_QUICK_START.md (ce fichier)
```

---

## Questions FrÃ©quentes

**Q: OÃ¹ vont les logs d'update?**
A: 
- Windows: `C:\Users\[username]\AppData\Local\WARP\update.log`
- macOS: `~/Library/Application Support/WARP/update.log`
- Linux: `~/.local/share/WARP/update.log`

**Q: Comment forcer une vÃ©rification d'update?**
A: RÃ©duire `check_update_interval_seconds` Ã  60 dans config.json.

**Q: Les donnÃ©es utilisateur sont-elles perdues lors d'une mise Ã  jour?**
A: Non, l'installer NSIS prÃ©serve les dossiers de donnÃ©es dans `%ProgramFiles%\WARP\`.

**Q: Puis-je tester sans affecter les utilisateurs?**
A: Oui, utilisez le Local HTTP Server ou une branche GitHub sÃ©parÃ©e.

**Q: Combien de temps prend une mise Ã  jour?**
A: Typiquement 5-10 minutes (tÃ©lÃ©chargement + installation silencieuse + redÃ©marrage).

---

## Support

Pour des questions ou problÃ¨mes:
1. Consulter `UPDATE_BACKENDS_GUIDE.md` pour la thÃ©orie
2. Consulter `UPDATE_BACKENDS_EXAMPLES.md` pour des exemples
3. VÃ©rifier les logs dans `~/.local/WARP/update.log`
4. Consulter `src/core/updater.py` pour le code

---

**PrÃªt Ã  deployer WARP avec auto-update! ðŸš€**

