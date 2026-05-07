# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import ollama
import pdfkit
import os
import sys
import io
import json
import logging
import subprocess
import threading
from datetime import datetime
from pathlib import Path
from src.core.generation_queue import get_generation_queue

app = Flask(__name__)
CORS(app)

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Configuration des chemins
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_PATH = str(PROJECT_ROOT / 'templates' / 'template.html')
CONFIG_PATH = str(PROJECT_ROOT / 'config' / 'config.json')
PATH_WKHTML = r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe'

# Charger la configuration
def load_config():
    """Charger config.json"""
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Erreur chargement config: {e}")
            return {}
    return {}

APP_CONFIG = load_config()

# Modèle Ollama
MODEL = os.getenv('OLLAMA_MODEL', APP_CONFIG.get('ollama_model', 'llama3.3'))
MAX_TEXT_LENGTH = 5000  # Limite de caractères pour l'input
APP_VERSION = APP_CONFIG.get('app_version', '1.0.0')
APP_NAME = APP_CONFIG.get('app_name', 'WARP')


def _subprocess_kwargs_hidden_on_windows() -> dict:
    """Hide subprocess console windows on Windows."""
    if os.name != "nt":
        return {}
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    return {
        "startupinfo": startupinfo,
        "creationflags": subprocess.CREATE_NO_WINDOW,
    }

# Détection du GPU
def detect_gpu():
    """Détecte si Ollama utilise le GPU et retourne les infos"""
    try:
        hidden = _subprocess_kwargs_hidden_on_windows()
        result = subprocess.run(
            ['ollama', 'list'],
            capture_output=True,
            timeout=5,
            text=True,
            **hidden,
        )
        if result.returncode == 0:
            # Vérifier si nvidia est disponible
            try:
                nvidia_result = subprocess.run(
                    ['nvidia-smi', '--query-gpu=index,name,memory.total,memory.used,memory.free'],
                    capture_output=True,
                    timeout=5,
                    text=True,
                    **hidden,
                )
                if nvidia_result.returncode == 0:
                    return {
                        "gpu_available": True,
                        "gpu_info": nvidia_result.stdout.strip()
                    }
            except:
                pass
        return {
            "gpu_available": False,
            "gpu_info": "Pas de GPU détecté ou nvidia-smi non disponible"
        }
    except:
        return {
            "gpu_available": False,
            "gpu_info": "Impossible de détecter le GPU"
        }

GPU_INFO = detect_gpu()

# Configuration pdfkit
config = None
if os.path.exists(PATH_WKHTML):
    config = pdfkit.configuration(wkhtmltopdf=PATH_WKHTML)
    logger.info("✓ wkhtmltopdf détecté")
else:
    logger.warning("⚠️  wkhtmltopdf non trouvé - tentative de recherche dans PATH système")
    try:
        config = pdfkit.configuration()
        logger.info("✓ wkhtmltopdf trouvé dans PATH système")
    except Exception as e:
        logger.error(f"❌ Erreur configuration PDF : {str(e)}")
        config = None

@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.json
        logger.info("Requête /generate reçue")
        
        if not data:
            logger.warning("Erreur : données JSON non reçues")
            return jsonify({"annonce": "Erreur : données JSON requises"}), 1000
        
        prompt = data.get('texte', '').strip()
        
        if not prompt:
            logger.warning("Erreur : texte vide")
            return jsonify({"annonce": "Erreur : 'texte' requis et non vide"}), 1000
        
        if len(prompt) > MAX_TEXT_LENGTH:
            logger.warning(f"Texte trop long : {len(prompt)} chars (max {MAX_TEXT_LENGTH})")
            return jsonify({"annonce": f"Erreur : texte limité à {MAX_TEXT_LENGTH} caractères"}), 1000
        
        # Appel Ollama (timeout augmenté pour les générations longues)
        logger.info(f"Appel Ollama avec modèle '{MODEL}'...")
        try:
            response = ollama.chat(
                model=MODEL,
                messages=[
                    {'role': 'system', 'content': 'Tu es un expert immobilier de prestige pour Litos Immobilier.'},
                    {'role': 'user', 'content': prompt},
                ],
                stream=False
            )
        except Exception as e:
            if 'timeout' in str(e).lower():
                logger.warning("Timeout Ollama - la génération prend plus de temps")
            raise
        
        annonce = response.get('message', {}).get('content', '')
        
        if not annonce:
            logger.error("Réponse vide d'Ollama")
            return jsonify({"annonce": "Erreur : réponse vide d'Ollama"}), 1000
        
        logger.info(f"✓ Annonce générée ({len(annonce)} chars)")
        return jsonify({"annonce": annonce})
    
    except Exception as e:
        logger.error(f"Erreur dans /generate : {str(e)}")
        return jsonify({"annonce": f"Erreur Serveur (Ollama) : {str(e)}"}), 1000

@app.route('/export_pdf', methods=['POST'])
def export_pdf():
    """Génère une brochure PDF avec l'annonce"""
    try:
        logger.info("Requête /export_pdf reçue")
        if config is None:
            logger.error("wkhtmltopdf non configuré")
            return jsonify({"status": "error", "message": "wkhtmltopdf non configuré"}), 1000
        
        data = request.json
        
        if not data:
            return jsonify({"status": "error", "message": "données JSON requises"}), 1000
        
        annonce = data.get('annonce', '').strip()
        
        if not annonce:
            return jsonify({"status": "error", "message": "'annonce' requise et non vide"}), 1000
        
        if not os.path.exists(TEMPLATE_PATH):
            return jsonify({"status": "error", "message": f"template.html manquant"}), 1000
        
        # Charger et remplir le template
        logger.info(f"Chargement du template : {TEMPLATE_PATH}")
        with open(TEMPLATE_PATH, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Remplir les placeholders de l'annonce
        html_content = html_content.replace('{{TEXTE_IA}}', annonce)
        
        # Remplir les placeholders optionnels pour les caractéristiques du bien
        placeholder_defaults = {
            'SUBTITLE': 'Au cœur de la campagne',
            'TITLE': 'Propriété de prestige',
            'ADDRESS': 'À proximité de Chavannes-sur-Moudon (VD)',
            'ROOMS': 'N/A',
            'HABITABLE': 'N/A',
            'PARCELLE': 'N/A'
        }
        
        # Remplacer les placeholders avec les valeurs fournies ou par défaut
        for key, default_value in placeholder_defaults.items():
            value = data.get(key.lower(), default_value)
            html_content = html_content.replace(f'{{{{{key}}}}}', str(value))
        
        # Générer le PDF
        output_dir = PROJECT_ROOT / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = str(output_dir / "Brochure_Litos.pdf")
        logger.info("Génération du PDF...")
        pdfkit.from_string(html_content, output_path, configuration=config)
        logger.info(f"✓ PDF généré : {output_path}")
        
        return send_file(output_path, as_attachment=True, download_name="Brochure_Litos.pdf", mimetype='application/pdf')
    
    except Exception as e:
        logger.error(f"Erreur dans /export_pdf : {str(e)}")
        return jsonify({"status": "error", "message": f"Erreur PDF : {str(e)}"}), 1000

@app.route('/api/queue/status', methods=['GET'])
def get_queue_status():
    """Retourne l'état de la queue de générations"""
    queue = get_generation_queue()
    status = queue.get_queue_status()
    
    # Convertir datetime en ISO format
    result = {
        "current": status["current"],
        "pending": status["pending"],
        "total_queue": status["total_queue"],
        "recent_completed": [task.to_dict() if hasattr(task, 'to_dict') else task for task in status["recent_completed"]]
    }
    
    return jsonify(result)

@app.route('/api/queue/add', methods=['POST'])
def add_to_queue():
    """Ajoute une tâche de génération à la queue"""
    data = request.json
    
    try:
        queue = get_generation_queue()
        task_id = queue.add_task(
            title=data.get("title", "Generation"),
            description=data.get("description", ""),
            images=data.get("images", []),
            property_data=data.get("property_data", {})
        )
        
        # Démarrer processing si pas déjà en cours
        if not queue.processing:
            queue.start_processing()
        
        return jsonify({
            "success": True,
            "task_id": task_id,
            "message": "Tâche ajoutée à la queue"
        })
    except Exception as e:
        logger.error(f"Erreur ajout queue: {e}")
        return jsonify({"success": False, "error": str(e)}), 400

@app.route('/api/queue/task/<task_id>', methods=['GET'])
def get_task_status(task_id):
    """Retourne le statut d'une tâche spécifique"""
    queue = get_generation_queue()
    task = queue.get_task_status(task_id)
    
    if task:
        return jsonify(task)
    else:
        return jsonify({"error": "Task not found"}), 404

@app.route('/health', methods=['GET'])
def health():
    """Endpoint pour vérifier que le serveur est actif"""
    return jsonify({
        "status": "OK",
        "model": MODEL,
        "pdf_configured": config is not None,
        "template_found": os.path.exists(TEMPLATE_PATH),
        "gpu_available": GPU_INFO.get("gpu_available", False)
    })

@app.route('/api/config', methods=['GET'])
def api_config():
    """Endpoint API pour récupérer la configuration de l'app"""
    import socket
    
    try:
        # Obtenir l'IP locale
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
    except:
        local_ip = "127.0.0.1"
    
    return jsonify({
        "status": "OK",
        "app_name": APP_NAME,
        "app_version": APP_VERSION,
        "server_ip": local_ip,
        "server_port": 5000,
        "server_name": "WARP Server",
        "timestamp": datetime.now().isoformat(),
        "model": MODEL,
        "config": APP_CONFIG
    })

@app.route('/api/analytics', methods=['POST'])
def api_analytics():
    """Endpoint pour recevoir les événements d'analytics du client"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"status": "error", "message": "données JSON requises"}), 1000
        
        event_type = data.get("event")
        user_id = data.get("user_id", "unknown")
        
        logger.info(f"Analytics Event: {event_type} from {user_id}")
        logger.debug(f"  Data: {json.dumps(data)}")
        
        # Stocker dans un fichier analytics.log (optionnel)
        analytics_file = str(PROJECT_ROOT / "output" / "analytics.log")
        try:
            with open(analytics_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(data) + "\n")
        except:
            pass
        
        return jsonify({"status": "OK", "message": "Événement enregistré"})
    
    except Exception as e:
        logger.error(f"Erreur analytics: {e}")
        return jsonify({"status": "error", "message": str(e)}), 1000

@app.route('/info', methods=['GET'])
def info():
    """Documentation des endpoints API"""
    return jsonify({
        "nom": "Litos Immobilier - API Substi.ai",
        "version": "1.0",
        "endpoints": {
            "POST /generate": {
                "description": "Génère une annonce immobilière via IA Ollama",
                "parametres": {
                    "texte": "Description brute du bien (max 5000 chars)"
                },
                "reponse": {
                    "annonce": "Texte rédigé par l'IA"
                }
            },
            "POST /export_pdf": {
                "description": "Génère un PDF avec l'annonce et les caractéristiques du bien",
                "parametres": {
                    "annonce": "Texte de l'annonce (requis)",
                    "subtitle": "Sous-titre du bien (optionnel, défaut: 'Au cœur de la campagne')",
                    "title": "Titre du bien (optionnel, défaut: 'Propriété de prestige')",
                    "address": "Adresse du bien (optionnel)",
                    "rooms": "Nombre de pièces (optionnel)",
                    "habitable": "Surface habitable (optionnel)",
                    "parcelle": "Surface de la parcelle (optionnel)"
                },
                "reponse": "Fichier PDF binaire"
            },
            "GET /health": {
                "description": "Vérification de l'état du serveur",
                "reponse": {
                    "status": "OK",
                    "model": "Modèle IA utilisé",
                    "pdf_configured": "État de wkhtmltopdf",
                    "template_found": "Présence du template HTML"
                }
            }
        }
    })

if __name__ == '__main__':
    logger.info("="*60)
    logger.info("🚀 Serveur Litos Immobilier démarré")
    logger.info(f"📍 URL : http://0.0.0.0:5000")
    logger.info(f"📋 Modèle IA : {MODEL}")
    logger.info(f"📄 Template : {TEMPLATE_PATH}")
    logger.info(f"📊 Limite texte : {MAX_TEXT_LENGTH} caractères")
    
    # Afficher les infos du GPU
    if GPU_INFO.get("gpu_available"):
        logger.info("🎮 GPU NVIDIA détecté :")
        for line in GPU_INFO.get("gpu_info", "").split('\n'):
            if line.strip():
                logger.info(f"   {line}")
    else:
        logger.warning(f"⚠️  {GPU_INFO.get('gpu_info', 'GPU non détecté')}")
    
    logger.info("="*60)
    app.run(host='0.0.0.0', port=5000, debug=False)
