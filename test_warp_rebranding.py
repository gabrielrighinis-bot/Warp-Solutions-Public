#!/usr/bin/env python3
"""
Script de vérification du rebranding IAS -> WARP
Teste que tous les éléments du projet fonctionnent correctement
"""

import sys
import json
import os
from pathlib import Path

# Add project to path
sys.path.insert(0, '.')

def test_config():
    """Test 1: Vérifier config.json"""
    print("\n[TEST 1] Chargement config.json")
    with open('config/config.json', 'r') as f:
        config = json.load(f)
    
    assert config['app_name'] == 'WARP', f"❌ app_name incorrect: {config['app_name']}"
    assert config['display_name'] == 'WARP - I Am Speed', f"❌ display_name incorrect: {config['display_name']}"
    assert config['organization'] == 'WARP solutions', f"❌ organization incorrect: {config['organization']}"
    assert config['app_version'] == '1.1.0-PHASE3', f"❌ version incorrecte: {config['app_version']}"
    
    print("  ✅ config.json valide")
    print(f"     - app_name: {config['app_name']}")
    print(f"     - display_name: {config['display_name']}")
    print(f"     - version: {config['app_version']}")
    return config

def test_imports():
    """Test 2: Vérifier que tous les imports fonctionnent"""
    print("\n[TEST 2] Imports des modules core")
    
    try:
        from src.core.updater import WARPUpdater
        print("  ✅ WARPUpdater importe")
    except ImportError as e:
        print(f"  ❌ Erreur WARPUpdater: {e}")
        return False
    
    try:
        from src.core.analytics import Analytics
        print("  ✅ Analytics importe")
    except ImportError as e:
        print(f"  ❌ Erreur Analytics: {e}")
        return False
    
    try:
        from src.core.generation_queue import get_generation_queue
        print("  ✅ generation_queue importe")
    except ImportError as e:
        print(f"  ❌ Erreur generation_queue: {e}")
        return False
    
    return True

def test_backend():
    """Test 3: Vérifier le backend"""
    print("\n[TEST 3] Backend Flask")
    
    try:
        from src.backend.serveur import app
        print("  ✅ Flask app importe")
        
        # Vérifier que le serveur est configuré correctement
        assert app is not None, "❌ app est None"
        print("  ✅ Flask app est valide")
        return True
    except Exception as e:
        print(f"  ❌ Erreur backend: {e}")
        return False

def test_file_paths(config):
    """Test 4: Vérifier les chemins de fichiers"""
    print("\n[TEST 4] Chemins de fichiers critiques")
    
    critical_paths = [
        'config/config.json',
        'src/core/updater.py',
        'src/frontend/interface.py',
        'src/backend/serveur.py',
        'assets/WARP_launcher_icon.png',
        'build_scripts/WARP-installer.nsi',
        'LANCER_WARP.bat'
    ]
    
    all_exist = True
    for path in critical_paths:
        if os.path.exists(path):
            print(f"  ✅ {path}")
        else:
            print(f"  ❌ {path} - NON TROUVÉ")
            all_exist = False
    
    return all_exist

def test_no_ias_references():
    """Test 5: Vérifier qu'aucune référence à 'IAS' n'existe"""
    print("\n[TEST 5] Absence de références à 'IAS'")
    
    # Extensions à vérifier
    extensions = ['.py', '.json', '.md', '.bat', '.nsi']
    found_ias = []
    
    for root, dirs, files in os.walk('.'):
        # Ignorer les répertoires build et cache
        dirs[:] = [d for d in dirs if d not in ['build', '__pycache__', '.git', '.pytest_cache']]
        
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        if 'IAS' in content or (file.endswith('.py') and 'ias' in content and 'alias' not in filepath):
                            # Compter les occurrences
                            count = content.count('IAS') + content.count('ias')
                            if count > 0 and 'alias' not in filepath:
                                found_ias.append((filepath, count))
                except:
                    pass
    
    if found_ias:
        print(f"  ❌ Références à 'IAS' trouvées:")
        for path, count in found_ias[:5]:  # Afficher max 5
            print(f"     - {path} ({count} occurrences)")
        return False
    else:
        print("  ✅ Aucune référence à 'IAS' trouvée")
        return True

def main():
    """Exécuter tous les tests"""
    print("=" * 80)
    print("🧪 TESTS DE VÉRIFICATION - REBRANDING IAS → WARP")
    print("=" * 80)
    
    results = {
        'config': False,
        'imports': False,
        'backend': False,
        'paths': False,
        'no_ias': False
    }
    
    try:
        config = test_config()
        results['config'] = True
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
    
    try:
        results['imports'] = test_imports()
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
    
    try:
        results['backend'] = test_backend()
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
    
    try:
        config = json.load(open('config/config.json', 'r'))
        results['paths'] = test_file_paths(config)
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
    
    try:
        results['no_ias'] = test_no_ias_references()
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
    
    # Résumé
    print("\n" + "=" * 80)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 80)
    
    for test, passed in results.items():
        status = "✅" if passed else "❌"
        print(f"{status} {test.upper().replace('_', ' ')}: {'PASSÉ' if passed else 'ÉCHOUÉ'}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 80)
    if all_passed:
        print("✅ TOUS LES TESTS PASSENT - PROJET OK!")
    else:
        print("⚠️  CERTAINS TESTS ONT ÉCHOUÉ - VÉRIFIER LES ERREURS")
    print("=" * 80)
    
    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())
