#!/usr/bin/env python3
"""
Documentation: Changement modele Ollama - llama3.3 -> llama3.2-vision
"""

print("""
â•”â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•—
â•‘ CHANGEMENT DE MODELE OLLAMA - RESOLUTION TIMEOUT               â•‘
â•šâ•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

SITUATION ACTUELLE:
- Modele: llama3.3 (70B parametres)
- Probleme: Timeout >20s lors generation brochures (20 photos)
- VRAM RTX 5090: Insuffisante pour llama3.3 (45GB requis pour 24GB dispo)
- Resultat: Timeouts recurrents (BLOCKER)

SOLUTION RECOMMANDEE:
- Nouveau modele: llama3.2-vision (11B parametres)
- Avantages:
  * 4x plus leger
  * Vision native (peut analyser photos)
  * ~7-10GB VRAM requis (FIT sur RTX 5090)
  * 5-6x plus rapide (~1-10s vs 5-60s)
  * Deja disponible sur votre systeme

â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”

ETAPES DE CHANGEMENT:

1. METHOD A: Variable d'environment (temporaire)
   â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
   
   PowerShell (cmd):
   > $env:OLLAMA_MODEL="llama3.2-vision"
   > python src\backend\serveur.py
   
   Batch script (DEMARRER_SERVEUR.bat):
   @echo off
   set OLLAMA_MODEL=llama3.2-vision
   python src\backend\serveur.py
   
   Linux/Mac (bash):
   $ export OLLAMA_MODEL=llama3.2-vision
   $ python src/backend/serveur.py

2. METHOD B: Fichier config (permanent)
   â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
   
   Edit config/config.json:
   {
     "app_name": "WARP",
     "app_version": "1.1.0",
     "ollama_model": "llama3.2-vision",  <- AJOUTER CETTE LIGNE
     "kdrive_url": "...",
     ...
   }
   
   Update serveur.py ligne 47:
   - MODEL = os.getenv('OLLAMA_MODEL', 'llama3.3')
   + MODEL = os.getenv('OLLAMA_MODEL', app_config.get('ollama_model', 'llama3.2-vision'))

3. METHOD C: Interface GUI (future)
   â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
   Settings page pour changer modele facilement

â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”

VALIDATION APRES CHANGEMENT:

1. Verifier que ollama list inclut llama3.2-vision:
   > ollama list
   [Doit voir: llama3.2-vision:latest    7.8 GB]

2. Test generation rapide:
   > ollama run llama3.2-vision "Test rapide"
   [Doit completer en <5s]

3. Tester generation brochure via interface:
   - Ouvrir interface.py
   - Charger donnees + 20 photos
   - Cliquer "Generer PDF"
   - Queue page -> monitorer progression
   - Valider: PAS de timeout, brochure creee

4. Verifier utilisation VRAM:
   > nvidia-smi
   [Doit voir: memory.used ~7-10GB, NO timeout]

â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”

OPTIMISATIONS SUPPLEMENTAIRES:

1. Augmenter timeout serveur (si besoin):
   serveur.py ligne ~120:
   - timeout=60
   + timeout=300  (5 minutes)

2. Compression images avant envoi:
   - Max resolution: 1024x1024
   - Format: JPEG, qualite 80%
   - Reduit tokens d'entree
   
3. Augmenter GPU allocation Ollama:
   $env:OLLAMA_NUM_GPU=1
   
4. Ajouter batch processing:
   - Queue system (DEJA IMPLEMENTE!)
   - Multiple generations en parallele
   - Page /queue pour monitorer

â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”

QUEUE SYSTEM (NOUVEAU - DEJA IMPLEMENTE):

Page UI:
- Aller a: http://localhost:5000 -> Menu [Queue]
- Voir: Tache courante + en attente + complet recents

API Endpoints:
- GET  /api/queue/status        -> Etat queue
- POST /api/queue/add           -> Ajouter generation
- GET  /api/queue/task/<id>     -> Status tache

Flux:
1. Click "Generer PDF" sur brochures
2. Tache ajoutee a queue
3. Retour a page brochures ou queue
4. Queue traite taches 1 par 1
5. Voir progression en temps reel

â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”

ROLLBACK (si probleme):

Set MODEL = 'llama3.3' ou:
$env:OLLAMA_MODEL="llama3.3"

Mais pas recommande car:
- Causera memes timeouts
- llama3.2-vision OK depuis 8 jours sur votre systeme

â•šâ•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
""")

