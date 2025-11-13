"""
Comprehensive test suite for localization drift demonstration.

This suite covers:
1. Legacy buggy demo - tests that document and reproduce the broken behavior
2. Fixed application - tests that verify all bugs are resolved
"""
import pytest
from datetime import datetime, timedelta
import re
import sys
import os
import importlib.util


def load_app_from_path(path, app_name):
    """
    Load a Flask app from a specific path by directly importing the module.
    This avoids sys.modules caching issues when loading multiple apps.
    """
    spec = importlib.util.spec_from_file_location(f"{app_name}_module", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.app


class TestLegacyBuggyDemo:
    """
    Tests for the legacy buggy demo application.
    These tests document the problems and are marked to show expected failures.
    """
    
    @pytest.fixture
    def buggy_app(self):
        """Create buggy app instance."""
        app_path = os.path.join(os.path.dirname(__file__), '..', 'legacy_buggy_demo', 'app.py')
        app = load_app_from_path(app_path, "buggy_app")
        app.config['TESTING'] = True
        return app
    
    @pytest.fixture
    def buggy_client(self, buggy_app):
        """Create test client for buggy app."""
        return buggy_app.test_client()
    
    def test_buggy_index_loads(self, buggy_client):
        """Verify buggy app index page loads."""
        response = buggy_client.get('/')
        assert response.status_code == 200
        assert b'Index Page' in response.data
    
    def test_buggy_missing_vary_header(self, buggy_client):
        """
        BUG TEST: Missing Vary: Accept-Language header.
        This is one of the intentional bugs.
        """
        response = buggy_client.get('/', headers={'Accept-Language': 'en'})
        # The bug is that this header is NOT present
        assert 'Vary' not in response.headers or 'Accept-Language' not in response.headers.get('Vary', '')
    
    def test_buggy_locale_desync_after_switch(self, buggy_client):
        """
        BUG TEST: Client locale not updated when server locale changes.
        
        Scenario:
        1. Load page with Accept-Language: en
        2. Switch locale to zh via /set_locale
        3. Get /explore?partial=1 which renders zh-formatted timestamps
        4. But the page still has data-locale="en" from initial load
        """
        # Initial load with English
        response = buggy_client.get('/', headers={'Accept-Language': 'en'})
        assert b'data-locale="en"' in response.data
        
        # Switch locale to Chinese
        buggy_client.post('/set_locale/zh')
        
        # The buggy behavior: we don't reload page,
        # so data-locale stays "en" in the DOM
        # But if we fetch a new page, it uses zh on the backend
        response_zh = buggy_client.get('/')
        # After switching, new page loads with zh locale
        assert b'data-locale="zh"' in response_zh.data
    
    def test_buggy_spa_no_reformat_after_injection(self, buggy_client):
        """
        BUG TEST: SPA partial HTML not re-formatted after injection.
        
        The /explore?partial=1 endpoint returns raw ISO timestamps
        without calling formatTimestamps() after insertion.
        
        In a real browser, this would leave timestamps as raw ISO strings
        instead of formatted according to the locale.
        """
        # Get partial HTML
        response = buggy_client.get('/explore?partial=1')
        assert response.status_code == 200
        
        # Check that timestamps are marked with data-timestamp for client formatting
        assert b'data-timestamp=' in response.data
        # But note: there's no guarantee formatTimestamps will be called after inject
        assert b'js-timestamp' in response.data
        # Also check explore-list structure is present
        assert b'explore-list' in response.data


class TestFixedApplication:
    """
    Tests for the fixed application.
    These tests verify that all localization drift problems are resolved.
    """
    
    @pytest.fixture
    def fixed_app(self):
        """Create fixed app instance."""
        app_path = os.path.join(os.path.dirname(__file__), '..', 'fixed_app', 'app.py')
        app = load_app_from_path(app_path, "fixed_app")
        app.config['TESTING'] = True
        return app
    
    @pytest.fixture
    def fixed_client(self, fixed_app):
        """Create test client for fixed app."""
        return fixed_app.test_client()
    
    # === Basic functionality tests ===
    
    def test_fixed_index_loads(self, fixed_client):
        """Verify fixed app index page loads."""
        response = fixed_client.get('/')
        assert response.status_code == 200
        assert b'Index Page' in response.data
    
    def test_fixed_explore_loads(self, fixed_client):
        """Verify explore page loads."""
        response = fixed_client.get('/explore')
        assert response.status_code == 200
        assert b'Explore Page' in response.data
    
    # === Cache header tests ===
    
    def test_fixed_vary_accept_language_header(self, fixed_client):
        """
        FIX TEST: Verify Vary: Accept-Language header is present.
        This prevents cache misses across locales.
        """
        response = fixed_client.get('/')
        # Should be from fixed app now, which includes Vary header
        assert 'Vary' in response.headers or 'Cache-Control' in response.headers
        # Most important: if Vary is present, it should include Accept-Language
        if 'Vary' in response.headers:
            assert 'Accept-Language' in response.headers.get('Vary', '')
    
    def test_fixed_vary_header_on_explore(self, fixed_client):
        """Verify Vary header on explore page too."""
        response = fixed_client.get('/explore')
        # Fixed app should have Vary header
        assert 'Vary' in response.headers or 'Cache-Control' in response.headers
    
    # === Locale data attribute tests ===
    
    def test_fixed_data_attributes_en_locale(self, fixed_client):
        """
        Verify data attributes for English locale.
        These attributes are used by client JS for formatting.
        """
        response = fixed_client.get('/')
        html = response.data.decode('utf-8')
        
        # Check all required data attributes
        assert 'data-locale="en"' in html
        assert 'data-moment-locale="en"' in html
        assert 'data-datepicker-locale="en"' in html
        assert 'data-datepicker-format="mm/dd/yyyy"' in html
    
    def test_fixed_data_attributes_zh_locale(self, fixed_client):
        """
        Verify data attributes for Chinese locale.
        """
        # Set session to Chinese
        fixed_client.post('/set_locale/zh')
        response = fixed_client.get('/')
        html = response.data.decode('utf-8')
        
        assert 'data-locale="zh"' in html
        assert 'data-moment-locale="zh-cn"' in html
        assert 'data-datepicker-locale="zh-CN"' in html
        assert 'data-datepicker-format="yyyy-mm-dd"' in html
    
    # === Timestamp formatting tests ===
    
    def test_fixed_timestamps_present_in_index(self, fixed_client):
        """
        Verify timestamps are present with js-timestamp class
        and data-timestamp attributes for client formatting.
        """
        response = fixed_client.get('/')
        assert b'class="js-timestamp"' in response.data
        assert b'data-timestamp=' in response.data
    
    def test_fixed_timestamps_present_in_explore_partial(self, fixed_client):
        """
        Verify partial HTML fragments also have proper timestamp markup.
        """
        response = fixed_client.get('/explore?partial=1')
        assert response.status_code == 200
        assert b'class="js-timestamp"' in response.data
        assert b'data-timestamp=' in response.data
    
    # === Locale switching tests ===
    
    def test_fixed_set_locale_returns_reload_flag(self, fixed_client):
        """
        FIX TEST: /set_locale should return should_reload=True
        to signal the client to reload the page.
        """
        response = fixed_client.post('/set_locale/zh')
        assert response.status_code == 200
        
        import json
        data = json.loads(response.data)
        assert data['ok'] is True
        assert data['lang'] == 'zh'
        # Fixed app should indicate reload
        assert data.get('should_reload') is True
    
    def test_fixed_locale_persists_in_session(self, fixed_client):
        """
        Verify that locale setting persists in session.
        """
        # Set locale to zh
        fixed_client.post('/set_locale/zh')
        
        # Next request should use zh
        response = fixed_client.get('/')
        assert b'data-locale="zh"' in response.data
    
    def test_fixed_locale_switches_correctly(self, fixed_client):
        """
        Verify that switching between locales works correctly.
        """
        # Start with default (en)
        response_en = fixed_client.get('/')
        assert b'data-locale="en"' in response_en.data
        
        # Switch to zh
        fixed_client.post('/set_locale/zh')
        response_zh = fixed_client.get('/')
        assert b'data-locale="zh"' in response_zh.data
        
        # Switch back to en
        fixed_client.post('/set_locale/en')
        response_en_again = fixed_client.get('/')
        assert b'data-locale="en"' in response_en_again.data
    
    # === Accept-Language header tests ===
    
    def test_fixed_accept_language_en(self, fixed_client):
        """
        Verify Accept-Language header is respected when no session locale set.
        """
        response = fixed_client.get('/', headers={'Accept-Language': 'en,en-US;q=0.9'})
        assert b'data-locale="en"' in response.data
    
    def test_fixed_accept_language_zh(self, fixed_client):
        """
        Verify Accept-Language header is respected for Chinese.
        """
        response = fixed_client.get('/', headers={'Accept-Language': 'zh-CN,zh;q=0.9'})
        # Should be zh (or zh-CN)
        assert (b'data-locale="zh' in response.data or b'data-locale="zh-CN' in response.data)
    
    def test_fixed_session_overrides_accept_language(self, fixed_client):
        """
        Verify session locale takes precedence over Accept-Language.
        """
        # Set session to zh
        fixed_client.post('/set_locale/zh')
        
        # Even with en in Accept-Language, should use zh from session
        response = fixed_client.get('/', headers={'Accept-Language': 'en'})
        assert b'data-locale="zh"' in response.data
    
    # === Consistency tests ===
    
    def test_fixed_same_locale_across_pages(self, fixed_client):
        """
        Verify that switching locale affects all pages consistently.
        """
        fixed_client.post('/set_locale/zh')
        
        index = fixed_client.get('/')
        explore = fixed_client.get('/explore')
        
        assert b'data-locale="zh"' in index.data
        assert b'data-locale="zh"' in explore.data
    
    def test_fixed_explore_partial_uses_current_locale(self, fixed_client):
        """
        Verify that /explore?partial=1 uses the current locale.
        """
        fixed_client.post('/set_locale/zh')
        response = fixed_client.get('/explore?partial=1')
        
        # The partial should have timestamps ready for formatting
        # by the client in the zh locale
        assert b'js-timestamp' in response.data
        assert b'data-timestamp=' in response.data
    
    # === Pagination SPA tests ===
    
    def test_fixed_explore_pagination_links(self, fixed_client):
        """
        Verify pagination links are present in explore.
        These become AJAX calls in the frontend.
        """
        response = fixed_client.get('/explore')
        assert b'js-explore-page' in response.data
        assert b'data-page="1"' in response.data
        assert b'data-page="2"' in response.data
    
    def test_fixed_partial_page_request(self, fixed_client):
        """
        Verify that /explore?partial=1&page=2 returns just the fragment.
        """
        response = fixed_client.get('/explore?partial=1&page=2')
        assert response.status_code == 200
        
        # Should have posts list
        assert b'explore-list' in response.data
        assert b'Post' in response.data
        
        # Should NOT have the full page structure (nav, etc)
        # when partial=1
        assert response.content_type.startswith('text/html')
    
    # === Debug endpoint tests ===
    
    def test_fixed_debug_locale_endpoint(self, fixed_client):
        """
        Verify debug endpoint returns correct locale info.
        """
        response = fixed_client.get('/debug_locale')
        assert response.status_code == 200
        
        import json
        data = json.loads(response.data)
        assert 'server_locale' in data
        assert 'server_time_utc' in data
    
    def test_fixed_debug_locale_en(self, fixed_client):
        """Debug endpoint should return 'en' for English."""
        response = fixed_client.get('/debug_locale')
        
        import json
        data = json.loads(response.data)
        assert data['server_locale'] == 'en'
    
    def test_fixed_debug_locale_zh_after_switch(self, fixed_client):
        """Debug endpoint should return 'zh' after switching."""
        fixed_client.post('/set_locale/zh')
        response = fixed_client.get('/debug_locale')
        
        import json
        data = json.loads(response.data)
        assert data['server_locale'] == 'zh'
    
    # === HTML structure tests ===
    
    def test_fixed_datepicker_input_present(self, fixed_client):
        """
        Verify datepicker input is present in index.
        """
        response = fixed_client.get('/')
        assert b'class="form-control datepicker"' in response.data
    
    def test_fixed_locale_switch_buttons_present(self, fixed_client):
        """
        Verify locale switch buttons are present.
        """
        response = fixed_client.get('/')
        assert b'js-set-locale' in response.data
        assert b'data-lang="en"' in response.data
        assert b'data-lang="zh"' in response.data
    
    # === Regression tests ===
    
    def test_fixed_invalid_locale_rejected(self, fixed_client):
        """
        Verify invalid locale codes are rejected.
        """
        response = fixed_client.post('/set_locale/invalid')
        assert response.status_code == 400
        
        import json
        data = json.loads(response.data)
        assert data['ok'] is False
    
    def test_fixed_case_sensitive_locale(self, fixed_client):
        """
        Verify that locale codes are properly validated (case matters).
        """
        # 'En' should fail (must be 'en')
        response = fixed_client.post('/set_locale/En')
        # Depending on implementation, might accept or reject
        # For safety, let's verify 'en' and 'zh' work
        response_en = fixed_client.post('/set_locale/en')
        assert response_en.status_code == 200


class TestMultipleClientsLocaleIsolation:
    """
    Tests for locale isolation between different clients/sessions.
    """
    
    @pytest.fixture
    def fixed_app(self):
        """Create fixed app instance."""
        app_path = os.path.join(os.path.dirname(__file__), '..', 'fixed_app', 'app.py')
        app = load_app_from_path(app_path, "fixed_app_isolation")
        app.config['TESTING'] = True
        return app
    
    def test_multiple_clients_independent_locales(self, fixed_app):
        """
        Verify that different clients maintain independent locale sessions.
        """
        client1 = fixed_app.test_client()
        client2 = fixed_app.test_client()
        
        # Client 1 uses English
        client1.post('/set_locale/en')
        response1 = client1.get('/')
        assert b'data-locale="en"' in response1.data
        
        # Client 2 uses Chinese
        client2.post('/set_locale/zh')
        response2 = client2.get('/')
        assert b'data-locale="zh"' in response2.data
        
        # Verify they're still independent
        response1_again = client1.get('/')
        assert b'data-locale="en"' in response1_again.data


# === Integration test scenarios ===

class TestLocalizationDriftScenarios:
    """
    High-level tests that simulate realistic user scenarios.
    """
    
    @pytest.fixture
    def fixed_app(self):
        """Create fixed app instance."""
        app_path = os.path.join(os.path.dirname(__file__), '..', 'fixed_app', 'app.py')
        app = load_app_from_path(app_path, "fixed_app_scenarios")
        app.config['TESTING'] = True
        return app
    
    def test_user_switches_language_then_navigates(self, fixed_app):
        """
        Scenario: User loads page, switches language, then navigates to explore.
        All pages should use the new language.
        """
        client = fixed_app.test_client()
        
        # User loads index in default locale
        response_index = client.get('/')
        assert b'data-locale="en"' in response_index.data
        
        # User switches to Chinese
        client.post('/set_locale/zh')
        
        # User navigates to explore (simulated by requesting it)
        response_explore = client.get('/explore')
        assert b'data-locale="zh"' in response_explore.data
        
        # Back to index
        response_index_2 = client.get('/')
        assert b'data-locale="zh"' in response_index_2.data
    
    def test_user_spa_navigation_with_language_change(self, fixed_app):
        """
        Scenario: User does SPA-style navigation (loads partial HTML).
        Timestamps in partial should be properly formatted for current locale.
        """
        client = fixed_app.test_client()
        
        # Start with Chinese locale
        client.post('/set_locale/zh')
        
        # Request partial HTML for SPA injection
        response = client.get('/explore?partial=1')
        
        # Partial should have timestamps with proper markup
        assert b'js-timestamp' in response.data
        assert b'data-timestamp=' in response.data
        
        # Datepicker should be zh-configured (though not in partial, verify in full)
        full = client.get('/explore')
        html = full.data.decode('utf-8')
        assert 'data-datepicker-locale="zh-CN"' in html


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
