#!/usr/bin/env python3
"""Read-only post-deployment checks of final response statuses, headers and bodies."""
import json
import re
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET


def main():
    base = (sys.argv[1] if len(sys.argv) > 1 else 'https://eznest.jeezlabs.io').rstrip('/')
    cases = [('/', 'text/markdown', 200, 'text/markdown'), ('/', 'text/html', 200, 'text/html')]
    cases += [(p, a, 404, a) for p in ('/__ora-404-probe', '/nested/unknown.md')
              for a in ('text/markdown', 'text/html')]
    cases += [(f'/{p}{suffix}', '*/*', 200, 'text/markdown' if suffix == '.md' else 'text/html')
              for p in ('about', 'contact', 'privacy') for suffix in ('', '/', '.html', '.md')]
    cases += [(p, '*/*', 200, t) for p, t in [('/index.md', 'text/markdown'),
              ('/llms.txt', 'text/plain'), ('/sitemap.xml', 'application/xml'),
              ('/robots.txt', 'text/plain'), ('/social-preview.webp', 'image/webp')]]
    results = []
    for path, accept, status, content_type in cases:
        errors = []
        try:
            request = Request(base + path, headers={'Accept': accept, 'User-Agent': 'EZNest-readiness-check/1.0'})
            try:
                response = urlopen(request, timeout=20)
            except HTTPError as error:
                response = error
            with response:
                body = response.read()
                final_status, headers = response.status, response.headers
                if final_status != status:
                    errors.append(f'expected {status}, got {final_status}')
                if headers.get_content_type() != content_type:
                    errors.append(f'expected {content_type}, got {headers.get_content_type()}')
                if not body:
                    errors.append('empty body')
                negotiated = path == '/' or status == 404
                if negotiated and 'accept' not in [v.strip().lower() for v in headers.get('Vary', '').split(',')]:
                    errors.append('Vary missing Accept')
                text = body.decode('utf-8', errors='replace').replace('\r\n', '\n')
                if content_type == 'text/markdown' and (not re.search(r'^# ', text, re.M) or '<!doctype' in text.lower()):
                    errors.append('missing Markdown heading or received HTML')
                if status == 404 and (len(body) < 20 or 'https://eznest.jeezlabs.io/llms.txt' not in text):
                    errors.append('missing useful 404 body and docs link')
                if content_type == 'text/html' and '<html' not in text.lower():
                    errors.append('missing HTML body')
                if path == '/sitemap.xml':
                    try:
                        root = ET.fromstring(body)
                        if root.tag != '{http://www.sitemaps.org/schemas/sitemap/0.9}urlset':
                            errors.append('invalid sitemap namespace/root')
                    except ET.ParseError:
                        errors.append('invalid sitemap XML')
                if path == '/llms.txt' and not text.startswith('# EZNest\n\n> '):
                    errors.append('invalid llms.txt title/summary')
                if path == '/robots.txt' and 'Sitemap: https://eznest.jeezlabs.io/sitemap.xml' not in text:
                    errors.append('missing Sitemap directive')
                results.append({'path': path, 'accept': accept, 'status': final_status,
                                'content_type': headers.get_content_type(), 'final_url': response.url,
                                'result': 'FAIL' if errors else 'PASS', 'errors': errors})
        except OSError as error:
            results.append({'path': path, 'accept': accept, 'result': 'FAIL', 'errors': [str(error)]})
    print(json.dumps(results, indent=2))
    return int(any(r['result'] != 'PASS' for r in results))


if __name__ == '__main__':
    sys.exit(main())
