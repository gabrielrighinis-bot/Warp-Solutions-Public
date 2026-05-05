#!/usr/bin/env python3
"""
Système d'auto-update pour IAS (I Am Speed)
Vérifie les nouvelles versions sur Kdrive et télécharge/installe automatiquement
"""

import os
import sys
import json
import logging
import subprocess
import threading
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple
import requests
import time

# ============================================================================
# CONFIGURATION DU LOGGING
# ============================================================================

def setup_logging() -> logging.Logger:
    """Configure le système de logging"""
    # Créer le dossier de logs s'il n'existe pas
    if sys.platform == "win32":
        log_dir = Path.home() / "AppData" / "Local" / "IAS"
    else:  # macOS/Linux
        log_dir = Path.home() / "Library" / "Application Support" / "IAS"
    
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / "update.log"
    
    # Configurer le logger
    logger = logging.getLogger("IAS_Updater")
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
# CLASSE UPDATER
# ============================================================================

class IASUpdater:
    """Gestionnaire d'auto-updates pour IAS"""
    
    def __init__(self, config_path: str = None):
        """Initialiser l'updater"""
        self.config = self._load_config(config_path)
        self.current_version = self.config.get("app_version", "1.0.0")
        self.kdrive_url = self.config.get("kdrive_releases_url", "")
        self.auto_update_enabled = self.config.get("auto_update_enabled", True)
        
        logger.info("="*60)
        logger.info(f"🚀 IAS Updater initialisé (version: {self.current_version})")
        logger.info(f"   URL Kdrive: {self.kdrive_url}")
        logger.info(f"   Auto-update: {self.auto_update_enabled}")
    
    def _load_config(self, config_path: Optional[str] = None) -> Dict:
        """Charger la configuration"""
        if not config_path:
            # Chercher config.json dans le répertoire de l'app
            possible_paths = [
                Path(__file__).resolve().parents[2] / "config" / "config.json",
                Path.home() / "AppData" / "Local" / "IAS" / "config.json",
                Path.home() / "Library" / "Application Support" / "IAS" / "config.json",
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
            
            if not self.kdrive_url:
                logger.warning("URL Kdrive non configurée")
                return False, ""
            
            # Récupérer le fichier versions.json de Kdrive
            versions_url = f"{self.kdrive_url}/versions.json"
            logger.info(f"   Téléchargement: {versions_url}")
            
            response = requests.get(versions_url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            latest_version = data.get("latest", "")
            
            if not latest_version:
                logger.warning("Pas de version trouvée dans versions.json")
                return False, ""
            
            logger.info(f"   Version locale: {self.current_version}")
            logger.info(f"   Version distante: {latest_version}")
            
            # Comparer les versions (simple comparaison de chaînes - SemVer)
            if self._version_greater(latest_version, self.current_version):
                logger.info(f"✓ Nouvelle version disponible: {latest_version}")
                return True, latest_version
            else:
                logger.info("✓ Vous avez la dernière version")
                return False, ""
        
        except requests.exceptions.Timeout:
            logger.warning("Timeout lors de la vérification des updates")
            return False, ""
        except Exception as e:
            logger.error(f"Erreur vérification updates: {e}")
            return False, ""
    
    def _version_greater(self, v1: str, v2: str) -> bool:
        """Comparer deux versions SemVer"""
        try:
            parts1 = [int(x) for x in v1.split('.')]
            parts2 = [int(x) for x in v2.split('.')]
            return parts1 > parts2
        except:
            return False
    
    def download_update(self, version: str) -> Optional[str]:
        """
        Télécharger la mise à jour
        Retourne le chemin du fichier téléchargé ou None
        """
        try:
            logger.info(f"📥 Téléchargement de la version {version}...")
            
            # Déterminer le nom du fichier (Windows/macOS)
            if sys.platform == "win32":
                filename = f"IAS-setup-{version}.exe"
            else:
                filename = f"IAS-{version}.dmg"
            
            url = f"{self.kdrive_url}/{filename}"
            logger.info(f"   URL: {url}")
            
            # Créer le dossier de destination
            if sys.platform == "win32":
                download_dir = Path.home() / "AppData" / "Local" / "IAS" / "updates"
            else:
                download_dir = Path.home() / "Library" / "Application Support" / "IAS" / "updates"
            
            download_dir.mkdir(parents=True, exist_ok=True)
            download_path = download_dir / filename
            
            # Télécharger avec barre de progression
            response = requests.get(url, stream=True, timeout=300)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            with open(download_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        progress = (downloaded / total_size * 100) if total_size > 0 else 0
                        logger.info(f"   Progression: {progress:.1f}%")
            
            logger.info(f"✓ Téléchargement terminé: {download_path}")
            
            # Vérifier le checksum si disponible
            if not self._verify_checksum(download_path, version):
                logger.warning("⚠️  Checksum non vérifié - installation risquée")
            
            return str(download_path)
        
        except Exception as e:
            logger.error(f"Erreur téléchargement: {e}")
            return None
    
    def _verify_checksum(self, filepath: str, version: str) -> bool:
        """Vérifier l'intégrité du fichier téléchargé"""
        try:
            logger.info("🔐 Vérification du checksum...")
            
            # Récupérer le checksum depuis versions.json
            versions_url = f"{self.kdrive_url}/versions.json"
            response = requests.get(versions_url, timeout=10)
            data = response.json()
            
            release_info = data.get("releases", {}).get(version, {})
            
            if sys.platform == "win32":
                expected_sha256 = release_info.get("windows", {}).get("sha256")
            else:
                expected_sha256 = release_info.get("macos", {}).get("sha256")
            
            if not expected_sha256:
                logger.warning("Pas de checksum disponible dans versions.json")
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
                cmd = [installer_path, "/S", "/D=%ProgramFiles%\\IAS"]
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
    updater = IASUpdater()
    update_available, version = updater.check_for_updates()
    return update_available, version

def install_update_if_available():
    """Interface publique pour installer les updates automatiquement"""
    updater = IASUpdater()
    return updater.run_auto_update()

# ============================================================================
# TEST MANUEL
# ============================================================================

if __name__ == "__main__":
    print("IAS Auto-Updater - Mode Test")
    print("="*60)
    
    updater = IASUpdater()
    
    # Test 1: Vérifier les updates
    print("\n1️⃣  Vérification des updates...")
    update_available, version = updater.check_for_updates()
    print(f"   Résultat: {update_available}, Version: {version}")
    
    # Test 2: Logger un événement
    print("\n2️⃣  Enregistrement d'événements...")
    logger.info("Test: cet événement a été enregistré")
    print("   ✓ Événement enregistré dans update.log")
    
    print("\n" + "="*60)
