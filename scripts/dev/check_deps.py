#!/usr/bin/env python3
"""Check all dependencies"""

import sys

print("\n========== VÉRIFICATION DES DÉPENDANCES ==========\n")

deps = [
    ('customtkinter', 'GUI framework'),
    ('requests', 'HTTP library'),
    ('pillow', 'Image processing'),
    ('flask', 'Web server'),
    ('flask_cors', 'CORS support'),
    ('pdfkit', 'PDF generation'),
    ('ollama', 'AI integration'),
]

present = []
missing = []

for dep, desc in deps:
    try:
        __import__(dep.replace('-', '_'))
        present.append(dep)
        print(f"[OK] {dep:<20} - {desc}")
    except ImportError:
        missing.append(dep)
        print(f"[WARN] {dep:<20} - {desc} (optional)")

print(f"\n========== RÉSUMÉ DÉPENDANCES ==========")
print(f"Présentes: {len(present)}/{len(deps)}")
print(f"Manquantes: {len(missing)}")

if missing:
    print(f"\nPour installer les manquantes:")
    print(f"  pip install -r requirements.txt")

print()
