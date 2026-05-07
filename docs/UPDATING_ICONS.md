# Mettre a jour l'icone de WARP (et la propager aux utilisateurs)

Ce guide explique comment changer l'icone de l'application et s'assurer que la
nouvelle icone se propage **automatiquement** chez tous les utilisateurs lors
de la prochaine mise a jour.

---

## Le probleme

Trois pieges classiques empechent une nouvelle icone de s'afficher chez
l'utilisateur :

1. **Cache d'icones de Windows.** Windows met en cache les icones d'un `.exe`
   par `(chemin, taille, mtime, FileVersion)`. Sans bump de version, Explorer
   peut continuer d'afficher l'ancienne icone meme apres la mise a jour.
2. **Raccourcis figes.** Les raccourcis bureau / barre des taches gardent
   leur miniature jusqu'a ce que le shell soit notifie d'un changement.
3. **Asset PNG rectangulaire.** Si on passe a PyInstaller un PNG non carre
   comme icone (ce qui etait le cas avant), il l'etire et l'icone parait
   deformee dans Explorer.

Le pipeline actuel resout les trois.

---

## Workflow complet (trois commandes)

### 1. Modifier le design de l'icone

Le master se trouve dans `assets/generate_warp_icon.py` (Pillow, pur Python).
Editez la fonction `build_master()` pour changer le design : couleurs du fond,
forme, lettre, lignes de vitesse, etc.

> Tout est genere a partir d'un master 1024x1024 puis downscale en Lanczos
> vers 16/24/32/48/64/128/256.

### 2. Bump la version et rebuild

```powershell
.venv\Scripts\python.exe build_scripts\release.py --bump patch
```

Options :
- `--bump patch|minor|major` : incremente automatiquement la version
- `--version 1.2.3` : version explicite
- `--skip-build` : ne rebuild pas le `.exe` (utile en dev)
- `--skip-installer` : ne build pas l'installateur NSIS

Le pipeline fait, dans l'ordre :

1. Met a jour `app_version` dans `config/config.json`
2. Regenere toutes les icones (`assets/icon.ico`, PNG, etc.)
3. Regenere `assets/version_info.txt` (VERSIONINFO PE)
4. Build le `.exe` avec PyInstaller (icone + VERSIONINFO embarques)
5. Build l'installateur NSIS `WARP-setup-X.Y.Z.exe`
6. Calcule les SHA-256 et regenere `dist/manifest.json`

### 3. Distribuer

Uploadez `dist/WARP-setup-X.Y.Z.exe` et `dist/manifest.json` sur votre
serveur de releases (URL definie dans `config.json` -> `release_server.url`).

C'est tout. Les utilisateurs avec `auto_update_enabled: true` recevront la
mise a jour automatiquement au prochain demarrage (cf. `core/updater.py`).

---

## Pourquoi l'icone se met a jour automatiquement chez l'utilisateur

Cinq mecanismes coordonnes garantissent la propagation :

| Mecanisme | Effet |
|-----------|-------|
| `app_version` bumpee | Change `FileVersion` dans le PE -> Windows invalide son cache d'icones |
| `assets/icon.ico` carre + multi-resolution | Pas de deformation a 16/32/48/256 |
| NSIS `taskkill /IM WARP.exe` | Tue l'ancien processus pour pouvoir overwrite le binaire |
| NSIS `SetOverwrite on` | Force le remplacement du `.exe` existant |
| NSIS `ie4uinit.exe -ClearIconCache` + `SHChangeNotify` | Vide le cache et notifie Explorer -> les raccourcis se rafraichissent |

Cote auto-updater (`core/updater.py`), le flux est :

1. Verification periodique du `manifest.json` distant
2. Si `latest_version > current_version` : telechargement du
   `WARP-setup-X.Y.Z.exe`
3. Verification SHA-256
4. Lancement silencieux : `WARP-setup-X.Y.Z.exe /S /D=...`
5. L'installateur NSIS execute toutes les etapes du tableau ci-dessus

---

## Tester localement avant distribution

```powershell
# Simulation: rebuild + setup, sans toucher la version
.venv\Scripts\python.exe build_scripts\release.py

# Tester l'installation comme un utilisateur final
dist\WARP-setup-X.Y.Z.exe
```

Apres installation, verifier :
- L'icone apparait correctement dans `C:\Program Files\WARP\WARP.exe`
- L'icone du raccourci bureau est la nouvelle
- L'icone de la barre des taches (apres lancement) est la nouvelle

> **Astuce :** si une ancienne icone reste affichee malgre le rafraichissement
> automatique du cache, executer manuellement :
> ```powershell
> ie4uinit.exe -ClearIconCache
> ie4uinit.exe -show
> ```
> Et redemarrer l'Explorer (`taskkill /IM explorer.exe /F & start explorer.exe`).
> En production, c'est tres rare car `SHChangeNotify` resout le probleme.

---

## Cas particulier : modifier l'icone *sans* rebuild

Si vous voulez juste changer l'icone d'un `.exe` existant (par exemple un
ancien build), utilisez le script bas-niveau :

```powershell
.venv\Scripts\python.exe build_scripts\replace_exe_icon.py dist\WARP.exe assets\icon.ico
```

Ce script :
- Parse le PE pour conserver les autres ressources (manifest, etc.)
- Travaille sur une copie temporaire pour eviter les locks Defender
- Preserve l'overlay PyInstaller `--onefile` (les ~34 MB d'archive Python
  collee a la fin du `.exe`)

> Pour une distribution propre, **toujours** preferer le pipeline `release.py`
> qui bumpe aussi la version et regenere l'installateur.

---

## Fichiers concernes

| Fichier | Role |
|---------|------|
| `assets/generate_warp_icon.py` | Source de verite du design (a editer) |
| `assets/icon.ico` | Icone multi-resolution generee (16/24/32/48/64/128 BMP + 256 PNG) |
| `assets/version_info.txt` | VERSIONINFO PE genere depuis `config.json` |
| `assets/generate_version_info.py` | Generateur du VERSIONINFO |
| `WARP.spec` | Spec PyInstaller (reference `icon.ico` + `version_info.txt`) |
| `build_scripts/WARP-installer.nsi` | Installateur NSIS (kill, overwrite, refresh cache) |
| `build_scripts/release.py` | Pipeline de release tout-en-un |
| `build_scripts/replace_exe_icon.py` | Patch bas-niveau d'icone d'un `.exe` existant |
| `config/config.json` | Source de verite de la version (champ `app_version`) |
| `dist/manifest.json` | Consomme par `core/updater.py` cote utilisateur |
