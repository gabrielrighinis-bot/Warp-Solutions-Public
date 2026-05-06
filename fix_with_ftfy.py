#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de correction définitive avec ftfy - WARP Solutions

Utilise la bibliothèque ftfy (Fix Text For You) qui détecte et corrige
intelligemment tous les types de mojibake et problèmes d'encodage.
"""

import os
import sys
from pathlib import Path

try:
    import ftfy
except ImportError:
    print("❌ ftfy n'est pas installé. Lancez: pip install ftfy")
    sys.exit(1)

def fix_file_with_ftfy(filepath):
    """Corrige un fichier avec ftfy"""
    try:
        # Lire en binaire
        with open(filepath, 'rb') as f:
            raw = f.read()
        
        # Supprimer BOM si présent
        had_bom = raw.startswith(b'\xef\xbb\xbf')
        if had_bom:
            raw = raw[3:]
        
        # Décoder
        try:
            text = raw.decode('utf-8')
        except UnicodeDecodeError:
            text = raw.decode('utf-8', errors='replace')
        
        # Utiliser ftfy pour corriger tous les problèmes
        fixed = ftfy.fix_text(text)
        
        # Vérifier si quelque chose a changé
        if fixed == text and not had_bom:
            return None, "OK (déjà propre)"
        
        # Écrire le résultat (UTF-8 sans BOM)
        with open(filepath, 'wb') as f:
            f.write(fixed.encode('utf-8'))
        
        changes = []
        if had_bom:
            changes.append("BOM supprimé")
        if fixed != text:
            changes.append("mojibake corrigé")
        
        return True, ", ".join(changes)
    
    except Exception as e:
        return False, str(e)

def main():
    print("=" * 100)
    print("🔧 CORRECTION DÉFINITIVE D'ENCODAGE AVEC FTFY - WARP SOLUTIONS")
    print("=" * 100)
    print("Utilise la bibliothèque ftfy pour détecter et corriger:")
    print("  - Double-encodage UTF-8 (mojibake)")
    print("  - Caractères corrompus")
    print("  - BOM UTF-8")
    print("=" * 100)
    
    extensions = {'.py', '.json', '.md', '.txt', '.bat', '.nsi', '.html', '.spec', '.ini', '.cfg'}
    ignore_dirs = {'.venv', '__pycache__', '.git', 'build', 'dist', '.pytest_cache', 'venv', 'env'}
    
    fixed = 0
    already_ok = 0
    failed = 0
    
    project_root = Path('.')
    
    files = [f for f in sorted(project_root.rglob('*')) 
             if f.is_file() 
             and f.suffix.lower() in extensions
             and not any(part in f.parts for part in ignore_dirs)]
    
    print(f"\n📋 {len(files)} fichiers à analyser\n")
    
    for filepath in files:
        success, message = fix_file_with_ftfy(filepath)
        if success is True:
            fixed += 1
            print(f"✅ {filepath} - {message}")
        elif success is None:
            already_ok += 1
            # Pas afficher
        else:
            failed += 1
            print(f"❌ {filepath} - {message}")
    
    print("\n" + "=" * 100)
    print(f"📊 RÉSULTATS:")
    print(f"  ✅ Fichiers corrigés: {fixed}")
    print(f"  ✓  Fichiers déjà OK: {already_ok}")
    print(f"  ❌ Fichiers échoués: {failed}")
    print("=" * 100)
    
    if failed == 0:
        print("\n✨ TOUS LES FICHIERS - ENCODAGE PARFAIT!")
        return 0
    return 1

if __name__ == '__main__':
    sys.exit(main())
