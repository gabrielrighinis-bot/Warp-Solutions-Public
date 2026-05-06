# ðŸ“‹ CHECKLIST INTERACTIF - JOUR J+1

Copier-coller cette checklist et cocher au fur et Ã  mesure.

---

## ðŸ”´ Ã‰TAPE 1: CORRECTIONS CRITIQUES (Start Here!)

### Installation PyInstaller
```
[ ] 1. Ouvrir terminal PowerShell
[ ] 2. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP"
[ ] 3. pip install pyinstaller
[ ] 4. pip show pyinstaller â†’ VÃ©rifier version
[ ] âœ… DONE
```

### Installation NSIS
```
[ ] 1. Aller sur https://nsis.sourceforge.io/Download
[ ] 2. TÃ©lÃ©charger NSIS Installer v3.x
[ ] 3. ExÃ©cuter l'installateur
[ ] 4. Installer dans C:\Program Files (x86)\NSIS\
[ ] 5. Terminer l'installation
[ ] 6. RedÃ©marrer terminal PowerShell
[ ] âœ… DONE
```

### VÃ©rifier wkhtmltopdf
```
[ ] 1. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP"
[ ] 2. where wkhtmltopdf
[ ] 3. Si pas trouvÃ©: installer depuis https://wkhtmltopdf.org
[ ] âœ… DONE (ou installation en cours)
```

### Update config.json
```
[ ] 1. Ouvrir: config/config.json
[ ] 2. Ligne 3: "app_version": "1.0.0" â†’ "1.1.0-PHASE3"
[ ] 3. Sauvegarder
[ ] âœ… DONE
```

**AprÃ¨s cette Ã©tape â†’ VÃ©rifier:**
```bash
python -c "import pyinstaller; print('âœ“ PyInstaller OK')"
Test-Path "C:\Program Files (x86)\NSIS\makensis.exe" # Doit afficher True
```

---

## ðŸŸ¡ Ã‰TAPE 2: BUILD WINDOWS

```
[ ] 1. Ouvrir terminal PowerShell
[ ] 2. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP\build_scripts"
[ ] 3. python build-windows.py
[ ] 4. Attendre 5-10 minutes...
[ ] 5. VÃ©rifier output:
      âœ“ dist/WARP.exe (50-100 MB)
      âœ“ dist/WARP-setup-1.1.0.exe (30-50 MB)
      âœ“ dist/manifest.json
[ ] âœ… BUILD WINDOWS COMPLÃ‰TÃ‰
```

**RÃ©sultat attendu:**
```
âœ… BUILD WINDOWS TERMINÃ‰
ðŸ“¦ Fichiers gÃ©nÃ©rÃ©s:
  â€¢ WARP.exe (XX MB)
  â€¢ WARP-setup-1.1.0.exe (XX MB)
  â€¢ manifest.json
```

---

## ðŸŸ¢ Ã‰TAPE 3: VÃ‰RIFIER SANTÃ‰ SERVEUR

### Terminal 1: DÃ©marrer serveur
```
[ ] 1. Ouvrir terminal PowerShell (nouveau)
[ ] 2. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP"
[ ] 3. python src/backend/serveur.py
[ ] 4. Attendre le message: "Running on http://127.0.0.1:5000"
[ ] âœ… Serveur dÃ©marrÃ©
```

### Terminal 2: Tester endpoints
```
[ ] 1. Ouvrir AUTRE terminal PowerShell
[ ] 2. Tester /health:
      curl http://127.0.0.1:5000/health
      RÃ©sultat attendu: {"status": "ok"}
[ ] 3. Tester /api/config:
      curl http://127.0.0.1:5000/api/config
      RÃ©sultat attendu: JSON avec config
[ ] 4. Tester /api/queue/status:
      curl http://127.0.0.1:5000/api/queue/status
      RÃ©sultat attendu: Queue status JSON
[ ] âœ… TOUS LES ENDPOINTS OK
```

---

## ðŸ”µ Ã‰TAPE 4: TEST INTERFACE (LOCAL)

### Terminal 3: Lancer l'interface
```
[ ] 1. Ouvrir TROISIÃˆME terminal PowerShell
[ ] 2. cd "c:\Users\gabri\Desktop\WARP_SW\project_ WARP"
[ ] 3. python src/frontend/interface.py
[ ] 4. Attendre que l'interface GUI se lance
[ ] âœ… Interface dÃ©marrÃ©e
```

### Tester l'interface
```
[ ] 1. Interface visible? OUI/NON
[ ] 2. Page "Queue" visible?
[ ] 3. Connexion serveur OK (status bar)?
[ ] 4. SÃ©lectionner 1-2 images de test
[ ] 5. Cliquer "GÃ©nÃ©rer PDF"
[ ] 6. Attendre gÃ©nÃ©ration (1-2 min)
[ ] 7. PDF crÃ©Ã© dans "output/" folder?
[ ] 8. VÃ©rifier template.html utilisÃ© dans PDF
[ ] âœ… TEST LOCAL RÃ‰USSI
```

---

## ðŸ”— Ã‰TAPE 5: TEST CROSS-NETWORK (OPTIONNEL)

**NÃ©cessite 2e ordinateur** - Passer si pas disponible

### Sur PC B (Serveur)
```
[ ] 1. Installer projet WARP sur PC B
[ ] 2. RÃ©cupÃ©rer IP: ipconfig | Select-String "IPv4"
      Note l'IP: ___________________
[ ] 3. Ouvrir terminal
[ ] 4. python src/backend/serveur.py
[ ] âœ… Serveur PC B en marche
```

### Sur PC A (Interface - Votre PC)
```
[ ] 1. Modifier config/config.json:
      "server_ip": "127.0.0.1" â†’ "[IP_PC_B]"
[ ] 2. RedÃ©marrer interface GUI
[ ] 3. Tester: GÃ©nÃ©ration PDF simple
[ ] 4. VÃ©rifier: PDF gÃ©nÃ©rÃ© depuis PC A
[ ] 5. VÃ©rifier: QualitÃ© template OK
[ ] âœ… TEST CROSS-NETWORK RÃ‰USSI
```

---

## âœ… FINALE: CHECKLIST SUCCÃˆS

```
Corrections:
[ ] PyInstaller installÃ©
[ ] NSIS installÃ©
[ ] wkhtmltopdf vÃ©rifier
[ ] config.json version 1.1.0

Builds:
[ ] WARP.exe gÃ©nÃ©rÃ© (dist/)
[ ] WARP-setup-1.1.0.exe gÃ©nÃ©rÃ© (dist/)
[ ] manifest.json crÃ©Ã©

Tests:
[ ] Serveur /health â†’ 200
[ ] Serveur /api/config â†’ JSON
[ ] Serveur /api/queue/status â†’ JSON
[ ] Interface GUI se lance
[ ] PDF gÃ©nÃ©rÃ© localement
[ ] Template respectÃ©
[ ] Cross-network testÃ© (si PC disponible)

Documentation:
[ ] Matrice crÃ©Ã©e: MATRICE_20260506_HHMM_POST_BUILD.md
[ ] Resultats documentÃ©s
```

---

## ðŸŽ¯ SI PROBLÃˆME

Consulter ces fichiers:
1. **Plan complet**: `docs/matrices/MATRICE_20260506_0221.md`
2. **Logs serveur**: Regarder terminal serveur
3. **Logs interface**: Regarder terminal interface
4. **Config check**: `config/config.json`

---

**Aller-retour: Garder ce fichier ouvert pendant toute la session Jour J+1** ðŸ“Œ

