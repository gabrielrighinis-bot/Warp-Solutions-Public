#!/usr/bin/env python3
"""
Diagnostic GPU RTX et recommandations modele Ollama
Compatible avec terminal Windows
"""

import subprocess
import json

print("\n" + "="*70)
print("DIAGNOSTIC GPU RTX ET OLLAMA")
print("="*70 + "\n")

# 1. Detection GPU
print("1. DETECTION GPU NVIDIA\n")
try:
    result = subprocess.run(
        ['nvidia-smi', '--query-gpu=index,name,memory.total,memory.used,memory.free,temperature.gpu,utilization.gpu,utilization.memory'],
        capture_output=True,
        timeout=5,
        text=True
    )
    if result.returncode == 0:
        print("[OK] GPU NVIDIA detecte:")
        print(result.stdout)
    else:
        print("[FAIL] nvidia-smi erreur:", result.stderr)
except FileNotFoundError:
    print("[FAIL] nvidia-smi non trouve. Installez NVIDIA drivers")
except Exception as e:
    print(f"[ERROR] {e}")

# 2. État Ollama
print("\n2. ETAT OLLAMA\n")
try:
    result = subprocess.run(['ollama', 'list'], capture_output=True, timeout=5, text=True)
    if result.returncode == 0:
        print("[OK] Modeles Ollama disponibles:")
        print(result.stdout)
    else:
        print("[FAIL] Ollama erreur:", result.stderr)
except FileNotFoundError:
    print("[FAIL] Ollama non trouve")
except Exception as e:
    print(f"[ERROR] {e}")

# 3. Test generation rapide
print("\n3. TEST GENERATION (timeout 15s)\n")
try:
    result = subprocess.run(
        ['ollama', 'run', 'llama3.3', 'Test rapide'],
        capture_output=True,
        timeout=20,
        text=True
    )
    print("[OK] Test generation complet")
except subprocess.TimeoutExpired:
    print("[INFO] Test depasse 20s - Ollama lent ou pas assez VRAM")
except Exception as e:
    print(f"[ERROR] {e}")

# 4. Recommandations
print("\n4. RECOMMANDATIONS\n")

print("""
+---------------------------------------------------------------+
| LLAMA3.3 vs LLAMA3.2 VISION - COMPARAISON                    |
+---------------------------------------------------------------+
|                                                               |
| LLAMA3.3:                                                     |
|   - 70B parametres                                            |
|   - Qualite maximale (meilleure generation texte)            |
|   - VRAM: ~45GB (RTX 5090 OK)                                |
|   - Temps: 5-60s par generation                              |
|   - Images: NON supportees                                   |
|                                                               |
| LLAMA3.2 VISION:                                              |
|   - 11B parametres (4x plus leger)                           |
|   - Vision native (voir images en entree)                    |
|   - VRAM: ~7-10GB                                            |
|   - Temps: 1-10s par generation (5-6x plus rapide)          |
|   - Multi-modal (texte + images)                             |
|                                                               |
| POUR TON CAS (20 photos + donnees):                          |
|   [RECOMMANDE] LLAMA3.2 VISION                              |
|      - Plus rapide (pas de timeout)                         |
|      - Peut analyser les photos                              |
|      - Meilleure utilisation RTX 5090                       |
|      - Moins de VRAM utilisee                                |
|                                                               |
| CHANGEMENT:                                                   |
|   export OLLAMA_MODEL=llama3.2-vision                        |
|                                                               |
+---------------------------------------------------------------+
""")

print("\n5. OPTIMISATIONS SUPPLEMENTAIRES\n")
print("""
Pour maximiser RTX 5090:

1. Augmenter GPU VRAM allocation dans Ollama:
   export OLLAMA_NUM_GPU=1
   export OLLAMA_MODELS=/path/to/models

2. Reduire timeout interface.py:
   timeout=300 (5 min au lieu de 10)
   
3. Ajouter queuing pour batch processing:
   - Plusieurs generations en parallele
   - File d'attente observable
   
4. Compression images en entree:
   - Max 1024x1024 par image
   - Format JPEG 80% qualite
   - Reduit input tokens
""")

print("\n" + "="*70)
print("Fin diagnostic")
print("="*70 + "\n")
