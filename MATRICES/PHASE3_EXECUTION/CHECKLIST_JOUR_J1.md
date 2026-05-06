# 📋 CHECKLIST INTERACTIF - JOUR J+1

Copier-coller cette checklist et cocher au fur et à mesure.

---

## 🔴 ÉTAPE 1: CORRECTIONS CRITIQUES (Start Here!)

### Installation PyInstaller
```
[ ] 1. Ouvrir terminal PowerShell
[ ] 2. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP"
[ ] 3. pip install pyinstaller
[ ] 4. pip show pyinstaller → Vérifier version
[ ] ✅ DONE
```

### Installation NSIS
```
[ ] 1. Aller sur https://nsis.sourceforge.io/Download
[ ] 2. Télécharger NSIS Installer v3.x
[ ] 3. Exécuter l'installateur
[ ] 4. Installer dans C:\Program Files (x86)\NSIS\
[ ] 5. Terminer l'installation
[ ] 6. Redémarrer terminal PowerShell
[ ] ✅ DONE
```

### Vérifier wkhtmltopdf
```
[ ] 1. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP"
[ ] 2. where wkhtmltopdf
[ ] 3. Si pas trouvé: installer depuis https://wkhtmltopdf.org
[ ] ✅ DONE (ou installation en cours)
```

### Update config.json
```
[ ] 1. Ouvrir: config/config.json
[ ] 2. Ligne 3: "app_version": "1.0.0" → "1.1.0-PHASE3"
[ ] 3. Sauvegarder
[ ] ✅ DONE
```

**Après cette étape → Vérifier:**
```bash
python -c "import pyinstaller; print('✓ PyInstaller OK')"
Test-Path "C:\Program Files (x86)\NSIS\makensis.exe" # Doit afficher True
```

---

## 🟡 ÉTAPE 2: BUILD WINDOWS

```
[ ] 1. Ouvrir terminal PowerShell
[ ] 2. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP\build_scripts"
[ ] 3. python build-windows.py
[ ] 4. Attendre 5-10 minutes...
[ ] 5. Vérifier output:
      ✓ dist/WARP.exe (50-100 MB)
      ✓ dist/WARP-setup-1.1.0.exe (30-50 MB)
      ✓ dist/manifest.json
[ ] ✅ BUILD WINDOWS COMPLÉTÉ
```

**Résultat attendu:**
```
✅ BUILD WINDOWS TERMINÉ
📦 Fichiers générés:
  • WARP.exe (XX MB)
  • WARP-setup-1.1.0.exe (XX MB)
  • manifest.json
```

---

## 🟢 ÉTAPE 3: VÉRIFIER SANTÉ SERVEUR

### Terminal 1: Démarrer serveur
```
[ ] 1. Ouvrir terminal PowerShell (nouveau)
[ ] 2. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP"
[ ] 3. python src/backend/serveur.py
[ ] 4. Attendre le message: "Running on http://127.0.0.1:5000"
[ ] ✅ Serveur démarré
```

### Terminal 2: Tester endpoints
```
[ ] 1. Ouvrir AUTRE terminal PowerShell
[ ] 2. Tester /health:
      curl http://127.0.0.1:5000/health
      Résultat attendu: {"status": "ok"}
[ ] 3. Tester /api/config:
      curl http://127.0.0.1:5000/api/config
      Résultat attendu: JSON avec config
[ ] 4. Tester /api/queue/status:
      curl http://127.0.0.1:5000/api/queue/status
      Résultat attendu: Queue status JSON
[ ] ✅ TOUS LES ENDPOINTS OK
```

---

## 🔵 ÉTAPE 4: TEST INTERFACE (LOCAL)

### Terminal 3: Lancer l'interface
```
[ ] 1. Ouvrir TROISIÈME terminal PowerShell
[ ] 2. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP"
[ ] 3. python src/frontend/interface.py
[ ] 4. Attendre que l'interface GUI se lance
[ ] ✅ Interface démarrée
```

### Tester l'interface
```
[ ] 1. Interface visible? OUI/NON
[ ] 2. Page "Queue" visible?
[ ] 3. Connexion serveur OK (status bar)?
[ ] 4. Sélectionner 1-2 images de test
[ ] 5. Cliquer "Générer PDF"
[ ] 6. Attendre génération (1-2 min)
[ ] 7. PDF créé dans "output/" folder?
[ ] 8. Vérifier template.html utilisé dans PDF
[ ] ✅ TEST LOCAL RÉUSSI
```

---

## 🔗 ÉTAPE 5: TEST CROSS-NETWORK (OPTIONNEL)

**Nécessite 2e ordinateur** - Passer si pas disponible

### Sur PC B (Serveur)
```
[ ] 1. Installer projet WARP sur PC B
[ ] 2. Récupérer IP: ipconfig | Select-String "IPv4"
      Note l'IP: ___________________
[ ] 3. Ouvrir terminal
[ ] 4. python src/backend/serveur.py
[ ] ✅ Serveur PC B en marche
```

### Sur PC A (Interface - Votre PC)
```
[ ] 1. Modifier config/config.json:
      "server_ip": "127.0.0.1" → "[IP_PC_B]"
[ ] 2. Redémarrer interface GUI
[ ] 3. Tester: Génération PDF simple
[ ] 4. Vérifier: PDF généré depuis PC A
[ ] 5. Vérifier: Qualité template OK
[ ] ✅ TEST CROSS-NETWORK RÉUSSI
```

---

## ✅ FINALE: CHECKLIST SUCCÈS

```
Corrections:
[ ] PyInstaller installé
[ ] NSIS installé
[ ] wkhtmltopdf vérifier
[ ] config.json version 1.1.0

Builds:
[ ] WARP.exe généré (dist/)
[ ] WARP-setup-1.1.0.exe généré (dist/)
[ ] manifest.json créé

Tests:
[ ] Serveur /health → 200
[ ] Serveur /api/config → JSON
[ ] Serveur /api/queue/status → JSON
[ ] Interface GUI se lance
[ ] PDF généré localement
[ ] Template respecté
[ ] Cross-network testé (si PC disponible)

Documentation:
[ ] Matrice créée: MATRICE_20260506_HHMM_POST_BUILD.md
[ ] Resultats documentés
```

---

## 🎯 SI PROBLÈME

Consulter ces fichiers:
1. **Plan complet**: `docs/matrices/MATRICE_20260506_0221.md`
2. **Logs serveur**: Regarder terminal serveur
3. **Logs interface**: Regarder terminal interface
4. **Config check**: `config/config.json`

---

**Aller-retour: Garder ce fichier ouvert pendant toute la session Jour J+1** 📌

