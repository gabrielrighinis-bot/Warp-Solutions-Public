# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
Generation queue manager for WARP
Permet de mettre en file d'attente plusieurs gÃ©nÃ©rations PDF
"""

import threading
import time
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass
import requests
import logging

logger = logging.getLogger(__name__)

@dataclass
class GenerationTask:
    """Une tÃ¢che de gÃ©nÃ©ration en attente"""
    task_id: str
    title: str
    description: str
    num_images: int
    created_at: datetime
    status: str = "PENDING"  # PENDING, PROCESSING, COMPLETED, ERROR
    progress: int = 0
    result_url: Optional[str] = None
    error_message: Optional[str] = None
    
    def to_dict(self):
        """Convertir en dict pour JSON"""
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description[:100] + "...",
            "num_images": self.num_images,
            "created_at": self.created_at.isoformat(),
            "status": self.status,
            "progress": self.progress,
            "result_url": self.result_url,
            "error_message": self.error_message
        }

class GenerationQueue:
    """Gestionnaire de queue de gÃ©nÃ©rations PDF"""
    
    def __init__(self, server_url: str = "http://localhost:5000"):
        self.server_url = server_url
        self.queue: List[GenerationTask] = []
        self.processing = False
        self.current_task: Optional[GenerationTask] = None
        self.completed_tasks: Dict[str, GenerationTask] = {}
        self.lock = threading.Lock()
        self.worker_thread = None
        
    def add_task(self, title: str, description: str, images: List, 
                 property_data: Dict) -> str:
        """Ajouter une tÃ¢che Ã  la queue"""
        task_id = f"task_{int(time.time() * 1000)}"
        task = GenerationTask(
            task_id=task_id,
            title=title,
            description=description,
            num_images=len(images),
            created_at=datetime.now(),
            status="PENDING"
        )
        
        with self.lock:
            self.queue.append(task)
            logger.info(f"Task {task_id} added to queue (position: {len(self.queue)})")
        
        return task_id
    
    def get_queue_status(self) -> Dict:
        """Retourne l'Ã©tat actuel de la queue"""
        with self.lock:
            return {
                "current": self.current_task.to_dict() if self.current_task else None,
                "pending": len([t for t in self.queue if t.status == "PENDING"]),
                "total_queue": len(self.queue),
                "recent_completed": list(self.completed_tasks.values())[-5:],
            }
    
    def get_task_status(self, task_id: str) -> Optional[Dict]:
        """Retourne le statut d'une tÃ¢che spÃ©cifique"""
        with self.lock:
            # Chercher dans la queue
            for task in self.queue:
                if task.task_id == task_id:
                    return task.to_dict()
            
            # Chercher dans les complÃ©tÃ©es
            if task_id in self.completed_tasks:
                return self.completed_tasks[task_id].to_dict()
        
        return None
    
    def start_processing(self):
        """DÃ©marre le traitement de la queue en background"""
        if self.processing:
            return
        
        self.processing = True
        self.worker_thread = threading.Thread(
            target=self._process_queue,
            daemon=True
        )
        self.worker_thread.start()
        logger.info("Queue processing started")
    
    def stop_processing(self):
        """ArrÃªte le traitement de la queue"""
        self.processing = False
        logger.info("Queue processing stopped")
    
    def _process_queue(self):
        """Process la queue en continu"""
        while self.processing:
            with self.lock:
                if not self.queue:
                    time.sleep(1)
                    continue
                
                self.current_task = self.queue.pop(0)
            
            try:
                self._process_task(self.current_task)
                self.current_task.status = "COMPLETED"
            except Exception as e:
                self.current_task.status = "ERROR"
                self.current_task.error_message = str(e)
                logger.error(f"Task {self.current_task.task_id} error: {e}")
            
            # Archiver la tÃ¢che
            with self.lock:
                self.completed_tasks[self.current_task.task_id] = self.current_task
                self.current_task = None
    
    def _process_task(self, task: GenerationTask):
        """Traiter une tÃ¢che de gÃ©nÃ©ration"""
        logger.info(f"Processing task {task.task_id}: {task.title}")
        task.status = "PROCESSING"
        task.progress = 25
        
        # Attendre et gÃ©nÃ©rer le PDF (placeholder)
        # En rÃ©alitÃ©, Ã§a appelle serveur.py /export_pdf
        time.sleep(2)
        
        task.progress = 100
        task.result_url = f"/output/{task.task_id}.pdf"
        logger.info(f"Task {task.task_id} completed")

# Instance globale
_queue_instance = None

def get_generation_queue():
    """Obtenir l'instance globale"""
    global _queue_instance
    if _queue_instance is None:
        _queue_instance = GenerationQueue()
    return _queue_instance

