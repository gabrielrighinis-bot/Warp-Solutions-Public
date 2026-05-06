# Architecture d'Auto-Update WARP - Flux Visuel

## Architecture Générale

```
┌─────────────────────────────────────────────────────────────────────┐
│                          WARP EXECUTABLE                            │
│  (WARP.exe ou Interface CustomTkinter)                              │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │ src/core/updater.py - WARPUpdater                           │   │
│  │                                                             │   │
│  │  1. Charge config/config.json                              │   │
│  │  2. Initialise un ReleaseProvider selon le type            │   │
│  │  3. check_for_updates()                                    │   │
│  │  4. download_update()                                      │   │
│  │  5. install_update()                                       │   │
│  └────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ config.json
                                    │ release_server.type
                                    â–¼
┌─────────────────────────────────────────────────────────────────────┐
│              ReleaseProvider (Classe Abstraite)                     │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────┐      │
│  │ LocalHTTPProvider                    [DÉPLOYÉ ✅]       │      │
│  │ - Serveur HTTP local / VPS / Nginx                      │      │
│  │ - URL: http://localhost:8080/releases                   │      │
│  │ - Format: manifest.json                                 │      │
│  └─────────────────────────────────────────────────────────┘      │
│  ┌─────────────────────────────────────────────────────────┐      │
│  │ GitHubProvider                       [DÉPLOYÉ ✅]       │      │
│  │ - GitHub Releases                                       │      │
│  │ - API: https://api.github.com/repos/.../releases        │      │
│  │ - Support de tokens personnels                          │      │
│  └─────────────────────────────────────────────────────────┘      │
│  ┌─────────────────────────────────────────────────────────┐      │
│  │ GitLabProvider                       [DÉPLOYÉ ✅]       │      │
│  │ - GitLab Releases (gitlab.com ou self-hosted)           │      │
│  │ - API: https://gitlab.com/api/v4/projects/.../releases  │      │
│  │ - Support de tokens personnels                          │      │
│  └─────────────────────────────────────────────────────────┘      │
│  ┌─────────────────────────────────────────────────────────┐      │
│  │ S3Provider                           [FACILE À AJOUTER]  │      │
│  │ - AWS S3 Bucket                                         │      │
│  │ - Format: manifest.json dans S3                         │      │
│  └─────────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ Sélectionne Provider
                                    │ basé sur type
                                    â–¼
                        ┌─────────────┬─────────┬─────────┐
                        │             │         │         │
                        â–¼             â–¼         â–¼         â–¼
                    HTTP LOCAL    GITHUB    GITLAB      S3
                    localhost     API       API        Bucket
                    :8080                            Storage
```

---

## Flux de Vérification d'Update

```
┌──────────────────────────────┐
│  WARP Lancé (every 1h)       │
└──────────────┬───────────────┘
               │
               â–¼
┌──────────────────────────────┐
│ WARPUpdater.check_for_updates()│
└──────────────┬───────────────┘
               │
               ├─ Charge config.json
               ├─ Lit release_server.type
               │
               â–¼
┌──────────────────────────────────┐
│ Initialise ReleaseProvider       │
│ (LocalHTTP / GitHub / GitLab)    │
└──────────────┬───────────────────┘
               │
               â–¼
┌──────────────────────────────────┐
│ get_latest_release()             │
│                                  │
│ • HTTP: GET manifest.json        │
│ • GitHub: GET /releases/latest   │
│ • GitLab: GET /releases (top 1)  │
└──────────────┬───────────────────┘
               │
               â–¼
┌──────────────────────────────────┐
│ Compare Versions                 │
│                                  │
│ Local:   app_version = "1.1.0"   │
│ Remote:  latest_version = "1.1.1"│
│ Résultat: 1.1.1 > 1.1.0 ✓       │
└──────────────┬───────────────────┘
               │
        ┌──────┴──────┐
        │             │
        â–¼             â–¼
    YES (Update)   NO (Skip)
        │             │
        ▼             │
┌────────────────┐    │
│ Download:      │    │
│ WARP-setup.exe │    │
└────────┬───────┘    │
         │            │
         ▼            │
┌────────────────┐    │
│ Notify User    │    │
│ "Update ready?"│    │
└────────┬───────┘    │
         │            │
    ┌────┴────┐       │
    │          │       │
    ▼          ▼       │
  YES  NO      │       │
    │  │       │       │
    │  └───────┼───────┤
    │          │       │
    â–¼          â–¼       â–¼
 Install    Skip    Done
```

---

## Flux de Déploiement d'Update

```
DÉVELOPPEUR (Vous)
├─ Modification Code
├─ Bump Version (1.1.0 → 1.1.1)
├─ Recompile PyInstaller
├─ Build Installer NSIS
│
└─ Upload sur Serveur
   └─ manifest.json: latest_version = "1.1.1"
   └─ WARP-setup-1.1.1.exe (accessible)
   └─ Vérifier SHA256

                    ↓↓↓ TIME PASSES ↓↓↓

UTILISATEUR (Client)
├─ Ouvre WARP.exe v1.1.0
│
├─ Auto-updater check (toutes les heures)
│  └─ Détecte: 1.1.1 disponible!
│
├─ Popup: "Nouvelle version. Installer?"
│
├─ Utilisateur clique "Oui"
│
├─ Télécharger WARP-setup-1.1.1.exe
│  └─ Valider SHA256
│
├─ Exécuter installer silencieusement
│  └─ Préserver données utilisateur
│
├─ WARP.exe v1.1.1 redémarre
│
└─ ✅ Utilisateur voit les changements!
```

---

## Structure de Fichiers - config.json

```json
{
  // Application
  "app_name": "WARP",
  "app_version": "1.1.0-PHASE3",  // ← Bumper pour nouvelle version
  
  // Auto-Update Configuration
  "auto_update_enabled": true,
  "check_update_interval_seconds": 3600,  // ← Peut modifier pour tests (60 = 1 min)
  
  // Release Server Configuration
  // ▼ CHANGER LE TYPE ICI POUR MIGRER À UN AUTRE BACKEND ▼
  "release_server": {
    "type": "local_http",  // ← OPTIONS: local_http, github, gitlab, s3
    
    // LocalHTTP/VPS Configuration
    "url": "http://localhost:8080/releases",
    "manifest_path": "manifest.json",
    
    // GitHub Configuration (optionnel, si type=github)
    // "repo": "your-org/WARP",
    // "token": "ghp_xxxxxxxxxx"
    
    // GitLab Configuration (optionnel, si type=gitlab)
    // "domain": "gitlab.com",
    // "project_id": "12345",
    // "token": "glpat-xxxxxxxxxx"
    
    // AWS S3 Configuration (optionnel, si type=s3)
    // "bucket": "warp-releases",
    // "region": "eu-west-1",
    // "access_key": "AKIA...",
    // "secret_key": "..."
  },
  
  // Resto de la config
  "server_ip": "127.0.0.1",
  "server_port": 5000,
  "author": "Gabriel Sanchez",
  "organization": "WARP solutions"
}
```

---

## Migration Sans Downtime

```
PHASE 1: Utilisateurs sur Local HTTP Backend
┌─────────────────────────────────┐
│ WARP v1.1.0 (release_server:    │
│   type: local_http)             │
│                                 │
│ Auto-updater check...           │
│ • Cherche sur localhost:8080    │
│ • Trouve: 1.1.1 disponible      │
└─────────────────────────────────┘

        ↓ Installation...

PHASE 2: Mêmes Utilisateurs Migré vers GitHub
┌─────────────────────────────────┐
│ WARP v1.1.1 (release_server:    │
│   type: github)                 │
│                                 │
│ Auto-updater check...           │
│ • Cherche sur GitHub API        │
│ • Trouve: 1.1.2 disponible      │
└─────────────────────────────────┘

⚡ ZÉRO DOWNTIME - Les utilisateurs continuen normalement!
   Les anciens utilisateurs reçoivent update vers config GitHub
```

---

## Ajouter un Nouveau Backend (Exemple: S3)

```python
# Dans src/core/updater.py

class S3Provider(ReleaseProvider):
    """Provider pour AWS S3"""
    
    def __init__(self, config):
        self.bucket = config.get('bucket')
        self.region = config.get('region')
        # AWS setup...
    
    def get_latest_release(self):
        # Télécharger manifest.json depuis S3
        # Parser et retourner release info
        pass
    
    def download_release(self, url, destination):
        # Télécharger depuis S3
        # Sauvegarder dans destination
        pass

# Dans WARPUpdater._init_provider():
elif backend_type == 's3':
    return S3Provider(release_config)

# C'EST TOUT! ✓ Fini!
```

C'est grâce à la classe abstraite `ReleaseProvider` que c'est si simple!

---

## Flux d'Urgence - Downgrader une Version

Situation: v1.1.1 a un bug critique!

```json
manifest.json:
{
  "latest_version": "1.1.0",  // ← Revert à 1.1.0
  "releases": {
    "1.1.0": { url: "..." },   // ← Client 1.1.1 downgrade automatique
    "1.1.1": { url: "..." }    // ← Gardé pour historique
  }
}
```

Utilisateurs sur v1.1.1:
- Auto-updater détecte: 1.1.0 < 1.1.1 (pas update nécessaire)
- **Mais** vous pouvez forcer downgrade en modifiant la logique

---

Fin du document architecture. La flexibilité est totale! 🚀

