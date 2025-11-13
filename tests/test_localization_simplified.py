"""
Simplified comprehensive test suite for localization drift demonstration.

This test suite verifies both the buggy and fixed implementations.
Tests can be run with: pytest tests/test_localization.py -v
"""
import pytest
import json
import os
import sys
import importlib.util


# Test the fixed app in the fixed_app directory
@pytest.fixture
def fixed_app_client():
    """Test client for the fixed Flask app."""
    # Load the fixed app using importlib to avoid caching issues
    fixed_app_path = os.path.join(os.path.dirname(__file__), '..', 'fixed_app', 'app.py')
    spec = importlib.util.spec_from_file_location("fixed_app_module", fixed_app_path)
    fixed_app_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixed_app_module)
    
    app = fixed_app_module.app
    app.config['TESTING'] = True
    return app.test_client()


# Test the buggy app in the legacy_buggy_demo directory
@pytest.fixture
def buggy_app_client():
    """Test client for the buggy legacy Flask app."""
    # Load the buggy app using importlib to avoid caching issues
    buggy_app_path = os.path.join(os.path.dirname(__file__), '..', 'legacy_buggy_demo', 'app.py')
    spec = importlib.util.spec_from_file_location("buggy_app_module", buggy_app_path)
    buggy_app_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(buggy_app_module)
    
    app = buggy_app_module.app
    app.config['TESTING'] = True
    return app.test_client()


# ============================================================================
# BUGGY DEMO TESTS - Document the problems
# ============================================================================

class TestBuggyDemoBehavior:
    """
    Tests that document and reproduce the broken behavior in the legacy app.
    These tests validate that the bugs actually exist as intended.
    """
    
    def test_buggy_app_loads(self, buggy_app_client):
        """Verify buggy app index page loads."""
        response = buggy_app_client.get('/')
        assert response.status_code == 200
        # Check that it's a Flask response
        assert b'Locale Drift' in response.data
    
    def test_buggy_missing_vary_header(self, buggy_app_client):
        """
        BUG #4: Missing Vary: Accept-Language header.
        
        The buggy app intentionally does NOT add Vary: Accept-Language,
        allowing browser/CDN caches to serve wrong-locale content.
        """
        response = buggy_app_client.get('/')
        # This is the bug - Vary: Accept-Language should be present but isn't
        if 'Vary' in response.headers:
            # If Vary header exists, Accept-Language should be in it
            # But the buggy version intentionally omits it
            assert 'Accept-Language' not in response.headers.get('Vary', '')
    
    def test_buggy_index_has_timestamp_markup(self, buggy_app_client):
        """Verify buggy app index has timestamp markup for client formatting."""
        response = buggy_app_client.get('/')
        assert b'js-timestamp' in response.data
        assert b'data-timestamp=' in response.data
    
    def test_buggy_partial_explore_returns_fragment(self, buggy_app_client):
        """
        BUG #2: SPA partial not re-formatted.
        
        /explore?partial=1 returns HTML fragment without re-running formatTimestamps().
        The frontend would need to call formatTimestamps() but doesn't.
        """
        response = buggy_app_client.get('/explore?partial=1')
        assert response.status_code == 200
        # Fragment should have timestamps
        assert b'js-timestamp' in response.data
        assert b'data-timestamp=' in response.data
        # But in the buggy app, JavaScript doesn't re-format after injection


# ============================================================================
# FIXED APPLICATION TESTS - Verify all bugs are solved
# ============================================================================

class TestFixedApplicationFunctionality:
    """
    Tests for the fixed application.
    These tests verify that all localization drift problems are resolved.
    """
    
    def test_fixed_app_loads(self, fixed_app_client):
        """Verify fixed app loads correctly."""
        response = fixed_app_client.get('/')
        assert response.status_code == 200
        # Check that it's a Flask response with expected content
        assert b'Locale Drift' in response.data
        assert b'Index Page' in response.data or b'Posts' in response.data
    
    def test_fixed_index_page(self, fixed_app_client):
        """Test fixed app index page content."""
        response = fixed_app_client.get('/')
        assert response.status_code == 200
        assert b'Index Page' in response.data
        assert b'Posts' in response.data
    
    def test_fixed_explore_page(self, fixed_app_client):
        """Test fixed app explore page content."""
        response = fixed_app_client.get('/explore')
        assert response.status_code == 200
        assert b'Explore Page' in response.data
    
    # ====== FIX #4: Cache Headers ======
    
    def test_fixed_has_vary_header(self, fixed_app_client):
        """
        FIX #4: Verify Vary: Accept-Language header is present.
        This prevents cache misses across locales.
        """
        response = fixed_app_client.get('/')
        # Fixed app should include Vary header for localized HTML
        assert 'Vary' in response.headers
        assert 'Accept-Language' in response.headers.get('Vary', '')
    
    def test_fixed_explore_has_vary_header(self, fixed_app_client):
        """Verify Vary header is also present on explore page."""
        response = fixed_app_client.get('/explore')
        assert 'Vary' in response.headers
        assert 'Accept-Language' in response.headers.get('Vary', '')
    
    # ====== FIX #1: Backend/Frontend Locale Sync ======
    
    def test_fixed_set_locale_returns_reload_flag(self, fixed_app_client):
        """
        FIX #1: /set_locale returns should_reload=True to signal page reload.
        This ensures frontend and backend locales stay in sync.
        """
        response = fixed_app_client.post('/set_locale/zh')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['ok'] is True
        assert data['lang'] == 'zh'
        assert data.get('should_reload') is True  # FIX: Signal to reload
    
    def test_fixed_locale_in_session(self, fixed_app_client):
        """Verify locale change persists in session."""
        # Set to Chinese
        fixed_app_client.post('/set_locale/zh')
        
        # Next request should use Chinese
        response = fixed_app_client.get('/')
        assert b'data-locale="zh"' in response.data
        
        # Switch back to English
        fixed_app_client.post('/set_locale/en')
        response = fixed_app_client.get('/')
        assert b'data-locale="en"' in response.data
    
    # ====== FIX #1 & #3: Locale Data Attributes ======
    
    def test_fixed_data_attributes_english(self, fixed_app_client):
        """
        FIX #1 & #3: Verify data attributes for English locale.
        These enable proper client-side configuration.
        """
        response = fixed_app_client.get('/')
        html = response.data.decode('utf-8')
        
        # All data attributes should be present for client config
        assert 'data-locale="en"' in html
        assert 'data-moment-locale="en"' in html
        assert 'data-datepicker-locale="en"' in html
        assert 'data-datepicker-format="mm/dd/yyyy"' in html
    
    def test_fixed_data_attributes_chinese(self, fixed_app_client):
        """
        FIX #1 & #3: Verify data attributes for Chinese locale.
        """
        fixed_app_client.post('/set_locale/zh')
        response = fixed_app_client.get('/')
        html = response.data.decode('utf-8')
        
        # Chinese locale configuration
        assert 'data-locale="zh"' in html
        assert 'data-moment-locale="zh-cn"' in html
        assert 'data-datepicker-locale="zh-CN"' in html
        assert 'data-datepicker-format="yyyy-mm-dd"' in html
    
    # ====== FIX #2: SPA Re-formatting ======
    
    def test_fixed_timestamps_have_markup(self, fixed_app_client):
        """Verify timestamps have proper markup for client re-formatting."""
        response = fixed_app_client.get('/')
        assert b'class="js-timestamp"' in response.data
        assert b'data-timestamp=' in response.data
    
    def test_fixed_explore_partial_fragment(self, fixed_app_client):
        """
        FIX #2: Verify /explore?partial=1 returns properly formatted fragment.
        """
        response = fixed_app_client.get('/explore?partial=1')
        assert response.status_code == 200
        # Fragment should have timestamp markup for re-formatting
        assert b'js-timestamp' in response.data
        assert b'data-timestamp=' in response.data
        # And it's just the fragment, no full page structure
        assert b'explore-list' in response.data
    
    # ====== Locale Switching and Consistency ======
    
    def test_fixed_accept_language_respected(self, fixed_app_client):
        """Verify Accept-Language header is respected."""
        response = fixed_app_client.get('/', headers={'Accept-Language': 'zh-CN'})
        # Should use Chinese when requested via Accept-Language
        assert b'data-locale="zh' in response.data
    
    def test_fixed_session_overrides_accept_language(self, fixed_app_client):
        """Verify session locale takes precedence over Accept-Language."""
        # Set session to English
        fixed_app_client.post('/set_locale/en')
        
        # Even with Accept-Language: zh, should use English from session
        response = fixed_app_client.get('/', headers={'Accept-Language': 'zh-CN'})
        assert b'data-locale="en"' in response.data
    
    def test_fixed_locale_consistent_across_pages(self, fixed_app_client):
        """Verify locale is consistent across different pages."""
        fixed_app_client.post('/set_locale/zh')
        
        index = fixed_app_client.get('/')
        explore = fixed_app_client.get('/explore')
        
        # Both pages should use same locale
        assert b'data-locale="zh"' in index.data
        assert b'data-locale="zh"' in explore.data
    
    # ====== Invalid Inputs ======
    
    def test_fixed_invalid_locale_rejected(self, fixed_app_client):
        """Verify invalid locale codes are rejected."""
        response = fixed_app_client.post('/set_locale/invalid')
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['ok'] is False
    
    # ====== Debug Endpoint ======
    
    def test_fixed_debug_endpoint(self, fixed_app_client):
        """Verify debug endpoint provides locale information."""
        fixed_app_client.post('/set_locale/zh')
        response = fixed_app_client.get('/debug_locale')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'server_locale' in data
        assert data['server_locale'] == 'zh'
        assert 'server_time_utc' in data


# ============================================================================
# SCENARIO TESTS - Realistic User Workflows
# ============================================================================

class TestUserScenarios:
    """
    High-level tests that simulate realistic user interactions.
    """
    
    def test_user_loads_page_in_english(self, fixed_app_client):
        """Scenario: User loads page with default (English) locale."""
        response = fixed_app_client.get('/')
        assert response.status_code == 200
        assert b'data-locale="en"' in response.data
        assert b'FIXED' in response.data
    
    def test_user_switches_language(self, fixed_app_client):
        """Scenario: User switches language via button."""
        # Load page
        response1 = fixed_app_client.get('/')
        assert b'data-locale="en"' in response1.data
        
        # Switch language
        set_response = fixed_app_client.post('/set_locale/zh')
        data = json.loads(set_response.data)
        assert data['should_reload'] is True  # Signal to reload
        
        # After reload (simulated by next request with same session)
        response2 = fixed_app_client.get('/')
        assert b'data-locale="zh"' in response2.data
        assert b'data-datepicker-locale="zh-CN"' in response2.data
    
    def test_user_navigates_spa_style(self, fixed_app_client):
        """Scenario: User navigates using SPA-style AJAX."""
        # Set Chinese locale
        fixed_app_client.post('/set_locale/zh')
        
        # Load partial (like SPA would do)
        response = fixed_app_client.get('/explore?partial=1')
        assert response.status_code == 200
        assert b'js-timestamp' in response.data
        
        # Verify timestamps are present for re-formatting
        assert b'data-timestamp=' in response.data
    
    def test_user_uses_multiple_browsers(self):
        """
        Scenario: Multiple users or same user on different browsers.
        Each should maintain independent locale sessions.
        """
        from fixed_app.app import app
        app.config['TESTING'] = True
        
        client1 = app.test_client()
        client2 = app.test_client()
        
        # Client 1 uses English
        client1.post('/set_locale/en')
        response1 = client1.get('/')
        assert b'data-locale="en"' in response1.data
        
        # Client 2 uses Chinese (independent session)
        client2.post('/set_locale/zh')
        response2 = client2.get('/')
        assert b'data-locale="zh"' in response2.data
        
        # Verify independence
        response1_again = client1.get('/')
        assert b'data-locale="en"' in response1_again.data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
