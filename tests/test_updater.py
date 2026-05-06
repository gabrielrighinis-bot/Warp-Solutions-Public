#!/usr/bin/env python3
"""
Test updater.py functionality
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from core.updater import WARPUpdater

def test_updater_initialization():
    """Test that updater initializes correctly"""
    try:
        updater = WARPUpdater()
        
        assert hasattr(updater, 'current_version'), "Updater missing current_version"
        assert hasattr(updater, 'kdrive_url'), "Updater missing kdrive_url"
        assert hasattr(updater, 'auto_update_enabled'), "Updater missing auto_update_enabled"
        
        print(f"[OK] Updater initialization: PASSED")
        print(f"     Version: {updater.current_version}")
        print(f"     Kdrive URL: {updater.kdrive_url[:50] if updater.kdrive_url else '(not set)'}...")
        print(f"     Auto-update enabled: {updater.auto_update_enabled}")
        return True
    except Exception as e:
        print(f"[FAIL] Updater initialization FAILED: {e}")
        return False

def test_version_comparison():
    """Test SemVer version comparison"""
    try:
        updater = WARPUpdater()
        
        # Test cases
        test_cases = [
            ("1.0.1", "1.0.0", True),   # 1.0.1 > 1.0.0
            ("1.1.0", "1.0.9", True),   # 1.1.0 > 1.0.9
            ("2.0.0", "1.9.9", True),   # 2.0.0 > 1.9.9
            ("1.0.0", "1.0.0", False),  # 1.0.0 == 1.0.0
            ("1.0.0", "1.0.1", False),  # 1.0.0 < 1.0.1
        ]
        
        for v1, v2, expected_gt in test_cases:
            result = updater._version_greater(v1, v2)
            assert result == expected_gt, f"Version compare failed: {v1} > {v2} should be {expected_gt}, got {result}"
        
        print("[OK] Version comparison: PASSED")
        return True
    except Exception as e:
        print(f"[FAIL] Version comparison FAILED: {e}")
        return False

def test_updater_methods():
    """Test that updater methods exist and are callable"""
    try:
        updater = WARPUpdater()
        
        # Check methods
        methods = [
            'check_for_updates',
            'download_update',
            'install_update',
            'run_auto_update',
            '_load_config',
            '_version_greater',
            '_verify_checksum'
        ]
        
        for method in methods:
            assert hasattr(updater, method), f"Updater missing method: {method}"
            assert callable(getattr(updater, method)), f"Method {method} not callable"
        
        print("[OK] Updater methods: PASSED")
        return True
    except Exception as e:
        print(f"[FAIL] Updater methods FAILED: {e}")
        return False

if __name__ == "__main__":
    try:
        passed = 0
        total = 3
        
        if test_updater_initialization():
            passed += 1
        if test_version_comparison():
            passed += 1
        if test_updater_methods():
            passed += 1
        
        print(f"\n{'='*50}")
        print(f"Updater tests: {passed}/{total} PASSED")
        
        if passed == total:
            print("[SUCCESS] All updater tests PASSED\n")
            sys.exit(0)
        else:
            print(f"[FAIL] {total - passed} test(s) FAILED\n")
            sys.exit(1)
    except Exception as e:
        print(f"[ERROR] {e}\n")
        sys.exit(1)

