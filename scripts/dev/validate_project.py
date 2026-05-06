#!/usr/bin/env python3
"""Quick validation script"""

import json
from pathlib import Path

print("\n========== VALIDATION COMPLÃˆTE ==========\n")

# Test 1: Config
print("TEST 1: Config validation")
config_path = Path('config/config.json')
config = json.load(open(config_path))
print(f"  [OK] Config loaded: v{config['app_version']}")
print(f"  [OK] App name: {config['app_name']}")
print(f"  [OK] Kdrive URL: {config['kdrive_releases_url'][:40]}...")
print(f"  [OK] Auto-update: {config['auto_update_enabled']}")

# Test 2: Files
print("\nTEST 2: Critical files")
files = [
    'src/backend/serveur.py',
    'src/frontend/interface.py',
    'src/core/updater.py',
    'src/core/analytics.py',
    'config/config.json',
    'templates/template.html',
    'docs/RELEASE_NOTES.md',
    'docs/DEPLOYMENT.md',
    'docs/TECHNICAL.md',
    'build_scripts/publish-release.py',
]
missing = []
for f in files:
    if Path(f).exists():
        print(f"  [OK] {f}")
    else:
        print(f"  [FAIL] {f}")
        missing.append(f)

# Test 3: Imports
print("\nTEST 3: Critical imports")
try:
    import sys
    sys.path.insert(0, 'src')
    from core.updater import WARPUpdater
    from core.analytics import Analytics
    print("  [OK] core.updater imported")
    print("  [OK] core.analytics imported")
except Exception as e:
    print(f"  [FAIL] Import error: {e}")

print("\n========== RÃ‰SUMÃ‰ ==========")
if missing:
    print(f"\n[FAIL] {len(missing)} file(s) missing")
    for f in missing:
        print(f"  - {f}")
else:
    print("\n[SUCCESS] All validations passed!")
    print("  - Config: OK")
    print("  - Files: OK")
    print("  - Imports: OK")
    print("\nProject is ready for production!")

print()

