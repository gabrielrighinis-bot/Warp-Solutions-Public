# 🛠️ WARP SOLUTIONS (LITOS IMMOBILIER) - ARCHITECTURE DE SCALABILITÉ
**Spécifications Techniques pour Migration SaaS v4.0**

## 1. ARCHITECTURE ACTUELLE (MONOLITHIQUE LOCALE)
- **Frontend** : Python 3.10+, CustomTkinter (UI bloquante en attente HTTP).
- **Backend** : Flask (Développement), exécution synchrone.
- **Inférence** : Ollama (Llama 3.3) sur GPU local (RTX 5090).
- **Stockage** : Système de fichiers local (Images/PDF).
- **Génération** : Jinja2/Handlebars + wkhtmltopdf.

## 2. ARCHITECTURE CIBLE (DISTRIBUÉE & ASYNCHRONE)

### A. Découplage par File d'Attente (Task Queue)
Le serveur ne doit plus traiter la demande IA immédiatement.
- **Message Broker** : Redis (Hébergé chez Infomaniak).
- **Gestionnaire de tâches** : Celery.
- **Workflow** : 
    1. Client POST `/api/v1/generate` -> Backend renvoie `202 Accepted` + `task_id`.
    2. Le client poll `/api/v1/status/<task_id>` toutes les 5 secondes.
    3. Le Worker GPU récupère la tâche, l'exécute, et met à jour le statut dans Redis.

### B. Gestion des Ressources GPU (Worker Nodes)
- **Auto-scaling** : Déploiement de Docker Containers (Ollama + API Wrapper) sur des instances GPU à la demande (RunPod/Lambda Labs).
- **Concurrency Control** : Limiter `CELERYD_CONCURRENCY=1` par Worker GPU pour éviter les erreurs `Out of Memory (OOM)` sur la VRAM.
- **Modèles Hybrides** : 
    - Llama 3.3 (70B) pour la rédaction créative (High-end GPU).
    - Llama 3.1 (8B) pour l'extraction de métadonnées et classification (Low-cost GPU).

### C. Infrastructure de Données (Souveraineté Suisse)
- **Base de données** : PostgreSQL (Infomaniak Managed) pour le CRM et la persistance des métadonnées.
- **Stockage Objets (S3)** : OpenStack Swift ou S3 compatible (Infomaniak). 
    - *Input* : Upload des photos via Presigned URLs.
    - *Output* : Stockage des brochures PDF finales avec expiration TTL.

## 3. MATRICE DE PROGRAMMATION (STRICTEMENT TECHNIQUE)

### Étape 1 : API Gateway & Backend (Python/Flask)
- [ ] Implémenter l'authentification JWT (JSON Web Tokens).
- [ ] Créer les Endpoints asynchrones (Redis/Celery).
- [ ] Intégrer un Reverse Proxy (Nginx) pour le SSL/TLS.

### Étape 2 : Le Worker IA (Dockerisation)
- [ ] Créer un `Dockerfile` basé sur `nvidia/cuda`.
- [ ] Script de "Warm-up" : Charger Llama 3.3 en VRAM au démarrage du container.
- [ ] Implémenter le Health-check pour vérifier la disponibilité d'Ollama avant d'accepter une tâche.

### Étape 3 : Pipeline PDF & Storage
- [ ] Remplacer `os.path` par `boto3` pour l'interaction avec le stockage S3.
- [ ] Optimisation des images : Pipeline de compression automatique avant injection dans le PDF.
- [ ] Signature numérique des PDF générés pour intégrité.

## 4. INSTRUCTIONS POUR L'IA DÉVELOPPEUSE
- **Priorité 1** : Sécurité des threads. Le verrouillage (Locking) du GPU est impératif si plusieurs requêtes atteignent le même node.
- **Priorité 2** : Gestion d'erreurs. Prévoir des retries automatiques (Exponential Backoff) en cas de timeout de l'API IA.
- **Priorité 3** : Monitoring. Utiliser `Flower` pour monitorer la file d'attente Redis en temps réel.

