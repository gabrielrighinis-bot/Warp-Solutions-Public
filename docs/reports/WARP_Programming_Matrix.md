# ðŸš€ WARP (I Am Speed) - Programming Matrix
## Application IA d'automatisation avec distribution professionnelle

---

## ðŸ“‹ CONTEXTE DU PROJET

### Vue d'ensemble
- **Nom de l'app** : WARP (I Am Speed)
- **Type** : Application de bureau Windows + macOS
- **Fonction** : Automatisation de tÃ¢ches via IA
- **Architecture** : Client-Server (Python)
  - **Serveur** : `serveur.py` (Ã©coute sur 0.0.0.0:5000)
  - **Client** : `interface.py` (PyQt5/PySimpleGUI)
- **Distribution** : Installateurs professionnels + auto-updates
- **HÃ©bergement releases** : Kdrive (URL publique HTTP)

### Tech Stack
- **Python** : 3.10+
- **Empaquetage** : PyInstaller
- **Installation Windows** : NSIS
- **Installation macOS** : create-dmg
- **Auto-update** : SystÃ¨me maison (check version + download + restart)
- **Storage de releases** : Kdrive (dossier partagÃ© HTTP)

---

## ðŸŽ¯ OBJECTIVES & DELIVERABLES

### Phase 1 : IcÃ´ne & Assets (PRIORITÃ‰ 1)
**CrÃ©er une icÃ´ne professionnelle "I Am Speed"**
- [ ] IcÃ´ne PNG 512x512 px (transparence RGBA)
- [ ] Variantes : 256x256, 128x128, 64x64, 32x32
- [ ] Format Windows `.ico` (multi-rÃ©solutions)
- [ ] Format macOS `@2x.png` (Retina support)
- [ ] Fichier SVG pour Ã©ditions futures

**Style proposÃ©** : Minimaliste tech avec accent de vitesse
- Fond : dÃ©gradÃ© bleu (#0066FF) â†’ cyan (#00D9FF)
- Symbole : Lightning bolt blanc ou chevron de vitesse
- Typo : "WARP" moderne, sans-serif, blanc/clair
- Feeling : dynamique, confiant, tech-forward

---

## ðŸ“¦ FILES Ã€ CRÃ‰ER

### **1. SYSTÃˆME D'ICONE**

#### `assets/generate_icon.py`
```
PURPOSE: GÃ©nÃ©rer icones PNG depuis SVG + crÃ©er fichier .ico Windows
INPUTS: icon.svg (base vector)
OUTPUTS:
  - icon.png (512x512)
  - icon_256.png, icon_128.png, icon_64.png, icon_32.png
  - icon.ico (Windows multi-res)
  - icon@2x.png (macOS)
DEPENDENCIES: Pillow, cairosvg (ou librsvg)
LOGIC:
  1. Load SVG
  2. Render Ã  diffÃ©rentes rÃ©solutions
  3. Save PNG files
  4. Create .ico from PNGs
```

#### `assets/icon.svg`
```
PURPOSE: Source vector de l'icÃ´ne (Ã©ditable)
STYLE: Minimaliste tech, couleurs vitesse
EXPORT: UtilisÃ© par generate_icon.py
```

---

### **2. APPLICATION CLIENT (WINDOWS + macOS)**

#### `interface.py` (MODIFIÃ‰)
```
PURPOSE: Interface graphique client + auto-update logic
MODIFICATIONS REQUISES:
  1. Charger config.json embarquÃ©e (IP serveur + version)
  2. Ã€ chaque dÃ©marrage:
     - Check si nouvelle version sur Kdrive
     - Si version > LOCAL_VERSION:
       * TÃ©lÃ©charge installer
       * Relance installer
       * Auto-restart app
  3. Bouton "About" affiche: version, IP serveur, derniÃ¨re update
  4. Mode offline graceful (continue avec version locale)
  5. Log auto-updates dans: %APPDATA%/WARP/update.log (Windows)
                            ~/Library/Application Support/WARP/update.log (macOS)

ENDPOINTS APPELÃ‰S:
  - GET http://{SERVER_IP}:5000/api/config â†’ {"version": "1.0.0", "server_ip": "..."}
  - GET http://{KDRIVE_URL}/versions.json â†’ {"latest": "1.0.1", "..."}

DEPENDENCIES: requests, PyQt5 ou PySimpleGUI
```

#### `config.json` (EMBARQUÃ‰ DANS EXE)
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

### **3. SERVEUR (MODIFIÃ‰)**

#### `serveur.py` (MODIFIÃ‰)
```
PURPOSE: Serveur IA d'automatisation + config endpoint
MODIFICATIONS:
  1. Ã‰couter sur 0.0.0.0:5000 (toutes interfaces)
  2. Ajouter endpoint: GET /api/config
     RESPONSE: {
       "version": "{VERSION_ACTUELLE}",
       "server_ip": "{IP_LOCALE}",
       "server_name": "WARP Server",
       "last_updated": "2025-05-04T10:30:00Z"
     }
  3. Ajouter endpoint: POST /api/analytics (optionnel)
     ReÃ§oit: {timestamp, event_type, app_version, user_id}
     Store: dans logs
  4. Logging: tous les Ã©vÃ©nements dans {APP_DATA}/WARP/server.log

PORT: 5000
STARTUP: Affiche "Server running on 0.0.0.0:5000"
```

---

### **4. BUILD & DISTRIBUTION**

#### `build_scripts/build-windows.py`
```
PURPOSE: CrÃ©er installateur Windows (.exe) via NSIS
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
  3. CrÃ©er dossier build/
  4. ExÃ©cuter NSIS compiler:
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
PURPOSE: Script NSIS pour crÃ©er installateur Windows
FEATURES:
  - Welcome screen
  - License agreement
  - Installation path selection (default: Program Files\WARP)
  - Desktop shortcut crÃ©ation
  - Start Menu folder crÃ©ation
  - Add to "Programs and Features"
  - Uninstaller
  - Registry entries

VARIABLES:
  - !define VERSION "1.0.0" (injectÃ© par build-windows.py)
  - !define ICON "...\assets\icon.ico"
  - !define LICENSE "LICENSE.txt"

POST-INSTALL:
  - CrÃ©er shortcut desktop
  - CrÃ©er Start Menu shortcuts
  - Log installation dans registry
```

#### `build_scripts/build-macos.py`
```
PURPOSE: CrÃ©er DMG (image disque) macOS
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
  3. CrÃ©er App Bundle avec metadata (Info.plist)
  4. npm install -g create-dmg (ou script Python alternative)
  5. create-dmg dist/WARP.app
  6. Output: dist/WARP-1.0.0.dmg

macOS SPECIFICS:
  - Code signing (optionnel mais recommandÃ© pour Big Sur+)
  - Gatekeeper bypass instructions dans README
  - App folder -> Applications shortcut dans DMG
```

#### `build_scripts/build-all.py`
```
PURPOSE: Master build script - crÃ©e Windows + macOS
WORKFLOW:
  1. Validation: check config.json, icon files, code
  2. Clean: rm -rf dist/ build/
  3. Bump version (optionnel)
  4. Windows: exec build-windows.py
  5. macOS: exec build-macos.py (si sur macOS, sinon skip)
  6. Checksum: gÃ©nÃ©rer SHA256 pour chaque installer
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
PURPOSE: SystÃ¨me auto-update intÃ©grÃ© dans app client
LOGIC:
  1. Ã€ chaque dÃ©marrage (ou tous les N secondes):
     - Fetch http://{KDRIVE_URL}/versions.json
     - Compare remote_version vs LOCAL_VERSION
  
  2. Si remote > local:
     - TÃ©lÃ©charge installer (Windows .exe ou macOS .dmg)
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

#### `versions.json` (HÃ‰BERGÃ‰ SUR KDRIVE)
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
  1. Modifier version dans config.json (ex: 1.0.0 â†’ 1.0.1)
  2. Modifier RELEASE_NOTES.md
  3. Commit + tag: git tag v1.0.1
  4. ExÃ©cuter: python build_scripts/build-all.py
  5. Upload files Ã  Kdrive:
     - WARP-setup-1.0.1.exe
     - WARP-1.0.1.dmg
     - manifest.json
  6. Update versions.json sur Kdrive
  7. Test: run app, vÃ©rifie auto-update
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

OPTIONAL: IntÃ©gration GitHub Actions pour auto-publish
```

---

## ðŸ”§ STRUCTURE DE DOSSIERS FINALE

```
projet-WARP/
â”œâ”€â”€ config.json                 # Config app (IP serveur, version, etc.)
â”œâ”€â”€ serveur.py                  # Serveur Python (modifiÃ©)
â”œâ”€â”€ interface.py                # Client UI (modifiÃ© + updater intÃ©grÃ©)
â”œâ”€â”€ analytics.py                # SystÃ¨me d'analytics
â”œâ”€â”€ updater.py                  # Auto-update logic
â”‚
â”œâ”€â”€ assets/
â”‚   â”œâ”€â”€ icon.svg               # Source vector (Ã©ditable)
â”‚   â”œâ”€â”€ icon.png               # 512x512
â”‚   â”œâ”€â”€ icon_256.png
â”‚   â”œâ”€â”€ icon_128.png
â”‚   â”œâ”€â”€ icon_64.png
â”‚   â”œâ”€â”€ icon_32.png
â”‚   â”œâ”€â”€ icon.ico               # Windows multi-res
â”‚   â”œâ”€â”€ icon.icns              # macOS
â”‚   â”œâ”€â”€ icon@2x.png            # Retina
â”‚   â””â”€â”€ background.png         # DMG background
â”‚
â”œâ”€â”€ build_scripts/
â”‚   â”œâ”€â”€ build-windows.py       # Build Windows installer
â”‚   â”œâ”€â”€ build-macos.py         # Build macOS DMG
â”‚   â”œâ”€â”€ build-all.py           # Master build
â”‚   â”œâ”€â”€ WARP-installer.nsi      # NSIS script Windows
â”‚   â”œâ”€â”€ generate_icon.py       # CrÃ©e icons depuis SVG
â”‚   â””â”€â”€ publish-release.py     # Upload vers Kdrive
â”‚
â”œâ”€â”€ docs/
â”‚   â”œâ”€â”€ README.md              # User guide
â”‚   â”œâ”€â”€ DEPLOYMENT.md          # Release guide
â”‚   â”œâ”€â”€ RELEASE_NOTES.md       # Changelog
â”‚   â””â”€â”€ TECHNICAL.md           # Architecture doc
â”‚
â”œâ”€â”€ tests/
â”‚   â”œâ”€â”€ test_updater.py        # Test auto-update
â”‚   â”œâ”€â”€ test_analytics.py      # Test logging
â”‚   â””â”€â”€ test_config.py         # Test config loading
â”‚
â””â”€â”€ dist/                       # Outputs (generated)
    â”œâ”€â”€ WARP-setup-1.0.0.exe
    â”œâ”€â”€ WARP-1.0.0.dmg
    â”œâ”€â”€ manifest.json
    â””â”€â”€ versions.json
```

---

## ðŸš€ WORKFLOW DE DÃ‰VELOPPEMENT

### **Step 1: IcÃ´ne & Assets** â­
1. CrÃ©er `icon.svg` (minimaliste tech, I Am Speed theme)
2. GÃ©nÃ©rer PNGs + .ico + .icns via `generate_icon.py`

### **Step 2: Modifier Application Existante**
1. Update `serveur.py` : endpoint `/api/config`
2. Update `interface.py` : intÃ©grer updater
3. CrÃ©er `analytics.py` : logging d'events
4. CrÃ©er `updater.py` : logic auto-update

### **Step 3: Build Scripts**
1. CrÃ©er `build-windows.py` + `WARP-installer.nsi`
2. CrÃ©er `build-macos.py` + config DMG
3. CrÃ©er `build-all.py` : orchestration
4. Test local build

### **Step 4: Release Infrastructure**
1. CrÃ©er `versions.json` template
2. CrÃ©er `publish-release.py` : Kdrive upload
3. CrÃ©er `DEPLOYMENT.md` : guide release

### **Step 5: Testing & QA**
1. Build .exe + .dmg
2. Test install + desktop shortcut
3. Test auto-update flow
4. Test offline mode
5. Verify analytics logging

### **Step 6: First Release**
1. Upload Ã  Kdrive
2. Share download link
3. Monitor logs + analytics

---

## ðŸ“Š CHECKLIST COMPLÃˆTE

### Phase 1: Assets
- [ ] IcÃ´ne SVG crÃ©Ã©e et approuvÃ©e
- [ ] PNGs gÃ©nÃ©rÃ©es (512, 256, 128, 64, 32)
- [ ] .ico Windows crÃ©Ã©
- [ ] .icns macOS crÃ©Ã©
- [ ] @2x Retina crÃ©Ã©

### Phase 2: Code Client
- [ ] config.json template crÃ©Ã©
- [ ] interface.py modifiÃ©e (updater intÃ©grÃ©)
- [ ] analytics.py crÃ©Ã©
- [ ] updater.py crÃ©Ã©
- [ ] Logging implÃ©mentÃ©

### Phase 3: Code Serveur
- [ ] serveur.py modifiÃ© (/api/config endpoint)
- [ ] serveur.py Ã©coute 0.0.0.0:5000
- [ ] Analytics endpoint (optionnel)

### Phase 4: Build Scripts
- [ ] build-windows.py crÃ©Ã©
- [ ] WARP-installer.nsi crÃ©Ã©
- [ ] build-macos.py crÃ©Ã©
- [ ] build-all.py crÃ©Ã©
- [ ] generate_icon.py crÃ©Ã©

### Phase 5: Release
- [ ] versions.json crÃ©Ã© + hÃ©bergÃ© Kdrive
- [ ] publish-release.py crÃ©Ã©
- [ ] DEPLOYMENT.md Ã©crit
- [ ] README.md Ã©crit

### Phase 6: Testing
- [ ] Build local rÃ©ussi (Windows)
- [ ] Build local rÃ©ussi (macOS)
- [ ] Installer exÃ©cutable
- [ ] Desktop shortcuts fonctionnent
- [ ] Auto-update dÃ©tecte nouvelle version
- [ ] Auto-update tÃ©lÃ©charge + installe + redÃ©marre
- [ ] Offline mode fonctionne
- [ ] Analytics logs crÃ©Ã©s

---

## ðŸŽ¯ PRIORITÃ‰S SÃ‰QUENTIELLES

### URGENT (Commencer par ici)
1. **IcÃ´ne & Assets** â†’ design + gÃ©nÃ©ration
2. **Config.json** â†’ valeurs Ã  hardcoder
3. **updater.py** â†’ logic auto-update
4. **build-windows.py** â†’ crÃ©er premier .exe

### IMPORTANT (AprÃ¨s)
5. **build-macos.py** â†’ crÃ©er .dmg
6. **Serveur endpoint** â†’ /api/config
7. **Analytics.py** â†’ logging events

### NICE-TO-HAVE (Optionnel v1.0)
8. **Gestion avancÃ©e versions**
9. **Dashboard web analytics**
10. **Signature code (codesign)**

---

## ðŸ’¡ NOTES IMPORTANTES

1. **IP Serveur Dynamique ?**
   - Ton IP peut changer Ã  chaque redÃ©marrage routeur
   - Solution 1: Dur-coder IP dans config.json (simplest)
   - Solution 2: Impl mDNS (bonjour) auto-discovery
   - Solution 3: Cloud proxy (plus tard)
   - **POUR V1.0**: Garde IP statique ou change manuellement config.json

2. **Kdrive Shared Folder**
   - Doit Ãªtre accessible via URL publique (HTTP/HTTPS)
   - Updater tÃ©lÃ©charge desde internet
   - Si Kdrive nÃ©cessite auth â†’ implÃ©menter dans updater.py

3. **Auto-update Background**
   - TÃ©lÃ©charge en arriÃ¨re-plan
   - Lance installer silencieusement (--quiet flag)
   - App se relance automatiquement aprÃ¨s
   - User voit mini-notification optionnelle

4. **Versioning**
   - Utiliser SemVer: MAJOR.MINOR.PATCH (1.0.0, 1.0.1, 1.1.0)
   - Version dans config.json = source of truth
   - Version dans versions.json = releases disponibles

5. **Gatekeeper macOS**
   - PremiÃ¨re install: user doit "Allow" app (SystÃ¨me Preferences)
   - Code signing (optionnel mais recommandÃ©)
   - Instructions dans README

6. **Logging & Persistence**
   - CrÃ©er automatiquement: %APPDATA%\WARP\ (Windows)
   - CrÃ©er automatiquement: ~/Library/Application Support/WARP/ (macOS)
   - Logs ne pas trop volumineux (rotation recommandÃ©e)

---

## ðŸ“ž SUPPORT & QUESTIONS

Si durant la dev tu as des questions spÃ©cifiques:
1. Architecture: check TECHNICAL.md
2. Build issues: check build logs
3. Update bugs: check update.log
4. macOS problems: check README macOS section

---

**DOCUMENT CREATED**: 2025-05-04
**PROJECT**: WARP (I Am Speed)
**STATUS**: Ready for development
**NEXT STEP**: Start with Phase 1 (IcÃ´ne & Assets)

