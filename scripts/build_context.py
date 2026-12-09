"""Use the same indexing policy as build_seo.py for generated-site checks."""
import os


def site_origin():
    context = os.environ.get('CONTEXT', '')
    if context not in ('', 'production'):
        return ''
    return (os.environ.get('SITE_URL') or os.environ.get('URL') or
            os.environ.get('RENDER_EXTERNAL_URL') or '').rstrip('/')
