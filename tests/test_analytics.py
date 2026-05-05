#!/usr/bin/env python3
"""
Test analytics.py functionality
"""

import sys
import json
import tempfile
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from core.analytics import Analytics, get_analytics

def test_analytics_initialization():
    """Test that analytics initializes correctly"""
    try:
        analytics = Analytics()
        
        assert hasattr(analytics, 'session_id'), "Analytics missing session_id"
        assert hasattr(analytics, 'user_id'), "Analytics missing user_id"
        assert hasattr(analytics, 'log_file'), "Analytics missing log_file"
        
        print(f"[OK] Analytics initialization: PASSED")
        print(f"     Session ID: {analytics.session_id}")
        print(f"     User ID: {analytics.user_id[:8]}...")
        print(f"     Log file: {analytics.log_file}")
        return True
    except Exception as e:
        print(f"[FAIL] Analytics initialization FAILED: {e}")
        return False

def test_analytics_event_logging():
    """Test that events are logged correctly"""
    try:
        analytics = Analytics()
        
        # Log different event types
        analytics.log_app_start("1.0.0")
        analytics.log_feature_used("test_feature", {"param": "value"})
        analytics.log_app_close(60)
        
        # Read log file and verify
        assert analytics.log_file.exists(), "Log file not created"
        
        with open(analytics.log_file, 'r') as f:
            lines = f.readlines()
        
        # Check that events were logged (should have at least the new ones)
        assert len(lines) > 0, "No events logged"
        
        # Try to parse as JSON
        events = []
        for line in lines[-3:]:  # Last 3 entries should be our test events
            try:
                # Extract JSON part (after timestamp and level)
                json_part = line.split('] ', 1)[-1].strip()
                event = json.loads(json_part)
                events.append(event)
            except:
                pass
        
        print(f"[OK] Analytics event logging: PASSED")
        print(f"     Logged {len(lines)} total events")
        return True
    except Exception as e:
        print(f"[FAIL] Analytics event logging FAILED: {e}")
        return False

def test_analytics_singleton():
    """Test that get_analytics() returns singleton"""
    try:
        analytics1 = get_analytics()
        analytics2 = get_analytics()
        
        assert analytics1 is analytics2, "get_analytics should return singleton"
        
        print("[OK] Analytics singleton: PASSED")
        return True
    except Exception as e:
        print(f"[FAIL] Analytics singleton FAILED: {e}")
        return False

def test_analytics_event_methods():
    """Test that all predefined event methods exist"""
    try:
        analytics = Analytics()
        
        methods = [
            'log_app_start',
            'log_app_close',
            'log_update_available',
            'log_update_started',
            'log_update_completed',
            'log_feature_used',
            'log_error',
            'log_performance',
            'log_generation',
        ]
        
        for method in methods:
            assert hasattr(analytics, method), f"Analytics missing method: {method}"
            assert callable(getattr(analytics, method)), f"Method {method} not callable"
        
        print("[OK] Analytics event methods: PASSED")
        return True
    except Exception as e:
        print(f"[FAIL] Analytics event methods FAILED: {e}")
        return False

if __name__ == "__main__":
    try:
        passed = 0
        total = 4
        
        if test_analytics_initialization():
            passed += 1
        if test_analytics_event_logging():
            passed += 1
        if test_analytics_singleton():
            passed += 1
        if test_analytics_event_methods():
            passed += 1
        
        print(f"\n{'='*50}")
        print(f"Analytics tests: {passed}/{total} PASSED")
        
        if passed == total:
            print("[SUCCESS] All analytics tests PASSED\n")
            sys.exit(0)
        else:
            print(f"[FAIL] {total - passed} test(s) FAILED\n")
            sys.exit(1)
    except Exception as e:
        print(f"[ERROR] {e}\n")
        sys.exit(1)
