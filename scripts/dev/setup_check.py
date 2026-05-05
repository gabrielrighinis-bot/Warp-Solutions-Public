#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuration et vérification du projet Litos Immobilier
Exécutez ce script pour vérifier que tout est correctement configuré
"""

import os
import sys
import json
import subprocess
from pathlib import Path

class SetupChecker:
    def __init__(self):
        self.project_dir = Path(__file__).resolve().parents[2]
        self.checks_passed = []
        self.checks_failed = []
    
    def check_python_version(self):
        """Vérifier la version de Python"""
        version = sys.version_info
        if version.major >= 3 and version.minor >= 10:
            self.checks_passed.append(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        else:
            self.checks_failed.append(f"✗ Python {version.major}.{version.minor} (minimum 3.10 requis)")
    
    def check_files_exist(self):
        """Vérifier que les fichiers essentiels existent"""
        required_files = [
            'src/backend/serveur.py',
            'src/frontend/interface.py',
            'templates/template.html',
            'config/config.json',
            'requirements.txt'
        ]
        for file in required_files:
            path = self.project_dir / Path(file)
            if path.exists():
                self.checks_passed.append(f"✓ Fichier trouvé : {file}")
            else:
                self.checks_failed.append(f"✗ Fichier manquant : {file}")
    
    def check_imports(self):
        """Vérifier que les imports critiques sont disponibles"""
        imports_to_check = {
            'flask': 'Flask',
            'flask_cors': 'Flask-CORS',
            'customtkinter': 'CustomTkinter',
            'requests': 'Requests',
            'pdfkit': 'PDFKit',
        }
        
        for module, name in imports_to_check.items():
            try:
                __import__(module)
                self.checks_passed.append(f"✓ {name} installé")
            except ImportError:
                self.checks_failed.append(f"✗ {name} manquant - exécutez: pip install -r requirements.txt")
    
    def check_wkhtmltopdf(self):
        """Vérifier que wkhtmltopdf est installé"""
        path = Path(r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe')
        if path.exists():
            self.checks_passed.append(f"✓ wkhtmltopdf trouvé")
        else:
            self.checks_failed.append(f"✗ wkhtmltopdf non trouvé - installer depuis https://wkhtmltopdf.org")
    
    def check_ollama(self):
        """Vérifier qu'Ollama est accessible"""
        try:
            result = subprocess.run(
                ['ollama', 'list'],
                capture_output=True,
                timeout=5,
                text=True
            )
            if result.returncode == 0:
                self.checks_passed.append(f"✓ Ollama détecté et accessible")
                if 'llama3.3' in result.stdout or 'llama2' in result.stdout:
                    self.checks_passed.append(f"✓ Modèle Ollama détecté")
                else:
                    self.checks_failed.append(f"✗ Aucun modèle détecté - exécutez: ollama pull llama3.3")
            else:
                self.checks_failed.append(f"✗ Ollama détecté mais erreur: {result.stderr}")
        except FileNotFoundError:
            self.checks_failed.append(f"✗ Ollama non trouvé - installer depuis https://ollama.ai")
        except subprocess.TimeoutExpired:
            self.checks_failed.append(f"✗ Ollama timeout - vérifiez qu'il est lancé avec 'ollama serve'")
    
    def print_report(self):
        """Afficher le rapport de configuration"""
        print("\n" + "="*60)
        print("  LITOS IMMOBILIER - RAPPORT DE CONFIGURATION")
        print("="*60 + "\n")
        
        if self.checks_passed:
            print("✓ VÉRIFICATIONS RÉUSSIES:")
            for check in self.checks_passed:
                print(f"  {check}")
        
        if self.checks_failed:
            print("\n✗ PROBLÈMES DÉTECTÉS:")
            for check in self.checks_failed:
                print(f"  {check}")
        
        print("\n" + "="*60)
        if self.checks_failed:
            print("⚠️  RÉSOLUTION REQUISE AVANT DE DÉMARRER")
            print("="*60 + "\n")
            return False
        else:
            print("✅ TOUT EST CONFIGURÉ - PRÊT À DÉMARRER!")
            print("="*60 + "\n")
            print("Instructions de démarrage:")
            print("  1. Terminal 1: python src/backend/serveur.py")
            print("  2. Terminal 2: python src/frontend/interface.py")
            print("\n")
            return True

def main():
    checker = SetupChecker()
    checker.check_python_version()
    checker.check_files_exist()
    checker.check_imports()
    checker.check_wkhtmltopdf()
    checker.check_ollama()
    
    success = checker.print_report()
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
