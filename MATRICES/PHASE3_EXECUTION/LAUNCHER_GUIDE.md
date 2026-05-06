# ðŸš€ Guide Launcher WARP - Desktop Shortcut

## Objectif
CrÃ©er un raccourci sur le bureau qui lance le serveur et l'interface d'un seul clic.

---

## Fichiers CrÃ©Ã©s

### 1. `launcher.py` (ContrÃ´leur principal)
Lance simultanÃ©ment:
- **Serveur** (http://localhost:5000) dans une fenÃªtre console
- **Interface** (CustomTkinter GUI) dans une deuxiÃ¨me fenÃªtre

**FonctionnalitÃ©s:**
- DÃ©marre serveur d'abord (attend 3s)
- Puis dÃ©marre interface
- Logs de progression
- Gestion d'erreurs

### 2. `LANCER_WARP.bat` (Batch launcher)
Wrapper batch qui:
- ExÃ©cute `launcher.py`
- Affiche messages de statut
- Compatible Windows CMD

### 3. `create_shortcut.bat` (CrÃ©ation du raccourci)
Script qui:
- CrÃ©e raccourci `WARP.lnk` sur le bureau
- Pointe vers `LANCER_WARP.bat`
- Utilise icÃ´ne `assets/WARP_launcher_icon.png`
- DirectoryDÃ©marrage: projet root

### 4. `assets/WARP_launcher_icon.png` (IcÃ´ne)
Logo WARP bleu + blanc avec lightning bolt
- 256x256 pixels PNG
- Professional look
- Windows-compatible

---

## ðŸŽ¯ COMMENT L'UTILISER

### MÃ©thode 1: CrÃ©ation Automatique du Raccourci (RECOMMANDÃ‰E)

**Ã‰tape 1**: Double-clic sur `create_shortcut.bat`
```
Cela crÃ©era automatiquement le raccourci sur votre bureau
```

**Ã‰tape 2**: Chercher `WARP` sur le bureau
```
Vous verrez un raccourci avec l'icÃ´ne bleu WARP
```

**Ã‰tape 3**: Double-clic sur `WARP`
```
Lance automatiquement:
- Console 1: Serveur (http://localhost:5000)
- Console 2: Interface GUI (CustomTkinter)
```

---

### MÃ©thode 2: CrÃ©ation Manuelle du Raccourci

**Ã‰tape 1**: Naviguer au dossier projet
```
C:\Users\[VotreNom]\Desktop\WARP_SW\project_WARP
```

**Ã‰tape 2**: CrÃ©er raccourci vers `LANCER_WARP.bat`
```
Clic-droit -> CrÃ©er raccourci
```

**Ã‰tape 3**: Changer icÃ´ne
```
Clic-droit raccourci -> PropriÃ©tÃ©s
-> Changer d'icÃ´ne
-> Naviguer Ã  assets/WARP_launcher_icon.png
```

**Ã‰tape 4**: DÃ©placer vers Bureau
```
Couper-Coller vers C:\Users\[VotreNom]\Desktop
```

---

### MÃ©thode 3: Lancer Direct depuis Terminal

**PowerShell:**
```powershell
cd C:\Users\[VotreNom]\Desktop\WARP_SW\project_WARP
python launcher.py
```

**CMD:**
```cmd
cd C:\Users\[VotreNom]\Desktop\WARP_SW\project_WARP
LANCER_WARP.bat
```

---

## ðŸ“Š Flux d'ExÃ©cution

```
Utilisateur double-clic "WARP" sur Bureau
        â†“
        LANCER_WARP.bat exÃ©cutÃ©
        â†“
        launcher.py dÃ©marre
        â†“
    â”Œâ”€â”€â”€â”´â”€â”€â”€â”
    â†“       â†“
Serveur  Interface
(Console1) (Console2)
    â†“       â†“
    localhost:5000
    Flask API
    Queue, Generate, etc.
    â†“
GUI CustomTkinter
Menu: Accueil, Brochures, Queue, Settings
```

---

## ðŸ”§ Configuration

### Ports
- **Serveur**: http://localhost:5000 (fixe)
- **Interface**: GUI natif (pas web)

### Chemins
- **Projet root**: DÃ©tectÃ© automatiquement depuis `launcher.py`
- **Serveur**: `src/backend/serveur.py`
- **Interface**: `src/frontend/interface.py`

### ModÃ¨le IA
- **Actuellement**: llama3.2-vision (voir config.json)
- **Changeable via**: env var ou config.json

---

## ðŸš¨ Troubleshooting

### ProblÃ¨me: "Python not found"
**Solution**: 
- VÃ©rifiez que Python 3.10+ est dans PATH
- Ou modifiez `LANCER_WARP.bat` pour utiliser chemin complet Python

### ProblÃ¨me: "Erreur dÃ©marrage serveur"
**VÃ©rifier**:
- Flask est installÃ©: `pip install flask`
- Ollama est en cours d'exÃ©cution: `ollama serve`
- Port 5000 libre: `netstat -an | find "5000"`

### ProblÃ¨me: "Interface ne s'affiche pas"
**VÃ©rifier**:
- CustomTkinter installÃ©: `pip install customtkinter`
- Affichage disponible (pas en SSH)
- Pas de fond d'Ã©cran 3D interfering

### ProblÃ¨me: Raccourci ne lance rien
**Solution**:
- VÃ©rifier chemin batch dans propriÃ©tÃ©s raccourci
- Double-clic sur `LANCER_WARP.bat` directement (test)
- VÃ©rifier permissions dossier projet

---

## ðŸ“ Personnalisation

### Changer le Texte de DÃ©marrage
Ã‰diter `LANCER_WARP.bat`:
```batch
echo Mon Message PersonnalisÃ©
```

### Changer l'IcÃ´ne
1. Remplacer `assets/WARP_launcher_icon.png`
2. RecrÃ©er raccourci avec `create_shortcut.bat`

### Ajouter ParamÃ¨tres au Launcher
Ã‰diter `launcher.py`, section `server_process = subprocess.Popen(...)`:
```python
# Ajouter environment variables
env = os.environ.copy()
env['OLLAMA_MODEL'] = 'llama3.2-vision'
# ...creationflags=..., env=env
```

---

## âœ… VÃ©rification

Avant de dÃ©ployer le raccourci, tester manuellement:

**Test 1**: ExÃ©cuter batch
```
Double-clic LANCER_WARP.bat
Devrait voir deux consoles dÃ©marrer
Ctrl+C pour arrÃªter
```

**Test 2**: ExÃ©cuter Python direct
```
python launcher.py
MÃªme comportement que test 1
```

**Test 3**: CrÃ©er raccourci
```
ExÃ©cuter create_shortcut.bat
VÃ©rifier WARP.lnk apparaÃ®t sur bureau
Double-clic -> fonctionne
```

---

## ðŸŽ¯ RÃ©sumÃ© d'Utilisation

```
1. ExÃ©cuter:    create_shortcut.bat
2. Attendre:    SuccÃ¨s message
3. Chercher:    WARP sur bureau
4. Double-clic: Lance tout automatiquement
5. Profiter!    Serveur + Interface prÃªts
```

**C'est tout!** Un raccourci = dÃ©marrage complet en 1 click.

---

## ðŸ“‹ Fichiers CrÃ©Ã©s/ModifiÃ©s

| Fichier | Type | RÃ´le |
|---------|------|------|
| `launcher.py` | NOUVEAU | ContrÃ´leur principal (Python) |
| `LANCER_WARP.bat` | NOUVEAU | Wrapper batch |
| `create_shortcut.bat` | NOUVEAU | CrÃ©ation raccourci |
| `assets/WARP_launcher_icon.png` | NOUVEAU | IcÃ´ne bureau |

---

**Version**: 1.0  
**CrÃ©Ã©**: 2026-05-05  
**TestÃ© sur**: Windows 10/11, Python 3.10+

