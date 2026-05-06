#!/usr/bin/env python3
"""
Test configuration loading and paths
"""

import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

def test_config_load():
    """Test that config.json loads correctly"""
    config_path = Path(__file__).resolve().parent.parent / "config" / "config.json"
    
    assert config_path.exists(), f"config.json not found at {config_path}"
    
    with open(config_path) as f:
        config = json.load(f)
    
    # Check required fields
    required_fields = ["app_name", "app_version", "kdrive_releases_url", "auto_update_enabled"]
    for field in required_fields:
        assert field in config, f"Missing required field: {field}"
    
    assert config["app_name"] == "WARP", "app_name should be 'WARP'"
    assert config["app_version"].startswith("1."), "app_version should follow SemVer"
    
    print("[OK] Config loading: PASSED")
    return True

def test_config_paths():
    """Test that all paths resolve correctly"""
    project_root = Path(__file__).resolve().parent.parent
    
    required_paths = {
        "src/backend": project_root / "src" / "backend",
        "src/frontend": project_root / "src" / "frontend",
        "src/core": project_root / "src" / "core",
        "config": project_root / "config",
        "templates": project_root / "templates",
    }
    
    for name, path in required_paths.items():
        assert path.exists(), f"Missing path: {name} at {path}"
    
    print("[OK] Path resolution: PASSED")
    return True

def test_config_version_format():
    """Test that version follows SemVer"""
    config_path = Path(__file__).resolve().parent.parent / "config" / "config.json"
    with open(config_path) as f:
        config = json.load(f)
    
    version = config["app_version"]
    parts = version.split(".")
    
    assert len(parts) == 3, f"Version should be MAJOR.MINOR.PATCH, got {version}"
    
    for part in parts:
        assert part.isdigit(), f"Version parts must be numeric, got {part}"
    
    print(f"[OK] Version format ({version}): PASSED")
    return True

if __name__ == "__main__":
    try:
        test_config_load()
        test_config_paths()
        test_config_version_format()
        print("\n[SUCCESS] All config tests PASSED\n")
        sys.exit(0)
    except AssertionError as e:
        print(f"\n[FAIL] Test FAILED: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {e}\n")
        sys.exit(1)

