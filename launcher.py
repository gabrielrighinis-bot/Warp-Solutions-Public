# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
WARP Launcher - Démarre serveur + interface avec cinématique de boot

Séquence:
1. Splash screen cinématique (terminal + vaisseau + warp)
2. Démarrage du serveur Flask en arrière-plan (pendant le splash)
3. Lancement de l'interface CustomTkinter à la fin du splash
"""

import subprocess
import sys
import os
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def launch_server_background():
    """Démarre le serveur Flask en arrière-plan (sans nouvelle console visible)"""
    try:
        creation_flags = 0
        if sys.platform == "win32":
            creation_flags = subprocess.CREATE_NO_WINDOW
        
        server_process = subprocess.Popen(
            [sys.executable, str(PROJECT_ROOT / "src" / "backend" / "serveur.py")],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
        )
        return server_process
    except Exception as e:
        print(f"[ERROR] Echec demarrage serveur: {e}")
        return None


def launch_interface():
    """Démarre l'interface CustomTkinter"""
    try:
        creation_flags = 0
        if sys.platform == "win32":
            creation_flags = subprocess.CREATE_NO_WINDOW
        
        interface_process = subprocess.Popen(
            [sys.executable, str(PROJECT_ROOT / "src" / "frontend" / "interface.py")],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
        )
        return interface_process
    except Exception as e:
        print(f"[ERROR] Echec demarrage interface: {e}")
        return None


def main():
    print("\n" + "=" * 60)
    print("WARP - I Am Speed Launcher")
    print("=" * 60 + "\n")
    
    print("[1/3] Demarrage du serveur en arriere-plan...")
    server_process = launch_server_background()
    if server_process:
        print(f"      [OK] Serveur lance (PID: {server_process.pid})")
    else:
        print("      [WARN] Serveur non demarre (continuera quand meme)")
    
    print("[2/3] Cinematique de demarrage...")
    
    interface_started = {'value': False, 'process': None}
    
    def on_splash_complete():
        """Callback appelé quand le splash est terminé"""
        print("[3/3] Lancement de l'interface...")
        proc = launch_interface()
        if proc:
            interface_started['value'] = True
            interface_started['process'] = proc
            print(f"      [OK] Interface lancee (PID: {proc.pid})")
    
    try:
        from src.frontend.splash_screen import show_splash
        show_splash(on_complete=on_splash_complete)
    except Exception as e:
        print(f"[WARN] Splash screen non disponible: {e}")
        print("       Lancement direct de l'interface...")
        on_splash_complete()
    
    if not interface_started['value']:
        print("[WARN] Interface non lancee - lancement de secours...")
        proc = launch_interface()
        if proc:
            interface_started['process'] = proc
    
    print("\n" + "=" * 60)
    print("[SUCCESS] WARP demarre avec succes!")
    print("=" * 60)
    print("\nServeur: http://localhost:5000")
    print("Interface: CustomTkinter GUI")
    print("\nPour arreter: fermez l'interface ou Ctrl+C ici.\n")
    
    try:
        if interface_started['process']:
            interface_started['process'].wait()
    except KeyboardInterrupt:
        print("\n[*] Arret demande par l'utilisateur.")
    finally:
        for proc in [server_process, interface_started.get('process')]:
            if proc and proc.poll() is None:
                try:
                    proc.terminate()
                except Exception:
                    pass


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERROR] Erreur fatale: {e}")
        sys.exit(1)
