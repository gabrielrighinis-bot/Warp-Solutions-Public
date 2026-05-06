# ðŸ› ï¸ WARP SOLUTIONS (LITOS IMMOBILIER) - ARCHITECTURE DE SCALABILITÃ‰
**SpÃ©cifications Techniques pour Migration SaaS v4.0**

## 1. ARCHITECTURE ACTUELLE (MONOLITHIQUE LOCALE)
- **Frontend** : Python 3.10+, CustomTkinter (UI bloquante en attente HTTP).
- **Backend** : Flask (DÃ©veloppement), exÃ©cution synchrone.
- **InfÃ©rence** : Ollama (Llama 3.3) sur GPU local (RTX 5090).
- **Stockage** : SystÃ¨me de fichiers local (Images/PDF).
- **GÃ©nÃ©ration** : Jinja2/Handlebars + wkhtmltopdf.

## 2. ARCHITECTURE CIBLE (DISTRIBUÃ‰E & ASYNCHRONE)

### A. DÃ©couplage par File d'Attente (Task Queue)
Le serveur ne doit plus traiter la demande IA immÃ©diatement.
- **Message Broker** : Redis (HÃ©bergÃ© chez Infomaniak).
- **Gestionnaire de tÃ¢ches** : Celery.
- **Workflow** : 
    1. Client POST `/api/v1/generate` -> Backend renvoie `202 Accepted` + `task_id`.
    2. Le client poll `/api/v1/status/<task_id>` toutes les 5 secondes.
    3. Le Worker GPU rÃ©cupÃ¨re la tÃ¢che, l'exÃ©cute, et met Ã  jour le statut dans Redis.

### B. Gestion des Ressources GPU (Worker Nodes)
- **Auto-scaling** : DÃ©ploiement de Docker Containers (Ollama + API Wrapper) sur des instances GPU Ã  la demande (RunPod/Lambda Labs).
- **Concurrency Control** : Limiter `CELERYD_CONCURRENCY=1` par Worker GPU pour Ã©viter les erreurs `Out of Memory (OOM)` sur la VRAM.
- **ModÃ¨les Hybrides** : 
    - Llama 3.3 (70B) pour la rÃ©daction crÃ©ative (High-end GPU).
    - Llama 3.1 (8B) pour l'extraction de mÃ©tadonnÃ©es et classification (Low-cost GPU).

### C. Infrastructure de DonnÃ©es (SouverainetÃ© Suisse)
- **Base de donnÃ©es** : PostgreSQL (Infomaniak Managed) pour le CRM et la persistance des mÃ©tadonnÃ©es.
- **Stockage Objets (S3)** : OpenStack Swift ou S3 compatible (Infomaniak). 
    - *Input* : Upload des photos via Presigned URLs.
    - *Output* : Stockage des brochures PDF finales avec expiration TTL.

## 3. MATRICE DE PROGRAMMATION (STRICTEMENT TECHNIQUE)

### Ã‰tape 1 : API Gateway & Backend (Python/Flask)
- [ ] ImplÃ©menter l'authentification JWT (JSON Web Tokens).
- [ ] CrÃ©er les Endpoints asynchrones (Redis/Celery).
- [ ] IntÃ©grer un Reverse Proxy (Nginx) pour le SSL/TLS.

### Ã‰tape 2 : Le Worker IA (Dockerisation)
- [ ] CrÃ©er un `Dockerfile` basÃ© sur `nvidia/cuda`.
- [ ] Script de "Warm-up" : Charger Llama 3.3 en VRAM au dÃ©marrage du container.
- [ ] ImplÃ©menter le Health-check pour vÃ©rifier la disponibilitÃ© d'Ollama avant d'accepter une tÃ¢che.

### Ã‰tape 3 : Pipeline PDF & Storage
- [ ] Remplacer `os.path` par `boto3` pour l'interaction avec le stockage S3.
- [ ] Optimisation des images : Pipeline de compression automatique avant injection dans le PDF.
- [ ] Signature numÃ©rique des PDF gÃ©nÃ©rÃ©s pour intÃ©gritÃ©.

## 4. INSTRUCTIONS POUR L'IA DÃ‰VELOPPEUSE
- **PrioritÃ© 1** : SÃ©curitÃ© des threads. Le verrouillage (Locking) du GPU est impÃ©ratif si plusieurs requÃªtes atteignent le mÃªme node.
- **PrioritÃ© 2** : Gestion d'erreurs. PrÃ©voir des retries automatiques (Exponential Backoff) en cas de timeout de l'API IA.
- **PrioritÃ© 3** : Monitoring. Utiliser `Flower` pour monitorer la file d'attente Redis en temps rÃ©el.

