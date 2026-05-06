# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
WARP Launcher - Single-process launcher with cinematic splash

Runs in ONE Python process (compatible with PyInstaller .exe):
  1. Starts Flask server in a daemon background thread
  2. Shows splash screen cinematic on the main thread
  3. After splash completes, opens the CustomTkinter interface
"""

import sys
import os
import threading
import time
from pathlib import Path

# ============================================================================
# PATH SETUP - works for both source and PyInstaller bundle
# ============================================================================
if hasattr(sys, '_MEIPASS'):
    # Running inside a PyInstaller bundle
    PROJECT_ROOT = Path(sys._MEIPASS)
else:
    # Running from source
    PROJECT_ROOT = Path(__file__).resolve().parent

for p in (PROJECT_ROOT, PROJECT_ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


# ============================================================================
# FLASK SERVER (background thread)
# ============================================================================
def run_flask_server():
    """Lance le serveur Flask en thread démon"""
    try:
        try:
            from src.backend.serveur import app as flask_app
        except ImportError:
            from backend.serveur import app as flask_app
        
        flask_app.run(
            host='127.0.0.1',
            port=5000,
            debug=False,
            use_reloader=False,
            threaded=True,
        )
    except Exception as e:
        try:
            with open(PROJECT_ROOT / "warp_server_error.log", "a", encoding="utf-8") as f:
                f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Server error: {e}\n")
        except Exception:
            pass


def start_server_thread():
    """Démarre le serveur Flask dans un thread démon"""
    thread = threading.Thread(
        target=run_flask_server,
        daemon=True,
        name="FlaskServer",
    )
    thread.start()
    return thread


# ============================================================================
# SPLASH IMPORT
# ============================================================================
def show_splash_safely():
    """Affiche le splash screen (avec fallback en cas d'erreur)"""
    try:
        try:
            from src.frontend.splash_screen import show_splash
        except ImportError:
            from frontend.splash_screen import show_splash
        
        show_splash()
        return True
    except Exception as e:
        print(f"[WARN] Splash indisponible: {e}")
        return False


# ============================================================================
# INTERFACE LAUNCH
# ============================================================================
def launch_interface():
    """Lance l'interface CustomTkinter sur le thread principal"""
    try:
        try:
            from src.frontend.interface import LitosApp
        except ImportError:
            from frontend.interface import LitosApp
        
        app = LitosApp()
        try:
            app.mainloop()
        finally:
            if hasattr(app, 'analytics') and hasattr(app, 'start_time'):
                try:
                    duration = int(time.time() - app.start_time)
                    app.analytics.log_app_close(duration)
                except Exception:
                    pass
    except Exception as e:
        print(f"[ERROR] Echec de l'interface: {e}")
        import traceback
        traceback.print_exc()


# ============================================================================
# MAIN
# ============================================================================
def main():
    print("\n" + "=" * 60)
    print("WARP - I Am Speed Launcher")
    print("=" * 60 + "\n")
    
    print("[1/3] Demarrage du serveur Flask en arriere-plan...")
    server_thread = start_server_thread()
    print(f"      [OK] Thread serveur lance")
    
    print("[2/3] Cinematique de demarrage...")
    show_splash_safely()
    
    print("[3/3] Lancement de l'interface...")
    launch_interface()
    
    print("\n[*] WARP termine.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[*] Interrompu par l'utilisateur.")
    except Exception as e:
        print(f"\n[ERROR] Erreur fatale: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
