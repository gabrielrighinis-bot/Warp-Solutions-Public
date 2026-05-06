# Guide des Backends de Mise à Jour - WARP

## Vue d'ensemble

Le système d'auto-update de WARP est **complètement flexible** et supporte plusieurs backends (serveurs de releases). Vous pouvez changer de backend à tout moment sans modifier le code de l'application.

---

## Configuration Rapide

Tous les backends se configurent dans `config.json` sous la clé `release_server`:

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

## Option 1: Serveur HTTP Local (Développement)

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
  ├── manifest.json
  ├── WARP-setup-1.1.1.exe
  ├── WARP-setup-1.1.2.exe
  └── ...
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
- ✅ Zéro dépendances externes
- ✅ Contrôle total
- ✅ Parfait pour tester les updates
- ✅ Peut tourner sur n'importe quelle machine

**Inconvénients:**
- ❌ Pas accessible par d'autres utilisateurs sans VPN/tunnel
- ❌ Vous devez gérer le serveur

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

1. **Créer un repository GitHub** (public ou privé)
2. **Créer des releases** avec des tags SemVer:

```bash
git tag v1.1.1
git push origin v1.1.1
```

3. **Upload le setup .exe** sur la release GitHub
4. WARP détecte automatiquement la nouvelle version

### Avec Token GitHub (optionnel)

Pour éviter les limites de rate limiting:

```json
{
  "release_server": {
    "type": "github",
    "repo": "votre-org/WARP",
    "token": "ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxx"
  }
}
```

Générer un token:
- GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
- Permissions requises: `public_repo` (pour public) ou `repo` (pour privé)

**Avantages:**
- ✅ Gratuit et fiable
- ✅ Versionning intégré avec Git
- ✅ Accessible mondialement
- ✅ Pas besoin de gérer un serveur
- ✅ Support privé/public
- ✅ Professionnel

**Inconvénients:**
- ❌ Dépendance à GitHub
- ❌ Légèrement plus lent que local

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

Similaire à GitHub:

```bash
git tag v1.1.1
git push origin v1.1.1
```

Upload le setup .exe sur la release GitLab.

**Avantages:**
- ✅ Self-hosted possible
- ✅ Plus de contrôle de confidentialité
- ✅ Gratuit
- ✅ Alternative à GitHub

**Inconvénients:**
- ❌ Moins d'adoptants
- ❌ Moins de documentation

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

1. **Créer un bucket S3** nommé `warp-releases`
2. **Upload manifest.json et .exe** dans le bucket
3. WARP les récupère automatiquement

**Avantages:**
- ✅ Ultra-fiable et scalable
- ✅ Accès mondial rapide (CDN)
- ✅ Monitoring inclus
- ✅ Très performant

**Inconvénients:**
- ❌ Coût par téléchargement (~0.01€/GB)
- ❌ Configuration plus complexe
- ❌ Nécessite compte AWS

---

## Migrer d'un Backend à un Autre

### Scénario: Du Local HTTP vers GitHub

**Avant:**
```json
{
  "release_server": {
    "type": "local_http",
    "url": "http://localhost:8080/releases"
  }
}
```

**Après:**
```json
{
  "release_server": {
    "type": "github",
    "repo": "votre-org/WARP",
    "token": ""
  }
}
```

**Étapes:**
1. ✅ Créer un repository GitHub nommé `WARP`
2. ✅ Upload les releases existantes sur GitHub
3. ✅ Modifier `config.json`
4. ✅ Recompiler WARP.exe
5. ✅ Créer setup-1.1.1 et uploader sur GitHub
6. ✅ Les utilisateurs sont notifiés auto-update

### Zéro Downtime!

Les utilisateurs **existants** continueront à essayer le backend `local_http` jusqu'à ce qu'ils reçoivent une mise à jour. Une fois qu'ils install la new version, ils utiliseront `github`.

---

## Créer le Manifest pour Votre Backend

### Format Standard

```json
{
  "latest_version": "1.1.1",
  "releases": {
    "1.1.1": {
      "url": "https://your-server.com/releases/WARP-setup-1.1.1.exe",
      "sha256": "a3f5c2b8f9d1e4c7a9b2d5f8e1a4c7b9d2e5f8a1b4c7d0e3f6a9b2c5d8e1f4",
      "notes": "Notes de version en français ou anglais",
      "date": "2026-05-06"
    },
    "1.1.0": {
      "url": "https://your-server.com/releases/WARP-setup-1.1.0.exe",
      "sha256": "...",
      "notes": "Version précédente",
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

### Pour Commencer (Développement)

➜ **Local HTTP Server**
- Tester rapidement les mises à jour
- Pas de dépendances externes
- Migrer vers GitHub plus tard

### Pour Utilisateurs Restreints (Équipe Interne)

➜ **GitHub Privé ou GitLab**
- Contrôle d'accès
- Versioning avec Git
- Pas de frais

### Pour Production (Utilisateurs Publics)

➜ **GitHub Public ou GitLab**
- Gratuit et fiable
- Professionnel
- Accessible mondialement

### Pour Ultra-Performance (Milliers d'Utilisateurs)

➜ **AWS S3 + CloudFront**
- CDN global
- Très rapide
- Coût petit

---

## Dépannage

### "Pas de nouvelle version détectée"

Vérifier:
1. `auto_update_enabled: true` dans config.json
2. Version dans manifest.json > version locale
3. URL manifest.json accessible (tester: `curl http://votre-url/manifest.json`)
4. Format JSON valide du manifest

### "Téléchargement échoue"

Vérifier:
1. URL du .exe dans manifest.json est correcte
2. Fichier .exe existe sur le serveur
3. Pas de firewall bloquant le téléchargement
4. Logs dans `~/.local/WARP/update.log` (Windows) ou `~/Library/Application Support/WARP/update.log` (macOS)

### "Checksum invalide"

Vérifier:
1. SHA256 dans manifest.json est correct
2. Fichier .exe n'a pas été corrompu en upload
3. Recalculer: `sha256sum WARP-setup-1.1.1.exe`

---

## Questions Fréquentes

**Q: Puis-je avoir plusieurs backends en parallèle?**
A: Non actuellement, mais vous pouvez changer dans config.json et forcer un update.

**Q: Les données utilisateur sont-elles sauvegardées pendant l'update?**
A: Oui, l'installer NSIS préserve les dossiers de données.

**Q: Puis-je tester sans déployer réellement?**
A: Oui, utilisez le Local HTTP Server pour tester avant GitHub.

**Q: Comment forcer une update immédiate?**
A: Réduire `check_update_interval_seconds` à 60 (1 minute) temporairement dans config.json.

---

Fin du guide. Bon déploiement!

