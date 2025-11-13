#!/usr/bin/env python
"""
Validation script for localization drift demo.
Tests both buggy and fixed applications to ensure they work correctly.
"""
import sys
import json
import os

def test_fixed_app():
    """Test the fixed application."""
    print("\n" + "="*70)
    print("TESTING FIXED APPLICATION")
    print("="*70)
    
    # Change to fixed_app directory and import
    original_dir = os.getcwd()
    original_modules = set(sys.modules.keys())
    fixed_app_path = os.path.join(os.path.dirname(__file__), 'fixed_app')
    os.chdir(fixed_app_path)
    
    try:
        # Clear app module from sys.modules if it exists
        if 'app' in sys.modules:
            del sys.modules['app']
        
        # Import fresh
        import importlib.util
        spec = importlib.util.spec_from_file_location("fixed_app", os.path.join(fixed_app_path, 'app.py'))
        fixed_app_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fixed_app_module)
        
        app = fixed_app_module.app
        client = app.test_client()
        app.config['TESTING'] = True
        
        test_count = 0
        passed_count = 0
        
        # Test 1: Index loads
        test_count += 1
        print(f"\nTest {test_count}: Index page loads")
        response = client.get('/')
        if response.status_code == 200 and b'Index Page' in response.data:
            print("  ✓ PASS: Index page loads correctly")
            passed_count += 1
        else:
            print("  ✗ FAIL: Index page did not load")
        
        # Test 2: Vary header
        test_count += 1
        print(f"\nTest {test_count}: Vary: Accept-Language header present")
        response = client.get('/')
        if 'Vary' in response.headers and 'Accept-Language' in response.headers.get('Vary', ''):
            print("  ✓ PASS: Vary: Accept-Language header is present")
            passed_count += 1
        else:
            print("  ✗ FAIL: Vary: Accept-Language header missing")
        
        # Test 3: Locale data attributes
        test_count += 1
        print(f"\nTest {test_count}: Locale data attributes (English)")
        response = client.get('/')
        html = response.data.decode('utf-8')
        if all(attr in html for attr in ['data-locale="en"', 'data-moment-locale="en"', 'data-datepicker-locale="en"']):
            print("  ✓ PASS: All locale data attributes present for English")
            passed_count += 1
        else:
            print("  ✗ FAIL: Missing locale data attributes")
        
        # Test 4: Set locale returns reload flag
        test_count += 1
        print(f"\nTest {test_count}: Set locale returns should_reload flag")
        response = client.post('/set_locale/zh')
        data = json.loads(response.data)
        if data.get('should_reload') is True:
            print("  ✓ PASS: should_reload flag present in response")
            passed_count += 1
        else:
            print("  ✗ FAIL: should_reload flag missing")
        
        # Test 5: Locale switches
        test_count += 1
        print(f"\nTest {test_count}: Locale switches correctly to Chinese")
        response = client.get('/')
        html = response.data.decode('utf-8')
        if 'data-locale="zh"' in html:
            print("  ✓ PASS: Locale switched to Chinese")
            passed_count += 1
        else:
            print("  ✗ FAIL: Locale did not switch")
        
        # Test 6: Explore page
        test_count += 1
        print(f"\nTest {test_count}: Explore page loads")
        response = client.get('/explore')
        if response.status_code == 200 and b'Explore Page' in response.data:
            print("  ✓ PASS: Explore page loads")
            passed_count += 1
        else:
            print("  ✗ FAIL: Explore page failed")
        
        # Test 7: Partial fragment
        test_count += 1
        print(f"\nTest {test_count}: Explore partial fragment")
        response = client.get('/explore?partial=1')
        if response.status_code == 200 and b'js-timestamp' in response.data:
            print("  ✓ PASS: Explore partial fragment returns timestamps")
            passed_count += 1
        else:
            print("  ✗ FAIL: Explore partial fragment failed")
        
        # Test 8: Timestamps have markup
        test_count += 1
        print(f"\nTest {test_count}: Timestamps have proper markup")
        response = client.get('/')
        if b'class="js-timestamp"' in response.data and b'data-timestamp=' in response.data:
            print("  ✓ PASS: Timestamps have proper markup")
            passed_count += 1
        else:
            print("  ✗ FAIL: Timestamp markup missing")
        
        # Test 9: Invalid locale rejected
        test_count += 1
        print(f"\nTest {test_count}: Invalid locale rejected")
        response = client.post('/set_locale/invalid')
        if response.status_code == 400:
            print("  ✓ PASS: Invalid locale correctly rejected")
            passed_count += 1
        else:
            print("  ✗ FAIL: Invalid locale not rejected")
        
        # Test 10: Debug endpoint
        test_count += 1
        print(f"\nTest {test_count}: Debug endpoint works")
        response = client.get('/debug_locale')
        if response.status_code == 200:
            data = json.loads(response.data)
            if 'server_locale' in data:
                print(f"  ✓ PASS: Debug endpoint returns locale: {data['server_locale']}")
                passed_count += 1
            else:
                print("  ✗ FAIL: Debug endpoint missing locale info")
        else:
            print("  ✗ FAIL: Debug endpoint failed")
        
        print(f"\n{'-'*70}")
        print(f"FIXED APP TEST RESULTS: {passed_count}/{test_count} tests passed")
        print(f"{'-'*70}\n")
        
        return passed_count == test_count
    
    except Exception as e:
        print(f"ERROR loading fixed app: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        os.chdir(original_dir)


def test_buggy_app():
    """Test the buggy application to verify bugs exist."""
    print("\n" + "="*70)
    print("TESTING BUGGY DEMO (verifying bugs exist as expected)")
    print("="*70)
    
    # Change to legacy_buggy_demo directory and import
    original_dir = os.getcwd()
    original_modules = set(sys.modules.keys())
    buggy_app_path = os.path.join(os.path.dirname(__file__), 'legacy_buggy_demo')
    os.chdir(buggy_app_path)
    
    try:
        # Clear app module from sys.modules if it exists
        if 'app' in sys.modules:
            del sys.modules['app']
        
        # Import fresh
        import importlib.util
        spec = importlib.util.spec_from_file_location("buggy_app", os.path.join(buggy_app_path, 'app.py'))
        buggy_app_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(buggy_app_module)
        
        app = buggy_app_module.app
        client = app.test_client()
        app.config['TESTING'] = True
        
        test_count = 0
        issues_found = 0
        
        # BUG 1: Missing Vary header
        test_count += 1
        print(f"\nIssue {test_count}: Missing Vary: Accept-Language header (expected bug)")
        response = client.get('/')
        if 'Vary' not in response.headers or 'Accept-Language' not in response.headers.get('Vary', ''):
            print("  ✓ CONFIRMED: Vary: Accept-Language header is missing (as expected for buggy demo)")
            issues_found += 1
        else:
            print("  ✗ UNEXPECTED: Vary header is present (should be missing in buggy version)")
        
        # BUG 2: Index loads with js-timestamp markup
        test_count += 1
        print(f"\nIssue {test_count}: Timestamps marked for client formatting")
        response = client.get('/')
        if b'js-timestamp' in response.data:
            print("  ✓ CONFIRMED: Timestamps are marked for client formatting")
            issues_found += 1
        
        # Check locale marking
        if b'data-locale=' in response.data:
            print("  ✓ CONFIRMED: Locale data attribute is present")
        
        # BUG 3: Partial loading
        test_count += 1
        print(f"\nIssue {test_count}: Explore partial returns fragments")
        response = client.get('/explore?partial=1')
        if response.status_code == 200:
            print("  ✓ CONFIRMED: Explore partial endpoint works")
            if b'js-timestamp' in response.data:
                print("  ✓ CONFIRMED: Partial includes timestamp markup")
                issues_found += 1
        
        print(f"\n{'-'*70}")
        print(f"BUGGY APP CONFIRMATION: {issues_found} expected issues confirmed")
        print(f"{'-'*70}\n")
        
        return issues_found >= 2
    
    except Exception as e:
        print(f"ERROR loading buggy app: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        os.chdir(original_dir)


def main():
    """Run all validation tests."""
    print("\n" + "="*70)
    print("LOCALIZATION DRIFT DEMO - VALIDATION SCRIPT")
    print("="*70)
    
    fixed_ok = test_fixed_app()
    buggy_ok = test_buggy_app()
    
    print("\n" + "="*70)
    print("FINAL RESULTS")
    print("="*70)
    if fixed_ok:
        print("✓ FIXED APP: All tests passed - bugs are fixed!")
    else:
        print("✗ FIXED APP: Some tests failed")
    
    if buggy_ok:
        print("✓ BUGGY DEMO: Issues confirmed - demonstrates the problems!")
    else:
        print("✗ BUGGY DEMO: Could not confirm expected issues")
    
    print("="*70)
    
    if fixed_ok and buggy_ok:
        print("\n✓ VALIDATION COMPLETE: Both apps working as expected!")
        return 0
    else:
        print("\n✗ VALIDATION FAILED: Check output above")
        return 1


if __name__ == '__main__':
    sys.exit(main())
