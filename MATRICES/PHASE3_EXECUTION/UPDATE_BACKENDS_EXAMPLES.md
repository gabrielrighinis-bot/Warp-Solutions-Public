# Exemples de Configuration - Backends de Mise à Jour

## 1. LOCAL HTTP SERVER (Développement)

### config.json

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

```
C:\releases\
  ├── manifest.json
  ├── WARP-setup-1.1.1.exe
  ├── WARP-setup-1.1.0.exe
```

### Démarrer le Serveur (Windows PowerShell)

```powershell
cd C:\releases
python -m http.server 8080
```

Ou avec WSL/Linux:

```bash
cd ~/releases
python3 -m http.server 8080
```

### manifest.json Exemple

```json
{
  "latest_version": "1.1.1",
  "releases": {
    "1.1.1": {
      "url": "http://localhost:8080/releases/WARP-setup-1.1.1.exe",
      "sha256": "a3f5c2b8f9d1e4c7a9b2d5f8e1a4c7b9d2e5f8a1b4c7d0e3f6a9b2c5d8e1f4",
      "notes": "Version 1.1.1 - Bugfixes UI",
      "date": "2026-05-06"
    },
    "1.1.0": {
      "url": "http://localhost:8080/releases/WARP-setup-1.1.0.exe",
      "sha256": "b4f6d3c9e2a5f8b1d4e7a0c3f6i9b2d5e8f1a4b7c0d3e6f9a2b5c8d1e4f7",
      "notes": "Version 1.1.0 - PHASE3",
      "date": "2026-05-05"
    }
  }
}
```

### Tester Localement

```bash
# Vérifier que le serveur fonctionne
curl http://localhost:8080/releases/manifest.json

# Résultat attendu:
# {"latest_version": "1.1.1", ...}
```

---

## 2. GITHUB RELEASES (Production)

### Étape 1: Créer le Repository

```bash
# Créer sur https://github.com/new
# Repository name: WARP
# Description: "I Am Speed - Desktop Application"
# Visibility: Private (ou Public)
```

### config.json

```json
{
  "release_server": {
    "type": "github",
    "repo": "votre-username/WARP",
    "token": ""
  }
}
```

### Étape 2: Créer une Release

```bash
# Cloner le repo
git clone https://github.com/votre-username/WARP.git
cd WARP

# Créer un tag
git tag v1.1.1
git push origin v1.1.1

# Sur GitHub.com:
# - Aller à Releases
# - "Create a new release"
# - Tag: v1.1.1
# - Title: "Version 1.1.1 - UI Bugfixes"
# - Description: "- Fixed button colors\n- Improved performance"
# - Upload Binary: WARP-setup-1.1.1.exe
# - "Publish release"
```

### Avec Token (Optionnel)

Si vous voulez augmenter les limites de rate limiting:

```bash
# 1. Créer le token sur GitHub
# GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
# Permissions: repo (pour privé) ou public_repo (pour public)

# 2. Copier le token et l'ajouter dans config.json
{
  "release_server": {
    "type": "github",
    "repo": "votre-username/WARP",
    "token": "ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
  }
}
```

### Tester

```bash
# Vérifier que l'API GitHub fonctionne
curl https://api.github.com/repos/votre-username/WARP/releases/latest

# Résultat: Info de la dernière release
```

---

## 3. GITLAB RELEASES (Alternative)

### config.json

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

### Trouver le Project ID

```bash
# Remplacer your-org et WARP
curl https://gitlab.com/api/v4/projects/your-org%2FWARP

# Résultat JSON contient le "id"
# Copier ce numéro dans project_id
```

### Créer une Release

```bash
# Cloner le repo
git clone https://gitlab.com/votre-org/WARP.git
cd WARP

# Créer un tag
git tag v1.1.1
git push origin v1.1.1

# Sur GitLab.com:
# - Aller à Releases
# - "New release"
# - Tag: v1.1.1
# - Title: "Version 1.1.1"
# - Description: "..."
# - Upload Release asset: WARP-setup-1.1.1.exe
# - "Create release"
```

---

## 4. VPS NGINX (Production Professionnelle)

### config.json

```json
{
  "release_server": {
    "type": "local_http",
    "url": "https://releases.votre-domaine.com",
    "manifest_path": "manifest.json"
  }
}
```

### Setup Nginx

```bash
# SSH vers votre VPS
ssh user@votre-vps.com

# Créer le dossier de releases
mkdir -p /var/www/releases
cd /var/www/releases

# Upload WARP-setup-1.1.1.exe et manifest.json
# (scp ou via FTP)

# Configurer Nginx
sudo nano /etc/nginx/sites-available/releases
```

### Configuration Nginx

```nginx
server {
    listen 443 ssl http2;
    server_name releases.votre-domaine.com;

    ssl_certificate /etc/letsencrypt/live/releases.votre-domaine.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/releases.votre-domaine.com/privkey.pem;

    root /var/www/releases;

    location / {
        autoindex on;
        
        # CORS headers (optionnel, mais recommandé)
        add_header 'Access-Control-Allow-Origin' '*';
        add_header 'Access-Control-Allow-Methods' 'GET, HEAD, OPTIONS';
    }

    # Caching
    location ~* \.exe$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location = /manifest.json {
        expires 1h;
        add_header Cache-Control "public";
    }
}

server {
    listen 80;
    server_name releases.votre-domaine.com;
    return 301 https://$server_name$request_uri;
}
```

### Activer la Configuration

```bash
sudo ln -s /etc/nginx/sites-available/releases /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Installer certificat SSL (Let's Encrypt)
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d releases.votre-domaine.com
```

### Déployer les Releases

```bash
# Sur votre machine locale
scp WARP-setup-1.1.1.exe user@votre-vps.com:/var/www/releases/
scp manifest.json user@votre-vps.com:/var/www/releases/

# Vérifier
curl https://releases.votre-domaine.com/manifest.json
```

---

## 5. AWS S3 (Production Haute Performance)

### config.json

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

### Setup AWS S3

```bash
# 1. Créer un bucket S3
# AWS Console → S3 → Create bucket
# Name: warp-releases
# Region: eu-west-1 (ou autre)
# Public access: Block all (IMPORTANT!)

# 2. Créer un IAM user
# AWS Console → IAM → Users → Add user
# Name: warp-deployer
# Access type: Programmatic access
# Permissions: AmazonS3FullAccess

# 3. Télécharger les credentials
# (Access Key ID, Secret Access Key)

# 4. Configurer AWS CLI
aws configure
# AWS Access Key ID: AKIA...
# AWS Secret Access Key: ...
# Default region: eu-west-1

# 5. Upload les releases
aws s3 cp WARP-setup-1.1.1.exe s3://warp-releases/
aws s3 cp manifest.json s3://warp-releases/

# 6. Rendre public (optionnel)
aws s3api put-object-acl --bucket warp-releases --key manifest.json --acl public-read
```

### Bucket Policy (Accès Public)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::warp-releases/*"
    }
  ]
}
```

### URL du Manifest

```
https://s3.eu-west-1.amazonaws.com/warp-releases/manifest.json
ou
https://warp-releases.s3.eu-west-1.amazonaws.com/manifest.json
```

---

## Bonus: Script d'Automatisation (Batch Windows)

Créer un fichier `deploy_release.bat`:

```batch
@echo off
REM Script de déploiement de release

set VERSION=1.1.1
set SERVER_TYPE=local_http
set SERVER_URL=http://localhost:8080/releases

REM Calculer SHA256
for /f "tokens=*" %%A in ('powershell -Command "Get-FileHash -Path 'WARP-setup-%VERSION%.exe' -Algorithm SHA256 | Select-Object -ExpandProperty Hash"') do set SHA256=%%A

REM Créer manifest.json
(
  echo {
  echo   "latest_version": "%VERSION%",
  echo   "releases": {
  echo     "%VERSION%": {
  echo       "url": "%SERVER_URL%/WARP-setup-%VERSION%.exe",
  echo       "sha256": "%SHA256%",
  echo       "notes": "Version %VERSION% - Bugfixes",
  echo       "date": "%date%"
  echo     }
  echo   }
  echo }
) > manifest.json

echo Manifest créé:
type manifest.json

echo.
echo Version déployable: %VERSION%
echo SHA256: %SHA256%
echo.
echo Prochaines étapes:
echo 1. Copier WARP-setup-%VERSION%.exe vers le serveur de releases
echo 2. Copier manifest.json vers le serveur de releases
echo 3. Tester: curl http://localhost:8080/releases/manifest.json
```

---

## Résumé Rapide

| Backend | Développement | Production | Coût | Facilité |
|---------|---|---|---|---|
| Local HTTP | ⭐⭐⭐⭐⭐ | ❌ | 0€ | ⭐⭐⭐⭐⭐ |
| GitHub | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 0€ | ⭐⭐⭐⭐ |
| GitLab | ⭐⭐⭐ | ⭐⭐⭐⭐ | 0€ | ⭐⭐⭐⭐ |
| VPS Nginx | ⭐⭐ | ⭐⭐⭐⭐ | 5-20€/mois | ⭐⭐⭐ |
| AWS S3 | ⭐ | ⭐⭐⭐⭐⭐ | 0.01€/GB | ⭐⭐ |

**Recommandation:** Commencer avec **Local HTTP**, migrer vers **GitHub** pour production.
