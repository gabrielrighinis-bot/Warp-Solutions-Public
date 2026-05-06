# Quick Start - Mise à Jour Auto WARP en 5 minutes

## Situation Actuelle

✅ **WARP 1.1.0-PHASE3 est déployé**
- Exécutable: `dist/WARP.exe` (26.42 MB)
- Installer: `dist/WARP-setup-1.1.0.exe` (25.88 MB)
- Config: `config/config.json` (release_server configuré pour local_http)

❌ **À Faire:**
- Mettre en place le serveur de releases

---

## 5 Minutes - Setup Local (pour tester)

### Étape 1: Créer le Dossier (30 secondes)

```bash
# Windows PowerShell
mkdir C:\releases
cd C:\releases
```

### Étape 2: Copier les Fichiers (1 minute)

```bash
# Copier depuis dist/
copy "C:\Users\gabri\Desktop\WARP_SW\project_ WARP\dist\WARP-setup-1.1.0.exe" "C:\releases\"
```

### Étape 3: Créer manifest.json (1 minute)

Créer `C:\releases\manifest.json`:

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

### Étape 4: Démarrer le Serveur (1 minute 30 secondes)

```bash
# Depuis C:\releases
python -m http.server 8080

# Résultat:
# Serving HTTP on 0.0.0.0 port 8080 (http://0.0.0.0:8080/) ...
```

### Étape 5: Tester dans un autre Terminal (1 minute)

```bash
# Ouvrir un nouveau PowerShell
curl http://localhost:8080/releases/manifest.json

# Résultat attendu:
# {"latest_version": "1.1.0", "releases": {...}}
```

**✅ Terminé! Local HTTP est opérationnel!**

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

## Créer une Nouvelle Version pour Tester

### Scénario: Version 1.1.1 avec UI Amélioré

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

4. **Créer le setup:**

```bash
cd build_scripts
makensis.exe warp-setup.nsi
```

5. **Copier dans releases:**

```bash
copy dist\WARP-setup-1.1.1.exe C:\releases\
```

6. **Mettre à jour manifest.json:**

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

Lancer WARP avec le serveur HTTP local en arrière-plan. Dans ~1 heure (ou modifiez `check_update_interval_seconds` à 60), une notification d'update apparaîtra.

---

## Migrer vers GitHub (Quand Prêt)

### Étape 1: Créer le Repository

```bash
# Sur https://github.com/new
# Name: WARP
# Visibility: Public (ou Private)
# Initialize with README
```

### Étape 2: Pousser le Code

```bash
git remote add github https://github.com/votre-username/WARP.git
git branch -M main
git push -u github main
```

### Étape 3: Créer une Release

```bash
# Créer le tag
git tag v1.1.1
git push github v1.1.1

# Sur GitHub.com:
# - Releases → Create a new release
# - Tag: v1.1.1
# - Title: "Version 1.1.1"
# - Upload: WARP-setup-1.1.1.exe
# - Publish
```

### Étape 4: Modifier config.json

```json
{
  "release_server": {
    "type": "github",
    "repo": "votre-username/WARP",
    "token": ""
  }
}
```

### Étape 5: Recompiler et Déployer

```bash
# Recompiler
python -m PyInstaller ...

# Créer setup 1.1.2
makensis.exe warp-setup.nsi

# Upload sur GitHub release v1.1.2
# (via GitHub website ou GitHub CLI)
```

**✅ Terminé! GitHub est maintenant le backend!**

---

## Checklist de Déploiement

### Avant de Déployer

- [ ] Tester localement avec Local HTTP
- [ ] Version bumped dans config.json
- [ ] Recompilé WARP.exe
- [ ] Setup créé
- [ ] manifest.json mis à jour
- [ ] Tests fonctionnels réussis

### Déploiement

- [ ] Copier WARP-setup-X.X.X.exe vers le serveur
- [ ] Copier/mettre à jour manifest.json
- [ ] Vérifier URLs dans manifest.json
- [ ] Tester: `curl https://releases.../manifest.json`

### Post-Déploiement

- [ ] Monitorer les logs d'update (`~/.local/WARP/update.log`)
- [ ] Vérifier que les utilisateurs reçoivent la notification
- [ ] Collecter les feedbacks

---

## Structure Finale

```
Votre Serveur de Releases:
/releases/
  ├── manifest.json           (Version actuelle + historique)
  ├── WARP-setup-1.1.1.exe    (Dernière version)
  ├── WARP-setup-1.1.0.exe    (Versions antérieures)
  └── ...

Votre Projet:
/project/
  ├── config/
  │   └── config.json         (release_server configuré)
  ├── src/core/
  │   └── updater.py          (Updater flexible)
  ├── dist/
  │   ├── WARP.exe            (Exécutable)
  │   └── WARP-setup-1.1.0.exe (Installer)
  └── MATRICES/PHASE3_EXECUTION/
      ├── UPDATE_BACKENDS_GUIDE.md
      ├── UPDATE_BACKENDS_EXAMPLES.md
      └── UPDATE_QUICK_START.md (ce fichier)
```

---

## Questions Fréquentes

**Q: Où vont les logs d'update?**
A: 
- Windows: `C:\Users\[username]\AppData\Local\WARP\update.log`
- macOS: `~/Library/Application Support/WARP/update.log`
- Linux: `~/.local/share/WARP/update.log`

**Q: Comment forcer une vérification d'update?**
A: Réduire `check_update_interval_seconds` à 60 dans config.json.

**Q: Les données utilisateur sont-elles perdues lors d'une mise à jour?**
A: Non, l'installer NSIS préserve les dossiers de données dans `%ProgramFiles%\WARP\`.

**Q: Puis-je tester sans affecter les utilisateurs?**
A: Oui, utilisez le Local HTTP Server ou une branche GitHub séparée.

**Q: Combien de temps prend une mise à jour?**
A: Typiquement 5-10 minutes (téléchargement + installation silencieuse + redémarrage).

---

## Support

Pour des questions ou problèmes:
1. Consulter `UPDATE_BACKENDS_GUIDE.md` pour la théorie
2. Consulter `UPDATE_BACKENDS_EXAMPLES.md` pour des exemples
3. Vérifier les logs dans `~/.local/WARP/update.log`
4. Consulter `src/core/updater.py` pour le code

---

**Prêt à deployer WARP avec auto-update! 🚀**

