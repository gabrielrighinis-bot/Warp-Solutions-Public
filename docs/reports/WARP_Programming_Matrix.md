# 🚀 WARP (I Am Speed) - Programming Matrix
## Application IA d'automatisation avec distribution professionnelle

---

## 📋 CONTEXTE DU PROJET

### Vue d'ensemble
- **Nom de l'app** : WARP (I Am Speed)
- **Type** : Application de bureau Windows + macOS
- **Fonction** : Automatisation de tâches via IA
- **Architecture** : Client-Server (Python)
  - **Serveur** : `serveur.py` (écoute sur 0.0.0.0:5000)
  - **Client** : `interface.py` (PyQt5/PySimpleGUI)
- **Distribution** : Installateurs professionnels + auto-updates
- **Hébergement releases** : Kdrive (URL publique HTTP)

### Tech Stack
- **Python** : 3.10+
- **Empaquetage** : PyInstaller
- **Installation Windows** : NSIS
- **Installation macOS** : create-dmg
- **Auto-update** : Système maison (check version + download + restart)
- **Storage de releases** : Kdrive (dossier partagé HTTP)

---

## 🎯 OBJECTIVES & DELIVERABLES

### Phase 1 : Icône & Assets (PRIORITÉ 1)
**Créer une icône professionnelle "I Am Speed"**
- [ ] Icône PNG 512x512 px (transparence RGBA)
- [ ] Variantes : 256x256, 128x128, 64x64, 32x32
- [ ] Format Windows `.ico` (multi-résolutions)
- [ ] Format macOS `@2x.png` (Retina support)
- [ ] Fichier SVG pour éditions futures

**Style proposé** : Minimaliste tech avec accent de vitesse
- Fond : dégradé bleu (#0066FF) → cyan (#00D9FF)
- Symbole : Lightning bolt blanc ou chevron de vitesse
- Typo : "WARP" moderne, sans-serif, blanc/clair
- Feeling : dynamique, confiant, tech-forward

---

## 📦 FILES À CRÉER

### **1. SYSTÈME D'ICONE**

#### `assets/generate_icon.py`
```
PURPOSE: Générer icones PNG depuis SVG + créer fichier .ico Windows
INPUTS: icon.svg (base vector)
OUTPUTS:
  - icon.png (512x512)
  - icon_256.png, icon_128.png, icon_64.png, icon_32.png
  - icon.ico (Windows multi-res)
  - icon@2x.png (macOS)
DEPENDENCIES: Pillow, cairosvg (ou librsvg)
LOGIC:
  1. Load SVG
  2. Render à différentes résolutions
  3. Save PNG files
  4. Create .ico from PNGs
```

#### `assets/icon.svg`
```
PURPOSE: Source vector de l'icône (éditable)
STYLE: Minimaliste tech, couleurs vitesse
EXPORT: Utilisé par generate_icon.py
```

---

### **2. APPLICATION CLIENT (WINDOWS + macOS)**

#### `interface.py` (MODIFIÉ)
```
PURPOSE: Interface graphique client + auto-update logic
MODIFICATIONS REQUISES:
  1. Charger config.json embarquée (IP serveur + version)
  2. À chaque démarrage:
     - Check si nouvelle version sur Kdrive
     - Si version > LOCAL_VERSION:
       * Télécharge installer
       * Relance installer
       * Auto-restart app
  3. Bouton "About" affiche: version, IP serveur, dernière update
  4. Mode offline graceful (continue avec version locale)
  5. Log auto-updates dans: %APPDATA%/WARP/update.log (Windows)
                            ~/Library/Application Support/WARP/update.log (macOS)

ENDPOINTS APPELÉS:
  - GET http://{SERVER_IP}:5000/api/config → {"version": "1.0.0", "server_ip": "..."}
  - GET http://{KDRIVE_URL}/versions.json → {"latest": "1.0.1", "..."}

DEPENDENCIES: requests, PyQt5 ou PySimpleGUI
```

#### `config.json` (EMBARQUÉ DANS EXE)
```json
{
  "app_name": "WARP",
  "app_version": "1.0.0",
  "display_name": "WARP - I Am Speed",
  "description": "IA-powered task automation",
  "server_ip": "192.168.x.x",
  "server_port": 5000,
  "kdrive_releases_url": "https://kdrive.example.com/WARP-releases",
  "check_update_interval_seconds": 3600,
  "auto_update_enabled": true,
  "log_analytics": true,
  "author": "Jesus"
}
```

---

### **3. SERVEUR (MODIFIÉ)**

#### `serveur.py` (MODIFIÉ)
```
PURPOSE: Serveur IA d'automatisation + config endpoint
MODIFICATIONS:
  1. Écouter sur 0.0.0.0:5000 (toutes interfaces)
  2. Ajouter endpoint: GET /api/config
     RESPONSE: {
       "version": "{VERSION_ACTUELLE}",
       "server_ip": "{IP_LOCALE}",
       "server_name": "WARP Server",
       "last_updated": "2025-05-04T10:30:00Z"
     }
  3. Ajouter endpoint: POST /api/analytics (optionnel)
     Reçoit: {timestamp, event_type, app_version, user_id}
     Store: dans logs
  4. Logging: tous les événements dans {APP_DATA}/WARP/server.log

PORT: 5000
STARTUP: Affiche "Server running on 0.0.0.0:5000"
```

---

### **4. BUILD & DISTRIBUTION**

#### `build_scripts/build-windows.py`
```
PURPOSE: Créer installateur Windows (.exe) via NSIS
INPUTS:
  - interface.py (compiled via PyInstaller)
  - config.json
  - assets/icon.ico
  - WARP-installer.nsi (script NSIS)

OUTPUTS:
  - dist/WARP-setup-1.0.0.exe (installateur)

STEPS:
  1. Extract version depuis config.json
  2. PyInstaller:
     --onefile \
     --windowed \
     --icon=assets/icon.ico \
     --add-data="config.json:." \
     --name=WARP \
     interface.py
  3. Créer dossier build/
  4. Exécuter NSIS compiler:
     makensis /V4 /DVERSION=1.0.0 WARP-installer.nsi
  5. Output: dist/WARP-setup-1.0.0.exe

NSIS FEATURES:
  - Installation dans Program Files\WARP\
  - Desktop shortcut + Start Menu entry
  - Add/Remove Programs entry
  - Auto-uninstall clean
  - License screen
```

#### `build_scripts/WARP-installer.nsi`
```
PURPOSE: Script NSIS pour créer installateur Windows
FEATURES:
  - Welcome screen
  - License agreement
  - Installation path selection (default: Program Files\WARP)
  - Desktop shortcut création
  - Start Menu folder création
  - Add to "Programs and Features"
  - Uninstaller
  - Registry entries

VARIABLES:
  - !define VERSION "1.0.0" (injecté par build-windows.py)
  - !define ICON "...\assets\icon.ico"
  - !define LICENSE "LICENSE.txt"

POST-INSTALL:
  - Créer shortcut desktop
  - Créer Start Menu shortcuts
  - Log installation dans registry
```

#### `build_scripts/build-macos.py`
```
PURPOSE: Créer DMG (image disque) macOS
INPUTS:
  - interface.py (compiled via PyInstaller)
  - config.json
  - assets/icon.icns (macOS icon format)
  - assets/background.png (DMG background)

OUTPUTS:
  - dist/WARP-1.0.0.dmg (image disque)

STEPS:
  1. Extract version
  2. PyInstaller:
     --onefile \
     --windowed \
     --icon=assets/icon.icns \
     --add-data="config.json:." \
     --name=WARP \
     interface.py
  3. Créer App Bundle avec metadata (Info.plist)
  4. npm install -g create-dmg (ou script Python alternative)
  5. create-dmg dist/WARP.app
  6. Output: dist/WARP-1.0.0.dmg

macOS SPECIFICS:
  - Code signing (optionnel mais recommandé pour Big Sur+)
  - Gatekeeper bypass instructions dans README
  - App folder -> Applications shortcut dans DMG
```

#### `build_scripts/build-all.py`
```
PURPOSE: Master build script - crée Windows + macOS
WORKFLOW:
  1. Validation: check config.json, icon files, code
  2. Clean: rm -rf dist/ build/
  3. Bump version (optionnel)
  4. Windows: exec build-windows.py
  5. macOS: exec build-macos.py (si sur macOS, sinon skip)
  6. Checksum: générer SHA256 pour chaque installer
  7. Create manifest: dist/manifest.json {version, files, checksums}
  8. Output summary: installer paths + sizes

MANIFEST EXAMPLE:
{
  "version": "1.0.0",
  "release_date": "2025-05-04T15:30:00Z",
  "files": {
    "windows": {
      "name": "WARP-setup-1.0.0.exe",
      "size_mb": 85,
      "sha256": "abc123..."
    },
    "macos": {
      "name": "WARP-1.0.0.dmg",
      "size_mb": 120,
      "sha256": "def456..."
    }
  }
}
```

---

### **5. AUTO-UPDATE SYSTEM**

#### `updater.py`
```
PURPOSE: Système auto-update intégré dans app client
LOGIC:
  1. À chaque démarrage (ou tous les N secondes):
     - Fetch http://{KDRIVE_URL}/versions.json
     - Compare remote_version vs LOCAL_VERSION
  
  2. Si remote > local:
     - Télécharge installer (Windows .exe ou macOS .dmg)
     - Verify checksum (SHA256)
     - Affiche notification optionnelle: "New version available. Installing..."
     - Lance installer silencieusement (background)
     - Attend completion
     - Relance app
  
  3. Error handling:
     - Timeout: continue avec version locale
     - Checksum fail: refuse install, log error
     - Offline: skip check, continue app

ENDPOINTS:
  - GET https://kdrive.example.com/WARP-releases/versions.json
  - GET https://kdrive.example.com/WARP-releases/WARP-setup-{VERSION}.exe (Windows)
  - GET https://kdrive.example.com/WARP-releases/WARP-{VERSION}.dmg (macOS)

LOGGING:
  - Windows: %APPDATA%\WARP\update.log
  - macOS: ~/Library/Application Support/WARP/update.log
  - Format: [TIMESTAMP] [LEVEL] message

LOG EXAMPLE:
  [2025-05-04 10:30:15] INFO Checking for updates...
  [2025-05-04 10:30:16] INFO Remote version: 1.0.1
  [2025-05-04 10:30:16] INFO Local version: 1.0.0
  [2025-05-04 10:30:16] INFO Downloading WARP-setup-1.0.1.exe...
  [2025-05-04 10:30:45] INFO Download complete. Checksum verified.
  [2025-05-04 10:30:45] INFO Running installer...
  [2025-05-04 10:31:00] INFO Installation complete. Restarting app.
```

#### `versions.json` (HÉBERGÉ SUR KDRIVE)
```json
{
  "latest": "1.0.1",
  "current": "1.0.0",
  "releases": {
    "1.0.1": {
      "release_date": "2025-05-04T15:00:00Z",
      "changelog": "Bug fixes, performance improvements",
      "windows": {
        "filename": "WARP-setup-1.0.1.exe",
        "size_mb": 86,
        "sha256": "abc123def456..."
      },
      "macos": {
        "filename": "WARP-1.0.1.dmg",
        "size_mb": 122,
        "sha256": "xyz789abc..."
      }
    },
    "1.0.0": {
      "release_date": "2025-05-01T10:00:00Z",
      "changelog": "Initial release",
      "windows": { ... },
      "macos": { ... }
    }
  }
}
```

---

### **6. ANALYTICS & LOGGING**

#### `analytics.py`
```
PURPOSE: Tracking usage + auto-updates
EVENTS TRACKED:
  - app_start: {timestamp, version, os, platform}
  - app_close: {timestamp, session_duration}
  - update_available: {old_version, new_version, accepted}
  - update_started: {version, timestamp}
  - update_completed: {version, timestamp, success}
  - feature_used: {feature_name, timestamp}
  - error: {error_type, message, version}

STORAGE:
  - Local: Windows: %APPDATA%\WARP\analytics.log
           macOS: ~/Library/Application Support/WARP/analytics.log
  - Format: JSON lines (1 event per line)

OPTIONAL - Server sync:
  POST /api/analytics {event_json}
  - Envoie events au serveur (batch mode)
  - Server stocke dans DB/file
  - Permet stats d'usage anonymes

LOG EXAMPLE:
{"timestamp": "2025-05-04T10:30:15Z", "event": "app_start", "version": "1.0.0", "os": "Windows", "platform": "win32"}
{"timestamp": "2025-05-04T10:30:16Z", "event": "update_available", "old": "1.0.0", "new": "1.0.1", "accepted": true}
```

---

### **7. DOCUMENTATION & DISTRIBUTION**

#### `README.md`
```
PURPOSE: Documentation utilisateur
SECTIONS:
  - What is WARP?
  - System requirements (Windows 10+, macOS 10.14+)
  - Installation Windows (step-by-step avec screenshots)
  - Installation macOS (step-by-step + Gatekeeper notes)
  - First run
  - Features
  - Troubleshooting
  - Auto-update info
  - Contact/Support
```

#### `RELEASE_NOTES.md`
```
PURPOSE: Changelog pour chaque version
FORMAT:
  # WARP 1.0.0 (2025-05-01)
  ## Features
  - Initial release
  ## Bug fixes
  - ...
  ## Known issues
  - ...
```

#### `DEPLOYMENT.md`
```
PURPOSE: Guide pour publier une nouvelle version
STEPS:
  1. Modifier version dans config.json (ex: 1.0.0 → 1.0.1)
  2. Modifier RELEASE_NOTES.md
  3. Commit + tag: git tag v1.0.1
  4. Exécuter: python build_scripts/build-all.py
  5. Upload files à Kdrive:
     - WARP-setup-1.0.1.exe
     - WARP-1.0.1.dmg
     - manifest.json
  6. Update versions.json sur Kdrive
  7. Test: run app, vérifie auto-update
```

#### `publish-release.py`
```
PURPOSE: Automatiser upload vers Kdrive
INPUTS:
  - dist/ folder (contient .exe + .dmg)
  - versions.json (local)
  - Credentials Kdrive

LOGIC:
  1. Authenticate Kdrive
  2. Upload .exe et .dmg
  3. Upload/update versions.json
  4. Verify uploaded (checksum)
  5. Output: "Release 1.0.1 published!"

OPTIONAL: Intégration GitHub Actions pour auto-publish
```

---

## 🔧 STRUCTURE DE DOSSIERS FINALE

```
projet-WARP/
├── config.json                 # Config app (IP serveur, version, etc.)
├── serveur.py                  # Serveur Python (modifié)
├── interface.py                # Client UI (modifié + updater intégré)
├── analytics.py                # Système d'analytics
├── updater.py                  # Auto-update logic
│
├── assets/
│   ├── icon.svg               # Source vector (éditable)
│   ├── icon.png               # 512x512
│   ├── icon_256.png
│   ├── icon_128.png
│   ├── icon_64.png
│   ├── icon_32.png
│   ├── icon.ico               # Windows multi-res
│   ├── icon.icns              # macOS
│   ├── icon@2x.png            # Retina
│   └── background.png         # DMG background
│
├── build_scripts/
│   ├── build-windows.py       # Build Windows installer
│   ├── build-macos.py         # Build macOS DMG
│   ├── build-all.py           # Master build
│   ├── WARP-installer.nsi      # NSIS script Windows
│   ├── generate_icon.py       # Crée icons depuis SVG
│   └── publish-release.py     # Upload vers Kdrive
│
├── docs/
│   ├── README.md              # User guide
│   ├── DEPLOYMENT.md          # Release guide
│   ├── RELEASE_NOTES.md       # Changelog
│   └── TECHNICAL.md           # Architecture doc
│
├── tests/
│   ├── test_updater.py        # Test auto-update
│   ├── test_analytics.py      # Test logging
│   └── test_config.py         # Test config loading
│
└── dist/                       # Outputs (generated)
    ├── WARP-setup-1.0.0.exe
    ├── WARP-1.0.0.dmg
    ├── manifest.json
    └── versions.json
```

---

## 🚀 WORKFLOW DE DÉVELOPPEMENT

### **Step 1: Icône & Assets** ⭐
1. Créer `icon.svg` (minimaliste tech, I Am Speed theme)
2. Générer PNGs + .ico + .icns via `generate_icon.py`

### **Step 2: Modifier Application Existante**
1. Update `serveur.py` : endpoint `/api/config`
2. Update `interface.py` : intégrer updater
3. Créer `analytics.py` : logging d'events
4. Créer `updater.py` : logic auto-update

### **Step 3: Build Scripts**
1. Créer `build-windows.py` + `WARP-installer.nsi`
2. Créer `build-macos.py` + config DMG
3. Créer `build-all.py` : orchestration
4. Test local build

### **Step 4: Release Infrastructure**
1. Créer `versions.json` template
2. Créer `publish-release.py` : Kdrive upload
3. Créer `DEPLOYMENT.md` : guide release

### **Step 5: Testing & QA**
1. Build .exe + .dmg
2. Test install + desktop shortcut
3. Test auto-update flow
4. Test offline mode
5. Verify analytics logging

### **Step 6: First Release**
1. Upload à Kdrive
2. Share download link
3. Monitor logs + analytics

---

## 📊 CHECKLIST COMPLÈTE

### Phase 1: Assets
- [ ] Icône SVG créée et approuvée
- [ ] PNGs générées (512, 256, 128, 64, 32)
- [ ] .ico Windows créé
- [ ] .icns macOS créé
- [ ] @2x Retina créé

### Phase 2: Code Client
- [ ] config.json template créé
- [ ] interface.py modifiée (updater intégré)
- [ ] analytics.py créé
- [ ] updater.py créé
- [ ] Logging implémenté

### Phase 3: Code Serveur
- [ ] serveur.py modifié (/api/config endpoint)
- [ ] serveur.py écoute 0.0.0.0:5000
- [ ] Analytics endpoint (optionnel)

### Phase 4: Build Scripts
- [ ] build-windows.py créé
- [ ] WARP-installer.nsi créé
- [ ] build-macos.py créé
- [ ] build-all.py créé
- [ ] generate_icon.py créé

### Phase 5: Release
- [ ] versions.json créé + hébergé Kdrive
- [ ] publish-release.py créé
- [ ] DEPLOYMENT.md écrit
- [ ] README.md écrit

### Phase 6: Testing
- [ ] Build local réussi (Windows)
- [ ] Build local réussi (macOS)
- [ ] Installer exécutable
- [ ] Desktop shortcuts fonctionnent
- [ ] Auto-update détecte nouvelle version
- [ ] Auto-update télécharge + installe + redémarre
- [ ] Offline mode fonctionne
- [ ] Analytics logs créés

---

## 🎯 PRIORITÉS SÉQUENTIELLES

### URGENT (Commencer par ici)
1. **Icône & Assets** → design + génération
2. **Config.json** → valeurs à hardcoder
3. **updater.py** → logic auto-update
4. **build-windows.py** → créer premier .exe

### IMPORTANT (Après)
5. **build-macos.py** → créer .dmg
6. **Serveur endpoint** → /api/config
7. **Analytics.py** → logging events

### NICE-TO-HAVE (Optionnel v1.0)
8. **Gestion avancée versions**
9. **Dashboard web analytics**
10. **Signature code (codesign)**

---

## 💡 NOTES IMPORTANTES

1. **IP Serveur Dynamique ?**
   - Ton IP peut changer à chaque redémarrage routeur
   - Solution 1: Dur-coder IP dans config.json (simplest)
   - Solution 2: Impl mDNS (bonjour) auto-discovery
   - Solution 3: Cloud proxy (plus tard)
   - **POUR V1.0**: Garde IP statique ou change manuellement config.json

2. **Kdrive Shared Folder**
   - Doit être accessible via URL publique (HTTP/HTTPS)
   - Updater télécharge desde internet
   - Si Kdrive nécessite auth → implémenter dans updater.py

3. **Auto-update Background**
   - Télécharge en arrière-plan
   - Lance installer silencieusement (--quiet flag)
   - App se relance automatiquement après
   - User voit mini-notification optionnelle

4. **Versioning**
   - Utiliser SemVer: MAJOR.MINOR.PATCH (1.0.0, 1.0.1, 1.1.0)
   - Version dans config.json = source of truth
   - Version dans versions.json = releases disponibles

5. **Gatekeeper macOS**
   - Première install: user doit "Allow" app (Système Preferences)
   - Code signing (optionnel mais recommandé)
   - Instructions dans README

6. **Logging & Persistence**
   - Créer automatiquement: %APPDATA%\WARP\ (Windows)
   - Créer automatiquement: ~/Library/Application Support/WARP/ (macOS)
   - Logs ne pas trop volumineux (rotation recommandée)

---

## 📞 SUPPORT & QUESTIONS

Si durant la dev tu as des questions spécifiques:
1. Architecture: check TECHNICAL.md
2. Build issues: check build logs
3. Update bugs: check update.log
4. macOS problems: check README macOS section

---

**DOCUMENT CREATED**: 2025-05-04
**PROJECT**: WARP (I Am Speed)
**STATUS**: Ready for development
**NEXT STEP**: Start with Phase 1 (Icône & Assets)

