# 🚀 Guide Launcher WARP - Desktop Shortcut

## Objectif
Créer un raccourci sur le bureau qui lance le serveur et l'interface d'un seul clic.

---

## Fichiers Créés

### 1. `launcher.py` (Contrôleur principal)
Lance simultanément:
- **Serveur** (http://localhost:5000) dans une fenêtre console
- **Interface** (CustomTkinter GUI) dans une deuxième fenêtre

**Fonctionnalités:**
- Démarre serveur d'abord (attend 3s)
- Puis démarre interface
- Logs de progression
- Gestion d'erreurs

### 2. `LANCER_WARP.bat` (Batch launcher)
Wrapper batch qui:
- Exécute `launcher.py`
- Affiche messages de statut
- Compatible Windows CMD

### 3. `create_shortcut.bat` (Création du raccourci)
Script qui:
- Crée raccourci `WARP.lnk` sur le bureau
- Pointe vers `LANCER_WARP.bat`
- Utilise icône `assets/WARP_launcher_icon.png`
- DirectoryDémarrage: projet root

### 4. `assets/WARP_launcher_icon.png` (Icône)
Logo WARP bleu + blanc avec lightning bolt
- 256x256 pixels PNG
- Professional look
- Windows-compatible

---

## 🎯 COMMENT L'UTILISER

### Méthode 1: Création Automatique du Raccourci (RECOMMANDÉE)

**Étape 1**: Double-clic sur `create_shortcut.bat`
```
Cela créera automatiquement le raccourci sur votre bureau
```

**Étape 2**: Chercher `WARP` sur le bureau
```
Vous verrez un raccourci avec l'icône bleu WARP
```

**Étape 3**: Double-clic sur `WARP`
```
Lance automatiquement:
- Console 1: Serveur (http://localhost:5000)
- Console 2: Interface GUI (CustomTkinter)
```

---

### Méthode 2: Création Manuelle du Raccourci

**Étape 1**: Naviguer au dossier projet
```
C:\Users\[VotreNom]\Desktop\WARP_SW\project_WARP
```

**Étape 2**: Créer raccourci vers `LANCER_WARP.bat`
```
Clic-droit -> Créer raccourci
```

**Étape 3**: Changer icône
```
Clic-droit raccourci -> Propriétés
-> Changer d'icône
-> Naviguer à assets/WARP_launcher_icon.png
```

**Étape 4**: Déplacer vers Bureau
```
Couper-Coller vers C:\Users\[VotreNom]\Desktop
```

---

### Méthode 3: Lancer Direct depuis Terminal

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

## 📊 Flux d'Exécution

```
Utilisateur double-clic "WARP" sur Bureau
        ↓
        LANCER_WARP.bat exécuté
        ↓
        launcher.py démarre
        ↓
    ┌───┴───┐
    ↓       ↓
Serveur  Interface
(Console1) (Console2)
    ↓       ↓
    localhost:5000
    Flask API
    Queue, Generate, etc.
    ↓
GUI CustomTkinter
Menu: Accueil, Brochures, Queue, Settings
```

---

## 🔧 Configuration

### Ports
- **Serveur**: http://localhost:5000 (fixe)
- **Interface**: GUI natif (pas web)

### Chemins
- **Projet root**: Détecté automatiquement depuis `launcher.py`
- **Serveur**: `src/backend/serveur.py`
- **Interface**: `src/frontend/interface.py`

### Modèle IA
- **Actuellement**: llama3.2-vision (voir config.json)
- **Changeable via**: env var ou config.json

---

## 🚨 Troubleshooting

### Problème: "Python not found"
**Solution**: 
- Vérifiez que Python 3.10+ est dans PATH
- Ou modifiez `LANCER_WARP.bat` pour utiliser chemin complet Python

### Problème: "Erreur démarrage serveur"
**Vérifier**:
- Flask est installé: `pip install flask`
- Ollama est en cours d'exécution: `ollama serve`
- Port 5000 libre: `netstat -an | find "5000"`

### Problème: "Interface ne s'affiche pas"
**Vérifier**:
- CustomTkinter installé: `pip install customtkinter`
- Affichage disponible (pas en SSH)
- Pas de fond d'écran 3D interfering

### Problème: Raccourci ne lance rien
**Solution**:
- Vérifier chemin batch dans propriétés raccourci
- Double-clic sur `LANCER_WARP.bat` directement (test)
- Vérifier permissions dossier projet

---

## 📝 Personnalisation

### Changer le Texte de Démarrage
Éditer `LANCER_WARP.bat`:
```batch
echo Mon Message Personnalisé
```

### Changer l'Icône
1. Remplacer `assets/WARP_launcher_icon.png`
2. Recréer raccourci avec `create_shortcut.bat`

### Ajouter Paramètres au Launcher
Éditer `launcher.py`, section `server_process = subprocess.Popen(...)`:
```python
# Ajouter environment variables
env = os.environ.copy()
env['OLLAMA_MODEL'] = 'llama3.2-vision'
# ...creationflags=..., env=env
```

---

## ✅ Vérification

Avant de déployer le raccourci, tester manuellement:

**Test 1**: Exécuter batch
```
Double-clic LANCER_WARP.bat
Devrait voir deux consoles démarrer
Ctrl+C pour arrêter
```

**Test 2**: Exécuter Python direct
```
python launcher.py
Même comportement que test 1
```

**Test 3**: Créer raccourci
```
Exécuter create_shortcut.bat
Vérifier WARP.lnk apparaît sur bureau
Double-clic -> fonctionne
```

---

## 🎯 Résumé d'Utilisation

```
1. Exécuter:    create_shortcut.bat
2. Attendre:    Succès message
3. Chercher:    WARP sur bureau
4. Double-clic: Lance tout automatiquement
5. Profiter!    Serveur + Interface prêts
```

**C'est tout!** Un raccourci = démarrage complet en 1 click.

---

## 📋 Fichiers Créés/Modifiés

| Fichier | Type | Rôle |
|---------|------|------|
| `launcher.py` | NOUVEAU | Contrôleur principal (Python) |
| `LANCER_WARP.bat` | NOUVEAU | Wrapper batch |
| `create_shortcut.bat` | NOUVEAU | Création raccourci |
| `assets/WARP_launcher_icon.png` | NOUVEAU | Icône bureau |

---

**Version**: 1.0  
**Créé**: 2026-05-05  
**Testé sur**: Windows 10/11, Python 3.10+

