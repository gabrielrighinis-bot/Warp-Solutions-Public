# Guide des Backends de Mise Ã  Jour - WARP

## Vue d'ensemble

Le systÃ¨me d'auto-update de WARP est **complÃ¨tement flexible** et supporte plusieurs backends (serveurs de releases). Vous pouvez changer de backend Ã  tout moment sans modifier le code de l'application.

---

## Configuration Rapide

Tous les backends se configurent dans `config.json` sous la clÃ© `release_server`:

```json
{
  "auto_update_enabled": true,
  "check_update_interval_seconds": 3600,
  "release_server": {
    "type": "local_http",
    "url": "http://localhost:8080/releases",
    "manifest_path": "manifest.json"
  }
}
```

---

## Option 1: Serveur HTTP Local (DÃ©veloppement)

### Configuration

```json
{
  "release_server": {
    "type": "local_http",
    "url": "http://localhost:8080/releases",
    "manifest_path": "manifest.json"
  }
}
```

### Structure du Serveur

Sur votre serveur HTTP local, organisez les fichiers ainsi:

```
/releases/
  â”œâ”€â”€ manifest.json
  â”œâ”€â”€ WARP-setup-1.1.1.exe
  â”œâ”€â”€ WARP-setup-1.1.2.exe
  â””â”€â”€ ...
```

### Format de manifest.json

```json
{
  "latest_version": "1.1.1",
  "releases": {
    "1.1.1": {
      "url": "http://localhost:8080/releases/WARP-setup-1.1.1.exe",
      "sha256": "a3f5c2b8f9d1e4c7a9b2d5f8e1a4c7b9d2e5f8a1b4c7d0e3f6a9b2c5d8e1f4",
      "notes": "Bugfixes et UI improvements",
      "date": "2026-05-06"
    }
  }
}
```

### Lancer le Serveur Local

**Python HTTP Server (simple):**

```bash
cd /releases
python -m http.server 8080
```

**Nginx (production local):**

```nginx
server {
    listen 8080;
    server_name localhost;
    
    location /releases/ {
        alWARP /path/to/releases/;
        autoindex on;
    }
}
```

**Avantages:**
- âœ… ZÃ©ro dÃ©pendances externes
- âœ… ContrÃ´le total
- âœ… Parfait pour tester les updates
- âœ… Peut tourner sur n'importe quelle machine

**InconvÃ©nients:**
- âŒ Pas accessible par d'autres utilisateurs sans VPN/tunnel
- âŒ Vous devez gÃ©rer le serveur

---

## Option 2: GitHub Releases (Production)

### Configuration

```json
{
  "release_server": {
    "type": "github",
    "repo": "votre-org/WARP",
    "token": ""
  }
}
```

### Utilisation

1. **CrÃ©er un repository GitHub** (public ou privÃ©)
2. **CrÃ©er des releases** avec des tags SemVer:

```bash
git tag v1.1.1
git push origin v1.1.1
```

3. **Upload le setup .exe** sur la release GitHub
4. WARP dÃ©tecte automatiquement la nouvelle version

### Avec Token GitHub (optionnel)

Pour Ã©viter les limites de rate limiting:

```json
{
  "release_server": {
    "type": "github",
    "repo": "votre-org/WARP",
    "token": "ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxx"
  }
}
```

GÃ©nÃ©rer un token:
- GitHub Settings â†’ Developer settings â†’ Personal access tokens â†’ Tokens (classic)
- Permissions requises: `public_repo` (pour public) ou `repo` (pour privÃ©)

**Avantages:**
- âœ… Gratuit et fiable
- âœ… Versionning intÃ©grÃ© avec Git
- âœ… Accessible mondialement
- âœ… Pas besoin de gÃ©rer un serveur
- âœ… Support privÃ©/public
- âœ… Professionnel

**InconvÃ©nients:**
- âŒ DÃ©pendance Ã  GitHub
- âŒ LÃ©gÃ¨rement plus lent que local

---

## Option 3: GitLab Releases (Alternative)

### Configuration

```json
{
  "release_server": {
    "type": "gitlab",
    "domain": "gitlab.com",
    "project_id": "12345",
    "token": ""
  }
}
```

**Trouver le project_id:**
```bash
curl https://gitlab.com/api/v4/projects/your-org%2FWARP
```

### Utilisation

Similaire Ã  GitHub:

```bash
git tag v1.1.1
git push origin v1.1.1
```

Upload le setup .exe sur la release GitLab.

**Avantages:**
- âœ… Self-hosted possible
- âœ… Plus de contrÃ´le de confidentialitÃ©
- âœ… Gratuit
- âœ… Alternative Ã  GitHub

**InconvÃ©nients:**
- âŒ Moins d'adoptants
- âŒ Moins de documentation

---

## Option 4: AWS S3 (Production Haute Performance)

### Configuration

```json
{
  "release_server": {
    "type": "s3",
    "bucket": "warp-releases",
    "region": "eu-west-1",
    "access_key": "AKIA...",
    "secret_key": "..."
  }
}
```

### Utilisation

1. **CrÃ©er un bucket S3** nommÃ© `warp-releases`
2. **Upload manifest.json et .exe** dans le bucket
3. WARP les rÃ©cupÃ¨re automatiquement

**Avantages:**
- âœ… Ultra-fiable et scalable
- âœ… AccÃ¨s mondial rapide (CDN)
- âœ… Monitoring inclus
- âœ… TrÃ¨s performant

**InconvÃ©nients:**
- âŒ CoÃ»t par tÃ©lÃ©chargement (~0.01â‚¬/GB)
- âŒ Configuration plus complexe
- âŒ NÃ©cessite compte AWS

---

## Migrer d'un Backend Ã  un Autre

### ScÃ©nario: Du Local HTTP vers GitHub

**Avant:**
```json
{
  "release_server": {
    "type": "local_http",
    "url": "http://localhost:8080/releases"
  }
}
```

**AprÃ¨s:**
```json
{
  "release_server": {
    "type": "github",
    "repo": "votre-org/WARP",
    "token": ""
  }
}
```

**Ã‰tapes:**
1. âœ… CrÃ©er un repository GitHub nommÃ© `WARP`
2. âœ… Upload les releases existantes sur GitHub
3. âœ… Modifier `config.json`
4. âœ… Recompiler WARP.exe
5. âœ… CrÃ©er setup-1.1.1 et uploader sur GitHub
6. âœ… Les utilisateurs sont notifiÃ©s auto-update

### ZÃ©ro Downtime!

Les utilisateurs **existants** continueront Ã  essayer le backend `local_http` jusqu'Ã  ce qu'ils reÃ§oivent une mise Ã  jour. Une fois qu'ils install la new version, ils utiliseront `github`.

---

## CrÃ©er le Manifest pour Votre Backend

### Format Standard

```json
{
  "latest_version": "1.1.1",
  "releases": {
    "1.1.1": {
      "url": "https://your-server.com/releases/WARP-setup-1.1.1.exe",
      "sha256": "a3f5c2b8f9d1e4c7a9b2d5f8e1a4c7b9d2e5f8a1b4c7d0e3f6a9b2c5d8e1f4",
      "notes": "Notes de version en franÃ§ais ou anglais",
      "date": "2026-05-06"
    },
    "1.1.0": {
      "url": "https://your-server.com/releases/WARP-setup-1.1.0.exe",
      "sha256": "...",
      "notes": "Version prÃ©cÃ©dente",
      "date": "2026-05-05"
    }
  }
}
```

### Calculer le SHA256

```bash
# Windows (PowerShell)
Get-FileHash -Path "WARP-setup-1.1.1.exe" -Algorithm SHA256

# Linux/macOS
sha256sum WARP-setup-1.1.1.exe
```

---

## Recommandations

### Pour Commencer (DÃ©veloppement)

âžœ **Local HTTP Server**
- Tester rapidement les mises Ã  jour
- Pas de dÃ©pendances externes
- Migrer vers GitHub plus tard

### Pour Utilisateurs Restreints (Ã‰quipe Interne)

âžœ **GitHub PrivÃ© ou GitLab**
- ContrÃ´le d'accÃ¨s
- Versioning avec Git
- Pas de frais

### Pour Production (Utilisateurs Publics)

âžœ **GitHub Public ou GitLab**
- Gratuit et fiable
- Professionnel
- Accessible mondialement

### Pour Ultra-Performance (Milliers d'Utilisateurs)

âžœ **AWS S3 + CloudFront**
- CDN global
- TrÃ¨s rapide
- CoÃ»t petit

---

## DÃ©pannage

### "Pas de nouvelle version dÃ©tectÃ©e"

VÃ©rifier:
1. `auto_update_enabled: true` dans config.json
2. Version dans manifest.json > version locale
3. URL manifest.json accessible (tester: `curl http://votre-url/manifest.json`)
4. Format JSON valide du manifest

### "TÃ©lÃ©chargement Ã©choue"

VÃ©rifier:
1. URL du .exe dans manifest.json est correcte
2. Fichier .exe existe sur le serveur
3. Pas de firewall bloquant le tÃ©lÃ©chargement
4. Logs dans `~/.local/WARP/update.log` (Windows) ou `~/Library/Application Support/WARP/update.log` (macOS)

### "Checksum invalide"

VÃ©rifier:
1. SHA256 dans manifest.json est correct
2. Fichier .exe n'a pas Ã©tÃ© corrompu en upload
3. Recalculer: `sha256sum WARP-setup-1.1.1.exe`

---

## Questions FrÃ©quentes

**Q: Puis-je avoir plusieurs backends en parallÃ¨le?**
A: Non actuellement, mais vous pouvez changer dans config.json et forcer un update.

**Q: Les donnÃ©es utilisateur sont-elles sauvegardÃ©es pendant l'update?**
A: Oui, l'installer NSIS prÃ©serve les dossiers de donnÃ©es.

**Q: Puis-je tester sans dÃ©ployer rÃ©ellement?**
A: Oui, utilisez le Local HTTP Server pour tester avant GitHub.

**Q: Comment forcer une update immÃ©diate?**
A: RÃ©duire `check_update_interval_seconds` Ã  60 (1 minute) temporairement dans config.json.

---

Fin du guide. Bon dÃ©ploiement!

