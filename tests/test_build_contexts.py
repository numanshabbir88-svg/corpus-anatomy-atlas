"""Regression checks for production/preview metadata policy."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import build_manifest
from build_context import site_origin


class BuildContexts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.site = Path(self.temp.name)
        self.site_patch = patch.object(build_manifest, 'SITE', self.site)
        self.site_patch.start()
        self.addCleanup(self.site_patch.stop)
        self.page = self.site / 'articles' / 'sample' / 'index.html'
        self.page.parent.mkdir(parents=True)

    def write_page(self, extra):
        self.page.write_text('<title>Sample</title><meta name="description" content="Example">'
                             '<h1>Sample</h1>' + extra, encoding='utf-8')

    def test_preview_noindex_without_schema_passes(self):
        self.write_page('<meta name="robots" content="noindex,follow">')
        with patch.dict(os.environ, {'CONTEXT': 'deploy-preview', 'URL': 'https://example.org'}, clear=True):
            self.assertEqual(site_origin(), '')
            self.assertEqual(build_manifest.html_check('/articles/sample/', 'article'), 'pass')

    def test_preview_requires_noindex_and_no_canonical(self):
        self.write_page('<link rel="canonical" href="https://example.org/articles/sample/">')
        with patch.dict(os.environ, {'CONTEXT': 'deploy-preview'}, clear=True):
            self.assertEqual(build_manifest.html_check('/articles/sample/', 'article'), 'fail')

    def test_production_requires_canonical_and_schema(self):
        with patch.dict(os.environ, {'CONTEXT': 'production', 'URL': 'https://example.org'}, clear=True):
            self.write_page('<meta name="robots" content="noindex">')
            self.assertEqual(build_manifest.html_check('/articles/sample/', 'article'), 'fail')
            self.write_page('<link rel="canonical" href="https://example.org/articles/sample/">'
                '<script type="application/ld+json">[{"@type":"Article"},{"@type":"BreadcrumbList"}]</script>')
            self.assertEqual(build_manifest.html_check('/articles/sample/', 'article'), 'pass')
            self.write_page('<link rel="canonical" href="https://wrong.example/articles/sample/">'
                '<script type="application/ld+json">[{"@type":"Article"},{"@type":"BreadcrumbList"}]</script>')
            self.assertEqual(build_manifest.html_check('/articles/sample/', 'article'), 'fail')


if __name__ == '__main__':
    unittest.main()
