# 🚀 JOUR J+1 - SESSION RAPIDE (5 min à lire)

**Date**: Mercredi 6 mai 2026  
**Avant de démarrer**: Lire cette page  
**Temps total**: ~1h30-2h (ou 55 min sans cross-network tests)

---

## ⚡ RECAP - 3 PROBLÈMES À CORRIGER

```
❌ PyInstaller NOT INSTALLED     → pip install pyinstaller
❌ NSIS NOT INSTALLED           → Télécharger + installer depuis https://nsis.sourceforge.io
❌ config.json: 1.0.0 → 1.1.0   → Édit ligne 3
```

Après ces 3 corrections = ✅ PRÊT pour builds

---

## 📋 PLAN JOUR J+1 (Par ordre)

### 1️⃣ CORRECTIONS (15 min)
- Installer PyInstaller: `pip install pyinstaller`
- Installer NSIS: Télécharger + exécuter installateur
- Vérifier wkhtmltopdf: `where wkhtmltopdf`
- Update config.json: version → "1.1.0-PHASE3"

### 2️⃣ BUILD WINDOWS (10 min)
```bash
cd build_scripts
python build-windows.py
# Output: dist/WARP.exe + dist/WARP-setup-1.1.0.exe
```

### 3️⃣ VÉRIFIER SANTÉ SERVEUR (10 min)
```bash
python src/backend/serveur.py &
# Tests: /health, /api/config, /api/queue/status
```

### 4️⃣ TEST LOCAL (20 min)
```bash
python src/frontend/interface.py
# Test: Interface + Queue + PDF generation
```

### 5️⃣ TEST CROSS-NETWORK (30 min - OPTIONNEL)
- Si 2e ordinateur disponible
- Sinon, skip et valider avec localhost

---

## ✅ SUCCÈS = Tous ces checks OK

- [x] PyInstaller installé
- [x] NSIS installé
- [x] config.json = 1.1.0
- [x] WARP.exe créé (~100 MB)
- [x] Installateur créé (~40 MB)
- [x] Serveur /health → 200 OK
- [x] Interface se lance
- [x] PDF généré correctement
- [x] Template HTML respecté

---

## 📍 FICHIERS IMPORTANTS

```
build_scripts/build-windows.py          ← À exécuter
config/config.json                      ← À updater version
templates/template.html                 ← À vérifier
src/backend/serveur.py                  ← À tester
src/frontend/interface.py               ← À tester
docs/matrices/MATRICE_20260506_0221.md  ← Plan complet (cette page)
```

---

**Après tests réussis → Nouvelle matrice "POST_BUILD" rédigée**

**Questions? Relire MATRICE_20260506_0221.md** 📋

