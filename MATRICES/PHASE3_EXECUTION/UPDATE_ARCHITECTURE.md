# Architecture d'Auto-Update WARP - Flux Visuel

## Architecture GÃ©nÃ©rale

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚                          WARP EXECUTABLE                            â”‚
â”‚  (WARP.exe ou Interface CustomTkinter)                              â”‚
â”‚                                                                      â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”   â”‚
â”‚  â”‚ src/core/updater.py - WARPUpdater                           â”‚   â”‚
â”‚  â”‚                                                             â”‚   â”‚
â”‚  â”‚  1. Charge config/config.json                              â”‚   â”‚
â”‚  â”‚  2. Initialise un ReleaseProvider selon le type            â”‚   â”‚
â”‚  â”‚  3. check_for_updates()                                    â”‚   â”‚
â”‚  â”‚  4. download_update()                                      â”‚   â”‚
â”‚  â”‚  5. install_update()                                       â”‚   â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜   â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚
                                    â”‚ config.json
                                    â”‚ release_server.type
                                    â–¼
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚              ReleaseProvider (Classe Abstraite)                     â”‚
â”‚                                                                      â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”      â”‚
â”‚  â”‚ LocalHTTPProvider                    [DÃ‰PLOYÃ‰ âœ…]       â”‚      â”‚
â”‚  â”‚ - Serveur HTTP local / VPS / Nginx                      â”‚      â”‚
â”‚  â”‚ - URL: http://localhost:8080/releases                   â”‚      â”‚
â”‚  â”‚ - Format: manifest.json                                 â”‚      â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜      â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”      â”‚
â”‚  â”‚ GitHubProvider                       [DÃ‰PLOYÃ‰ âœ…]       â”‚      â”‚
â”‚  â”‚ - GitHub Releases                                       â”‚      â”‚
â”‚  â”‚ - API: https://api.github.com/repos/.../releases        â”‚      â”‚
â”‚  â”‚ - Support de tokens personnels                          â”‚      â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜      â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”      â”‚
â”‚  â”‚ GitLabProvider                       [DÃ‰PLOYÃ‰ âœ…]       â”‚      â”‚
â”‚  â”‚ - GitLab Releases (gitlab.com ou self-hosted)           â”‚      â”‚
â”‚  â”‚ - API: https://gitlab.com/api/v4/projects/.../releases  â”‚      â”‚
â”‚  â”‚ - Support de tokens personnels                          â”‚      â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜      â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”      â”‚
â”‚  â”‚ S3Provider                           [FACILE Ã€ AJOUTER]  â”‚      â”‚
â”‚  â”‚ - AWS S3 Bucket                                         â”‚      â”‚
â”‚  â”‚ - Format: manifest.json dans S3                         â”‚      â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜      â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚
                                    â”‚ SÃ©lectionne Provider
                                    â”‚ basÃ© sur type
                                    â–¼
                        â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                        â”‚             â”‚         â”‚         â”‚
                        â–¼             â–¼         â–¼         â–¼
                    HTTP LOCAL    GITHUB    GITLAB      S3
                    localhost     API       API        Bucket
                    :8080                            Storage
```

---

## Flux de VÃ©rification d'Update

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚  WARP LancÃ© (every 1h)       â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
               â”‚
               â–¼
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ WARPUpdater.check_for_updates()â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
               â”‚
               â”œâ”€ Charge config.json
               â”œâ”€ Lit release_server.type
               â”‚
               â–¼
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ Initialise ReleaseProvider       â”‚
â”‚ (LocalHTTP / GitHub / GitLab)    â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
               â”‚
               â–¼
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ get_latest_release()             â”‚
â”‚                                  â”‚
â”‚ â€¢ HTTP: GET manifest.json        â”‚
â”‚ â€¢ GitHub: GET /releases/latest   â”‚
â”‚ â€¢ GitLab: GET /releases (top 1)  â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
               â”‚
               â–¼
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ Compare Versions                 â”‚
â”‚                                  â”‚
â”‚ Local:   app_version = "1.1.0"   â”‚
â”‚ Remote:  latest_version = "1.1.1"â”‚
â”‚ RÃ©sultat: 1.1.1 > 1.1.0 âœ“       â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
               â”‚
        â”Œâ”€â”€â”€â”€â”€â”€â”´â”€â”€â”€â”€â”€â”€â”
        â”‚             â”‚
        â–¼             â–¼
    YES (Update)   NO (Skip)
        â”‚             â”‚
        â–¼             â”‚
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”    â”‚
â”‚ Download:      â”‚    â”‚
â”‚ WARP-setup.exe â”‚    â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”˜    â”‚
         â”‚            â”‚
         â–¼            â”‚
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”    â”‚
â”‚ Notify User    â”‚    â”‚
â”‚ "Update ready?"â”‚    â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”˜    â”‚
         â”‚            â”‚
    â”Œâ”€â”€â”€â”€â”´â”€â”€â”€â”€â”       â”‚
    â”‚          â”‚       â”‚
    â–¼          â–¼       â”‚
  YES  NO      â”‚       â”‚
    â”‚  â”‚       â”‚       â”‚
    â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”¤
    â”‚          â”‚       â”‚
    â–¼          â–¼       â–¼
 Install    Skip    Done
```

---

## Flux de DÃ©ploiement d'Update

```
DÃ‰VELOPPEUR (Vous)
â”œâ”€ Modification Code
â”œâ”€ Bump Version (1.1.0 â†’ 1.1.1)
â”œâ”€ Recompile PyInstaller
â”œâ”€ Build Installer NSIS
â”‚
â””â”€ Upload sur Serveur
   â””â”€ manifest.json: latest_version = "1.1.1"
   â””â”€ WARP-setup-1.1.1.exe (accessible)
   â””â”€ VÃ©rifier SHA256

                    â†“â†“â†“ TIME PASSES â†“â†“â†“

UTILISATEUR (Client)
â”œâ”€ Ouvre WARP.exe v1.1.0
â”‚
â”œâ”€ Auto-updater check (toutes les heures)
â”‚  â””â”€ DÃ©tecte: 1.1.1 disponible!
â”‚
â”œâ”€ Popup: "Nouvelle version. Installer?"
â”‚
â”œâ”€ Utilisateur clique "Oui"
â”‚
â”œâ”€ TÃ©lÃ©charger WARP-setup-1.1.1.exe
â”‚  â””â”€ Valider SHA256
â”‚
â”œâ”€ ExÃ©cuter installer silencieusement
â”‚  â””â”€ PrÃ©server donnÃ©es utilisateur
â”‚
â”œâ”€ WARP.exe v1.1.1 redÃ©marre
â”‚
â””â”€ âœ… Utilisateur voit les changements!
```

---

## Structure de Fichiers - config.json

```json
{
  // Application
  "app_name": "WARP",
  "app_version": "1.1.0-PHASE3",  // â† Bumper pour nouvelle version
  
  // Auto-Update Configuration
  "auto_update_enabled": true,
  "check_update_interval_seconds": 3600,  // â† Peut modifier pour tests (60 = 1 min)
  
  // Release Server Configuration
  // â–¼ CHANGER LE TYPE ICI POUR MIGRER Ã€ UN AUTRE BACKEND â–¼
  "release_server": {
    "type": "local_http",  // â† OPTIONS: local_http, github, gitlab, s3
    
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
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ WARP v1.1.0 (release_server:    â”‚
â”‚   type: local_http)             â”‚
â”‚                                 â”‚
â”‚ Auto-updater check...           â”‚
â”‚ â€¢ Cherche sur localhost:8080    â”‚
â”‚ â€¢ Trouve: 1.1.1 disponible      â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜

        â†“ Installation...

PHASE 2: MÃªmes Utilisateurs MigrÃ© vers GitHub
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ WARP v1.1.1 (release_server:    â”‚
â”‚   type: github)                 â”‚
â”‚                                 â”‚
â”‚ Auto-updater check...           â”‚
â”‚ â€¢ Cherche sur GitHub API        â”‚
â”‚ â€¢ Trouve: 1.1.2 disponible      â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜

âš¡ ZÃ‰RO DOWNTIME - Les utilisateurs continuen normalement!
   Les anciens utilisateurs reÃ§oivent update vers config GitHub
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
        # TÃ©lÃ©charger manifest.json depuis S3
        # Parser et retourner release info
        pass
    
    def download_release(self, url, destination):
        # TÃ©lÃ©charger depuis S3
        # Sauvegarder dans destination
        pass

# Dans WARPUpdater._init_provider():
elif backend_type == 's3':
    return S3Provider(release_config)

# C'EST TOUT! âœ“ Fini!
```

C'est grÃ¢ce Ã  la classe abstraite `ReleaseProvider` que c'est si simple!

---

## Flux d'Urgence - Downgrader une Version

Situation: v1.1.1 a un bug critique!

```json
manifest.json:
{
  "latest_version": "1.1.0",  // â† Revert Ã  1.1.0
  "releases": {
    "1.1.0": { url: "..." },   // â† Client 1.1.1 downgrade automatique
    "1.1.1": { url: "..." }    // â† GardÃ© pour historique
  }
}
```

Utilisateurs sur v1.1.1:
- Auto-updater dÃ©tecte: 1.1.0 < 1.1.1 (pas update nÃ©cessaire)
- **Mais** vous pouvez forcer downgrade en modifiant la logique

---

Fin du document architecture. La flexibilitÃ© est totale! ðŸš€

