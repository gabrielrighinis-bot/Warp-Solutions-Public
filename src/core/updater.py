# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
Système d'auto-update pour WARP (I Am Speed)
Vérifie les nouvelles versions sur le serveur de releases et télécharge/installe automatiquement
Support de multiples backends: Local HTTP, GitHub, GitLab, AWS S3, etc.
"""

import os
import sys
import json
import logging
import subprocess
import threading
import hashlib
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple, Any
from abc import ABC, abstractmethod
import requests
import time

# ============================================================================
# CONFIGURATION DU LOGGING
# ============================================================================

def setup_logging() -> logging.Logger:
    """Configure le système de logging"""
    # Créer le dossier de logs s'il n'existe pas
    if sys.platform == "win32":
        log_dir = Path.home() / "AppData" / "Local" / "WARP"
    else:  # macOS/Linux
        log_dir = Path.home() / "Library" / "Application Support" / "WARP"
    
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / "update.log"
    
    # Configurer le logger
    logger = logging.getLogger("WARP_Updater")
    logger.setLevel(logging.DEBUG)
    
    # Handler fichier
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setLevel(logging.DEBUG)
    
    # Formatter
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    fh.setFormatter(formatter)
    
    logger.addHandler(fh)
    
    return logger

logger = setup_logging()

# ============================================================================
# CLASSES ABSTRAITES - RELEASE PROVIDERS (Backends flexibles)
# ============================================================================

class ReleaseProvider(ABC):
    """Interface abstraite pour les fournisseurs de releases"""
    
    @abstractmethod
    def get_latest_release(self) -> Optional[Dict[str, Any]]:
        """Récupère la dernière release disponible
        
        Retourne:
            {
                'version': '1.1.1',
                'url': 'https://...',
                'sha256': 'abc123...',
                'notes': 'Notes de version',
                'date': '2026-05-06'
            }
        """
        pass
    
    @abstractmethod
    def download_release(self, url: str, destination: Path) -> bool:
        """Télécharge une release"""
        pass


class LocalHTTPProvider(ReleaseProvider):
    """Provider pour serveur HTTP local/VPS"""
    
    def __init__(self, config: Dict[str, Any]):
        self.base_url = config.get('url', 'http://localhost:8080/releases')
        self.manifest_path = config.get('manifest_path', 'manifest.json')
        self.full_url = f"{self.base_url}/{self.manifest_path}".rstrip('/')
        logger.info(f"LocalHTTPProvider initialisé: {self.full_url}")
    
    def get_latest_release(self) -> Optional[Dict[str, Any]]:
        """Récupère la release depuis le serveur HTTP local"""
        try:
            response = requests.get(self.full_url, timeout=10)
            response.raise_for_status()
            manifest = response.json()
            
            latest_version = manifest.get('latest_version')
            release_info = manifest.get('releases', {}).get(latest_version, {})
            
            if release_info:
                # Compatibilité avec 2 formats de manifest:
                # 1) Ancien: release_info.url / release_info.sha256
                # 2) Nouveau: release_info.files.setup.{name, sha256}
                url = release_info.get('url')
                sha256 = release_info.get('sha256', '')
                files = release_info.get('files', {})
                setup_file = files.get('setup') if isinstance(files, dict) else None
                if not url and isinstance(setup_file, dict):
                    setup_name = setup_file.get('name', '')
                    if setup_name:
                        # URL absolue dérivée de base_url + nom du setup
                        url = f"{self.base_url.rstrip('/')}/{setup_name}"
                    sha256 = setup_file.get('sha256', sha256)
                return {
                    'version': latest_version,
                    'url': url,
                    'sha256': sha256,
                    'notes': release_info.get('notes', ''),
                    'date': release_info.get('date', '')
                }
        except Exception as e:
            logger.error(f"Erreur LocalHTTPProvider: {e}")
        return None
    
    def download_release(self, url: str, destination: Path) -> bool:
        """Télécharge depuis HTTP"""
        try:
            response = requests.get(url, timeout=300, stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            with open(destination, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size:
                            progress = (downloaded / total_size) * 100
                            logger.debug(f"Téléchargement: {progress:.1f}%")
            
            logger.info(f"Téléchargement réussi: {destination}")
            return True
        except Exception as e:
            logger.error(f"Erreur téléchargement: {e}")
            return False


class GitHubProvider(ReleaseProvider):
    """Provider pour GitHub Releases"""
    
    def __init__(self, config: Dict[str, Any]):
        self.repo = config.get('repo', '')  # format: 'owner/repo'
        self.token = config.get('token', '')  # optional for rate limits
        self.asset_pattern = config.get('asset_pattern', r'WARP-setup-.*\.exe')
        self.api_url = f"https://api.github.com/repos/{self.repo}/releases/latest"
        logger.info(f"GitHubProvider initialisé: {self.repo}")
    
    def _build_headers(self) -> Dict[str, str]:
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            # GitHub accepte "token XXX" et "Bearer XXX"; on garde le format token.
            headers["Authorization"] = f"token {self.token}"
        return headers
    
    def get_latest_release(self) -> Optional[Dict[str, Any]]:
        """Récupère la release depuis GitHub"""
        try:
            headers = self._build_headers()
            response = requests.get(self.api_url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Chercher le setup selon asset_pattern (plus robuste que .endswith('.exe'))
            pattern = re.compile(self.asset_pattern)
            setup_asset = None
            for asset in data.get('assets', []):
                name = asset.get('name', '')
                if pattern.match(name):
                    setup_asset = asset
                    break
            # Fallback: n'importe quel .exe si pattern non trouvé
            if not setup_asset:
                for asset in data.get('assets', []):
                    if asset.get('name', '').endswith('.exe'):
                        setup_asset = asset
                        break
            
            if setup_asset:
                return {
                    'version': data.get('tag_name', '').lstrip('v'),
                    'url': setup_asset['browser_download_url'],
                    'sha256': '',  # À implémenter selon GitHub
                    'notes': data.get('body', ''),
                    'date': data.get('published_at', '')
                }
        except Exception as e:
            logger.error(f"Erreur GitHubProvider: {e}")
        return None
    
    def download_release(self, url: str, destination: Path) -> bool:
        """Télécharge depuis GitHub"""
        try:
            headers = self._build_headers()
            response = requests.get(url, headers=headers, timeout=300, stream=True, allow_redirects=True)
            response.raise_for_status()
            
            with open(destination, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            logger.info(f"Téléchargement GitHub réussi: {destination}")
            return True
        except Exception as e:
            logger.error(f"Erreur téléchargement GitHub: {e}")
            return False


class GitLabProvider(ReleaseProvider):
    """Provider pour GitLab Releases"""
    
    def __init__(self, config: Dict[str, Any]):
        self.project_id = config.get('project_id', '')
        self.domain = config.get('domain', 'gitlab.com')
        self.token = config.get('token', '')
        self.api_url = f"https://{self.domain}/api/v4/projects/{self.project_id}/releases"
        logger.info(f"GitLabProvider initialisé: {self.api_url}")
    
    def get_latest_release(self) -> Optional[Dict[str, Any]]:
        """Récupère la release depuis GitLab"""
        try:
            headers = {}
            if self.token:
                headers['PRIVATE-TOKEN'] = self.token
            
            response = requests.get(f"{self.api_url}?per_page=1", headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data and len(data) > 0:
                release = data[0]
                # Chercher le setup .exe dans les assets
                setup_link = None
                for link in release.get('assets', {}).get('links', []):
                    if link['name'].endswith('.exe'):
                        setup_link = link['direct_asset_url']
                        break
                
                if setup_link:
                    return {
                        'version': release.get('tag_name', '').lstrip('v'),
                        'url': setup_link,
                        'sha256': '',
                        'notes': release.get('description', ''),
                        'date': release.get('released_at', '')
                    }
        except Exception as e:
            logger.error(f"Erreur GitLabProvider: {e}")
        return None
    
    def download_release(self, url: str, destination: Path) -> bool:
        """Télécharge depuis GitLab"""
        try:
            response = requests.get(url, timeout=300, stream=True)
            response.raise_for_status()
            
            with open(destination, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            logger.info(f"Téléchargement GitLab réussi: {destination}")
            return True
        except Exception as e:
            logger.error(f"Erreur téléchargement GitLab: {e}")
            return False


# ============================================================================
# CLASSE UPDATER (Maintenant agnostique du backend)
# ============================================================================

class WARPUpdater:
    """Gestionnaire d'auto-updates pour WARP"""
    
    def __init__(self, config_path: str = None):
        """Initialiser l'updater"""
        self.config = self._load_config(config_path)
        self.current_version = self.config.get("app_version", "1.0.0")
        self.auto_update_enabled = self.config.get("auto_update_enabled", True)
        
        # Initialiser le provider selon la configuration
        self.provider = self._init_provider()
        
        logger.info("="*60)
        logger.info(f"🚀 WARP Updater initialisé (version: {self.current_version})")
        logger.info(f"   Backend: {type(self.provider).__name__}")
        logger.info(f"   Auto-update: {self.auto_update_enabled}")
    
    def _init_provider(self) -> ReleaseProvider:
        """Initialise le bon provider selon la config"""
        release_config = self.config.get('release_server', {})
        backend_type = release_config.get('type', 'local_http')
        
        if backend_type == 'local_http':
            return LocalHTTPProvider(release_config)
        elif backend_type == 'github':
            return GitHubProvider(release_config)
        elif backend_type == 'gitlab':
            return GitLabProvider(release_config)
        else:
            logger.warning(f"Backend inconnu: {backend_type}, utilise LocalHTTPProvider")
            return LocalHTTPProvider(release_config)
    
    def _load_config(self, config_path: Optional[str] = None) -> Dict:
        """Charger la configuration"""
        if not config_path:
            # Chercher config.json dans le répertoire de l'app
            possible_paths = [
                Path(__file__).resolve().parents[2] / "config" / "config.json",
                Path.home() / "AppData" / "Local" / "WARP" / "config.json",
                Path.home() / "Library" / "Application Support" / "WARP" / "config.json",
            ]
            
            for p in possible_paths:
                if p.exists():
                    config_path = p
                    break
        
        if config_path and Path(config_path).exists():
            try:
                with open(config_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Erreur chargement config: {e}")
                return {}
        
        return {}
    
    def check_for_updates(self) -> Tuple[bool, str]:
        """
        Vérifier s'il y a une nouvelle version disponible
        Retourne: (update_available, new_version)
        """
        try:
            logger.info("🔍 Vérification des mises à jour...")
            
            if not self.auto_update_enabled:
                logger.info("Auto-update désactivé")
                return False, ""
            
            # Utiliser le provider pour récupérer la dernière release
            release_info = self.provider.get_latest_release()
            
            if not release_info:
                logger.warning("Impossible de récupérer les informations de release")
                return False, ""
            
            latest_version = release_info.get('version', '')
            
            logger.info(f"   Version locale: {self.current_version}")
            logger.info(f"   Version distante: {latest_version}")
            
            # Comparer les versions (simple comparaison de chaînes - SemVer)
            if self._version_greater(latest_version, self.current_version):
                logger.info(f"✓ Nouvelle version disponible: {latest_version}")
                self.latest_release_info = release_info
                return True, latest_version
            else:
                logger.info("✓ Vous avez la dernière version")
                return False, ""
        
        except Exception as e:
            logger.error(f"Erreur vérification updates: {e}")
            return False, ""
    
    def _version_greater(self, v1: str, v2: str) -> bool:
        """Comparer deux versions SemVer"""
        try:
            # Supporte "1.1.0-PHASE3" -> compare seulement la partie numérique
            core1 = re.split(r"[-+]", v1, maxsplit=1)[0]
            core2 = re.split(r"[-+]", v2, maxsplit=1)[0]
            parts1 = [int(x) for x in core1.split('.')]
            parts2 = [int(x) for x in core2.split('.')]
            while len(parts1) < 3:
                parts1.append(0)
            while len(parts2) < 3:
                parts2.append(0)
            return parts1 > parts2
        except:
            return False
    
    def download_update(self, version: str = None) -> Optional[str]:
        """
        Télécharger la mise à jour
        Retourne le chemin du fichier téléchargé ou None
        """
        try:
            logger.info(f"📥 Téléchargement de la version...")
            
            # Utiliser les infos de release récupérées précédemment
            if not hasattr(self, 'latest_release_info') or not self.latest_release_info:
                logger.error("Aucune info de release disponible")
                return None
            
            release_url = self.latest_release_info.get('url')
            if not release_url:
                logger.error("URL de release non disponible")
                return None
            
            # Créer le dossier de destination
            if sys.platform == "win32":
                download_dir = Path.home() / "AppData" / "Local" / "WARP" / "updates"
            else:
                download_dir = Path.home() / "Library" / "Application Support" / "WARP" / "updates"
            
            download_dir.mkdir(parents=True, exist_ok=True)
            
            # Déterminer le nom du fichier
            filename = f"WARP-setup-{version or self.latest_release_info.get('version')}.exe"
            download_path = download_dir / filename
            
            logger.info(f"   URL: {release_url}")
            logger.info(f"   Destination: {download_path}")
            
            # Télécharger via le provider
            if not self.provider.download_release(release_url, download_path):
                logger.error("Téléchargement échoué")
                return None
            
            logger.info(f"✓ Téléchargement terminé: {download_path}")
            
            # Vérifier le checksum si disponible
            expected_sha256 = self.latest_release_info.get('sha256')
            if expected_sha256:
                if not self._verify_checksum(str(download_path), expected_sha256):
                    logger.warning("⚠️  Checksum non vérifié - installation risquée")
            
            return str(download_path)
        
        except Exception as e:
            logger.error(f"Erreur téléchargement: {e}")
            return None
    
    def _verify_checksum(self, filepath: str, expected_sha256: str = None) -> bool:
        """Vérifier l'intégrité du fichier téléchargé"""
        try:
            logger.info("🔐 Vérification du checksum...")
            
            if not expected_sha256:
                logger.warning("Pas de checksum fourni")
                return False
            
            # Calculer le SHA256 du fichier
            sha256_hash = hashlib.sha256()
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            
            actual_sha256 = sha256_hash.hexdigest()
            
            if actual_sha256 == expected_sha256:
                logger.info("✓ Checksum vérifié")
                return True
            else:
                logger.error(f"✗ Checksum invalide: attendu {expected_sha256}, got {actual_sha256}")
                return False
        
        except Exception as e:
            logger.error(f"Erreur vérification checksum: {e}")
            return False
    
    def install_update(self, installer_path: str, restart_app: bool = True) -> bool:
        """
        Installer la mise à jour
        Exécute l'installer et redémarre l'application
        """
        try:
            logger.info(f"📦 Installation de la mise à jour...")
            logger.info(f"   Installer: {installer_path}")
            
            if not Path(installer_path).exists():
                logger.error(f"Fichier installer non trouvé: {installer_path}")
                return False
            
            # Exécuter l'installer (mode silencieux)
            if sys.platform == "win32":
                # Windows: .exe installer
                cmd = [installer_path, "/S", "/D=%ProgramFiles%\\WARP"]
                logger.info(f"   Commande: {' '.join(cmd)}")
                
                # Lancer l'installer en arrière-plan
                subprocess.Popen(cmd)
                logger.info("✓ Installer lancé")
            else:
                # macOS: .dmg
                cmd = ["hdiutil", "attach", installer_path]
                subprocess.run(cmd, check=True)
                logger.info("✓ DMG monté")
            
            # Attendre un peu et redémarrer l'app
            if restart_app:
                logger.info("🔄 Redémarrage de l'application dans 3 secondes...")
                time.sleep(3)
                
                # Redémarrer l'app
                if sys.platform == "win32":
                    os.execv(sys.executable, [sys.executable] + sys.argv)
                else:
                    os.execv(sys.executable, [sys.executable] + sys.argv)
            
            return True
        
        except Exception as e:
            logger.error(f"Erreur installation: {e}")
            return False
    
    def run_auto_update(self, show_notification: bool = True) -> bool:
        """
        Workflow complet d'auto-update
        Vérifie, télécharge et installe une nouvelle version
        """
        if not self.auto_update_enabled:
            logger.info("Auto-update désactivé")
            return False
        
        logger.info("🚀 Démarrage du workflow auto-update")
        
        # Étape 1: Vérifier les updates
        update_available, new_version = self.check_for_updates()
        
        if not update_available:
            logger.info("✓ Pas de nouvelle version")
            return False
        
        # Étape 2: Télécharger
        installer_path = self.download_update(new_version)
        
        if not installer_path:
            logger.error("❌ Échec du téléchargement")
            return False
        
        # Étape 3: Installer
        if self.install_update(installer_path):
            logger.info(f"✅ Mise à jour vers {new_version} installée avec succès")
            return True
        else:
            logger.error("❌ Échec de l'installation")
            return False

# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================

def check_for_updates():
    """Interface publique pour vérifier les updates"""
    updater = WARPUpdater()
    update_available, version = updater.check_for_updates()
    return update_available, version

def install_update_if_available():
    """Interface publique pour installer les updates automatiquement"""
    updater = WARPUpdater()
    return updater.run_auto_update()

# ============================================================================
# TEST MANUEL
# ============================================================================

if __name__ == "__main__":
    print("WARP Auto-Updater - Mode Test")
    print("="*60)
    
    updater = WARPUpdater()
    
    # Test 1: Vérifier les updates
    print("\n1️⃣  Vérification des updates...")
    update_available, version = updater.check_for_updates()
    print(f"   Résultat: {update_available}, Version: {version}")
    
    # Test 2: Logger un événement
    print("\n2️⃣  Enregistrement d'événements...")
    logger.info("Test: cet événement a été enregistré")
    print("   ✓ Événement enregistré dans update.log")
    
    print("\n" + "="*60)

