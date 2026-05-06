# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
WARP Launcher - Start server + interface simultaneously
DÃ©marre le serveur et l'interface avec une seule commande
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

print("[*] DÃ©marrage du serveur et interface...")
print("[*] Cela prendra quelques secondes...\n")

try:
    # Start server in background
    print("[1] DÃ©marrage serveur (http://localhost:5000)...")
    server_process = subprocess.Popen(
        [sys.executable, str(PROJECT_ROOT / "src" / "backend" / "serveur.py")],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
    )
    print("    [OK] Serveur lancÃ© (PID: {})".format(server_process.pid))
    
    # Wait for server to start
    print("[2] Attente dÃ©marrage serveur (3 secondes)...")
    time.sleep(3)
    
    # Start interface
    print("[3] DÃ©marrage interface...")
    interface_process = subprocess.Popen(
        [sys.executable, str(PROJECT_ROOT / "src" / "frontend" / "interface.py")],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
    )
    print("    [OK] Interface lancÃ©e (PID: {})".format(interface_process.pid))
    
    print("\n" + "="*60)
    print("[SUCCESS] WARP DÃ©marrÃ© avec succÃ¨s!")
    print("="*60)
    print("\nServeur: http://localhost:5000")
    print("Interface: CustomTkinter GUI")
    print("\nFermer cette fenÃªtre pour arrÃªter.\n")
    
    # Wait for both processes
    server_process.wait()
    interface_process.wait()
    
except Exception as e:
    print(f"\n[ERROR] Erreur dÃ©marrage: {e}")
    print("VÃ©rifiez que le serveur et interface.py sont accessibles")
    sys.exit(1)


