# ðŸš€ JOUR J+1 - SESSION RAPIDE (5 min Ã  lire)

**Date**: Mercredi 6 mai 2026  
**Avant de dÃ©marrer**: Lire cette page  
**Temps total**: ~1h30-2h (ou 55 min sans cross-network tests)

---

## âš¡ RECAP - 3 PROBLÃˆMES Ã€ CORRIGER

```
âŒ PyInstaller NOT INSTALLED     â†’ pip install pyinstaller
âŒ NSIS NOT INSTALLED           â†’ TÃ©lÃ©charger + installer depuis https://nsis.sourceforge.io
âŒ config.json: 1.0.0 â†’ 1.1.0   â†’ Ã‰dit ligne 3
```

AprÃ¨s ces 3 corrections = âœ… PRÃŠT pour builds

---

## ðŸ“‹ PLAN JOUR J+1 (Par ordre)

### 1ï¸âƒ£ CORRECTIONS (15 min)
- Installer PyInstaller: `pip install pyinstaller`
- Installer NSIS: TÃ©lÃ©charger + exÃ©cuter installateur
- VÃ©rifier wkhtmltopdf: `where wkhtmltopdf`
- Update config.json: version â†’ "1.1.0-PHASE3"

### 2ï¸âƒ£ BUILD WINDOWS (10 min)
```bash
cd build_scripts
python build-windows.py
# Output: dist/WARP.exe + dist/WARP-setup-1.1.0.exe
```

### 3ï¸âƒ£ VÃ‰RIFIER SANTÃ‰ SERVEUR (10 min)
```bash
python src/backend/serveur.py &
# Tests: /health, /api/config, /api/queue/status
```

### 4ï¸âƒ£ TEST LOCAL (20 min)
```bash
python src/frontend/interface.py
# Test: Interface + Queue + PDF generation
```

### 5ï¸âƒ£ TEST CROSS-NETWORK (30 min - OPTIONNEL)
- Si 2e ordinateur disponible
- Sinon, skip et valider avec localhost

---

## âœ… SUCCÃˆS = Tous ces checks OK

- [x] PyInstaller installÃ©
- [x] NSIS installÃ©
- [x] config.json = 1.1.0
- [x] WARP.exe crÃ©Ã© (~100 MB)
- [x] Installateur crÃ©Ã© (~40 MB)
- [x] Serveur /health â†’ 200 OK
- [x] Interface se lance
- [x] PDF gÃ©nÃ©rÃ© correctement
- [x] Template HTML respectÃ©

---

## ðŸ“ FICHIERS IMPORTANTS

```
build_scripts/build-windows.py          â† Ã€ exÃ©cuter
config/config.json                      â† Ã€ updater version
templates/template.html                 â† Ã€ vÃ©rifier
src/backend/serveur.py                  â† Ã€ tester
src/frontend/interface.py               â† Ã€ tester
docs/matrices/MATRICE_20260506_0221.md  â† Plan complet (cette page)
```

---

**AprÃ¨s tests rÃ©ussis â†’ Nouvelle matrice "POST_BUILD" rÃ©digÃ©e**

**Questions? Relire MATRICE_20260506_0221.md** ðŸ“‹

