# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
SystÃ¨me d'analytics pour WARP (I Am Speed)
Enregistre les Ã©vÃ©nements d'utilisation et met Ã  jour Ã  jour l'app
"""

import json
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import hashlib
import uuid

# ============================================================================
# CONFIGURATION
# ============================================================================

def get_analytics_dir() -> Path:
    """Obtenir le rÃ©pertoire d'analytics"""
    if sys.platform == "win32":
        analytics_dir = Path.home() / "AppData" / "Local" / "WARP"
    else:  # macOS/Linux
        analytics_dir = Path.home() / "Library" / "Application Support" / "WARP"
    
    analytics_dir.mkdir(parents=True, exist_ok=True)
    return analytics_dir

# ============================================================================
# CLASSE ANALYTICS
# ============================================================================

class Analytics:
    """Gestionnaire d'analytics pour WARP"""
    
    def __init__(self):
        self.analytics_dir = get_analytics_dir()
        self.log_file = self.analytics_dir / "analytics.log"
        self.session_id = str(uuid.uuid4())[:8]
        self.user_id = self._get_or_create_user_id()
        
        # Logging
        self.logger = self._setup_logging()
        
        self.logger.info(f"Session {self.session_id} dÃ©marrÃ©e")
    
    def _setup_logging(self) -> logging.Logger:
        """Configurer le logger"""
        logger = logging.getLogger("WARP_Analytics")
        logger.setLevel(logging.DEBUG)
        
        if not logger.handlers:
            fh = logging.FileHandler(self.log_file, encoding='utf-8')
            fh.setLevel(logging.DEBUG)
            
            formatter = logging.Formatter(
                '[%(asctime)s] %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            fh.setFormatter(formatter)
            logger.addHandler(fh)
        
        return logger
    
    def _get_or_create_user_id(self) -> str:
        """Obtenir ou crÃ©er un user ID anonyme"""
        user_id_file = self.analytics_dir / ".user_id"
        
        if user_id_file.exists():
            try:
                with open(user_id_file, 'r') as f:
                    return f.read().strip()
            except:
                pass
        
        # CrÃ©er un nouveau user ID (basÃ© sur le hashage de l'hostname)
        import socket
        hostname = socket.gethostname()
        user_id = hashlib.md5(hostname.encode()).hexdigest()[:12]
        
        try:
            with open(user_id_file, 'w') as f:
                f.write(user_id)
        except:
            pass
        
        return user_id
    
    def log_event(self, event_type: str, data: Dict[str, Any] = None) -> None:
        """
        Enregistrer un Ã©vÃ©nement
        
        Args:
            event_type: Type d'Ã©vÃ©nement (app_start, app_close, update_available, etc.)
            data: DonnÃ©es supplÃ©mentaires
        """
        if data is None:
            data = {}
        
        event = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "session_id": self.session_id,
            "user_id": self.user_id,
            "event": event_type,
            **data
        }
        
        # Enregistrer comme JSON line
        event_json = json.dumps(event, ensure_ascii=False)
        self.logger.info(event_json)
    
    # ========================================================================
    # Ã‰VÃ‰NEMENTS PRÃ‰DÃ‰FINIS
    # ========================================================================
    
    def log_app_start(self, version: str, platform: str = None) -> None:
        """Enregistrer le dÃ©marrage de l'app"""
        if platform is None:
            platform = sys.platform
        
        self.log_event("app_start", {
            "version": version,
            "platform": platform,
            "os": sys.platform,
        })
    
    def log_app_close(self, duration_seconds: int = 0) -> None:
        """Enregistrer la fermeture de l'app"""
        self.log_event("app_close", {
            "session_duration_seconds": duration_seconds,
        })
    
    def log_update_available(self, old_version: str, new_version: str, accepted: bool) -> None:
        """Enregistrer quand une update est disponible"""
        self.log_event("update_available", {
            "old_version": old_version,
            "new_version": new_version,
            "accepted": accepted,
        })
    
    def log_update_started(self, version: str) -> None:
        """Enregistrer le dÃ©but d'une installation"""
        self.log_event("update_started", {
            "version": version,
        })
    
    def log_update_completed(self, version: str, success: bool, error: str = None) -> None:
        """Enregistrer la fin d'une installation"""
        data = {
            "version": version,
            "success": success,
        }
        if error:
            data["error"] = error
        
        self.log_event("update_completed", data)
    
    def log_feature_used(self, feature_name: str, metadata: Dict = None) -> None:
        """Enregistrer l'utilisation d'une fonctionnalitÃ©"""
        data = {"feature_name": feature_name}
        if metadata:
            data["metadata"] = metadata
        
        self.log_event("feature_used", data)
    
    def log_error(self, error_type: str, message: str, version: str = None, stacktrace: str = None) -> None:
        """Enregistrer une erreur"""
        data = {
            "error_type": error_type,
            "message": message,
        }
        if version:
            data["version"] = version
        if stacktrace:
            data["stacktrace"] = stacktrace
        
        self.log_event("error", data)
    
    def log_performance(self, operation: str, duration_ms: float) -> None:
        """Enregistrer les mÃ©triques de performance"""
        self.log_event("performance", {
            "operation": operation,
            "duration_ms": duration_ms,
        })
    
    def log_generation(self, model: str, input_length: int, output_length: int, 
                      duration_seconds: float, success: bool) -> None:
        """Enregistrer une gÃ©nÃ©ration IA"""
        self.log_event("generation", {
            "model": model,
            "input_length": input_length,
            "output_length": output_length,
            "duration_seconds": duration_seconds,
            "success": success,
        })
    
    # ========================================================================
    # UTILITAIRES
    # ========================================================================
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Obtenir les statistiques de la session"""
        try:
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
            
            events = []
            for line in lines:
                try:
                    # Extraire le JSON aprÃ¨s le timestamp et niveau
                    json_part = line.split('] ', 1)[-1].strip()
                    event = json.loads(json_part)
                    events.append(event)
                except:
                    pass
            
            # Compter les Ã©vÃ©nements par type
            event_counts = {}
            for event in events:
                event_type = event.get("event", "unknown")
                event_counts[event_type] = event_counts.get(event_type, 0) + 1
            
            return {
                "total_events": len(events),
                "events_by_type": event_counts,
                "session_id": self.session_id,
                "user_id": self.user_id,
            }
        except:
            return {}
    
    def clear_old_logs(self, days: int = 30) -> None:
        """Nettoyer les anciens logs (gardez seulement les N derniers jours)"""
        try:
            from datetime import timedelta
            cutoff_date = (datetime.utcnow() - timedelta(days=days)).isoformat()
            
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
            
            # Filtrer les lignes rÃ©centes
            recent_lines = [l for l in lines if l.split(']')[0] > cutoff_date]
            
            with open(self.log_file, 'w') as f:
                f.writelines(recent_lines)
        except:
            pass

# ============================================================================
# INSTANCE GLOBALE
# ============================================================================

_analytics_instance: Optional[Analytics] = None

def get_analytics() -> Analytics:
    """Obtenir l'instance globale d'analytics"""
    global _analytics_instance
    if _analytics_instance is None:
        _analytics_instance = Analytics()
    return _analytics_instance

# ============================================================================
# FONCTIONS DE COMMODITÃ‰
# ============================================================================

def log_app_start(version: str) -> None:
    """Interface publique: log app start"""
    get_analytics().log_app_start(version)

def log_app_close(duration: int = 0) -> None:
    """Interface publique: log app close"""
    get_analytics().log_app_close(duration)

def log_feature(feature: str, metadata: Dict = None) -> None:
    """Interface publique: log feature usage"""
    get_analytics().log_feature_used(feature, metadata)

def log_error(error_type: str, message: str) -> None:
    """Interface publique: log error"""
    get_analytics().log_error(error_type, message)

# ============================================================================
# TEST MANUEL
# ============================================================================

if __name__ == "__main__":
    print("WARP Analytics - Mode Test")
    print("="*60)
    
    analytics = Analytics()
    
    print(f"ðŸ“ User ID: {analytics.user_id}")
    print(f"ðŸ“ Session ID: {analytics.session_id}")
    print(f"ðŸ“ Log File: {analytics.log_file}")
    
    # Tester les Ã©vÃ©nements
    print("\nðŸ§ª Test d'Ã©vÃ©nements:")
    analytics.log_app_start("1.0.0")
    print("  âœ“ app_start enregistrÃ©")
    
    analytics.log_feature_used("brochure_generation", {"template": "basic"})
    print("  âœ“ feature_used enregistrÃ©")
    
    analytics.log_generation("llama3.3", 150, 500, 45.5, True)
    print("  âœ“ generation enregistrÃ©")
    
    analytics.log_app_close(300)
    print("  âœ“ app_close enregistrÃ©")
    
    # Afficher les stats
    print("\nðŸ“Š Statistiques:")
    stats = analytics.get_session_stats()
    print(f"  Ã‰vÃ©nements totaux: {stats.get('total_events', 0)}")
    print(f"  Par type: {stats.get('events_by_type', {})}")
    
    print("\n" + "="*60)
    print("âœ… Test terminÃ© - vÃ©rifier le fichier analytics.log")

