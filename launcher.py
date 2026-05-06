# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
WARP Launcher - Start server + interface simultaneously
Démarre le serveur et l'interface avec une seule commande
"""

import subprocess
import sys
import time
import os
from pathlib import Path

# Get project root
PROJECT_ROOT = Path(__file__).resolve().parent

print("\n" + "="*60)
print("WARP - I Am Speed Launcher")
print("="*60 + "\n")

print("[*] Démarrage du serveur et interface...")
print("[*] Cela prendra quelques secondes...\n")

try:
    # Start server in background
    print("[1] Démarrage serveur (http://localhost:5000)...")
    server_process = subprocess.Popen(
        [sys.executable, str(PROJECT_ROOT / "src" / "backend" / "serveur.py")],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
    )
    print("    [OK] Serveur lancé (PID: {})".format(server_process.pid))
    
    # Wait for server to start
    print("[2] Attente démarrage serveur (3 secondes)...")
    time.sleep(3)
    
    # Start interface
    print("[3] Démarrage interface...")
    interface_process = subprocess.Popen(
        [sys.executable, str(PROJECT_ROOT / "src" / "frontend" / "interface.py")],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
    )
    print("    [OK] Interface lancée (PID: {})".format(interface_process.pid))
    
    print("\n" + "="*60)
    print("[SUCCESS] WARP Démarré avec succès!")
    print("="*60)
    print("\nServeur: http://localhost:5000")
    print("Interface: CustomTkinter GUI")
    print("\nFermer cette fenêtre pour arrêter.\n")
    
    # Wait for both processes
    server_process.wait()
    interface_process.wait()
    
except Exception as e:
    print(f"\n[ERROR] Erreur démarrage: {e}")
    print("Vérifiez que le serveur et interface.py sont accessibles")
    sys.exit(1)


