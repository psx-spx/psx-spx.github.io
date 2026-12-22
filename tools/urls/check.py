"""Check the addresses a built site gives to search engines.

    python tools/urls/check.py SITE_DIR BASE_URL

BASE_URL is where SITE_DIR gets served. Every address in sitemap.xml must be a page
of the build, every page must be in the sitemap, and every page must name itself as
the canonical one. A redirect stub must name a page of the build instead.
"""
import os
import re
import sys

STUB = '<!-- tools/redirects stub -->'
CANONICAL = re.compile(r'<link rel="canonical" href="([^"]*)"')


def main(site, base):
    problems = []
    pages, stubs = {}, {}
    for root, _, names in os.walk(site):
        if 'index.html' not in names:
            continue
        rel = os.path.relpath(root, site).replace(os.sep, '/')
        url = base if rel == '.' else f'{base}{rel}/'
        with open(os.path.join(root, 'index.html'), encoding='utf-8') as f:
            text = f.read()
        found = CANONICAL.findall(text)
        (stubs if text.startswith(STUB) else pages)[url] = found[0] if len(found) == 1 else None

    with open(os.path.join(site, 'sitemap.xml'), encoding='utf-8') as f:
        listed = re.findall(r'<loc>(.*?)</loc>', f.read())
    problems += [f'sitemap.xml lists {u}, which is not a page' for u in listed if u not in pages]
    problems += [f'sitemap.xml does not list {u}' for u in sorted(pages.keys() - set(listed))]
    problems += [f'{u} has the canonical address {c}' for u, c in sorted(pages.items()) if c != u]
    problems += [f'{u} redirects to {c}, which is not a page' for u, c in sorted(stubs.items())
                 if (c or '').split('#')[0] not in pages]
    for p in problems:
        print(p)
    print(f'{len(pages)} pages, {len(listed)} in the sitemap, {len(stubs)} redirects, {len(problems)} problems')
    return 1 if problems or not pages or not listed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2].rstrip('/') + '/'))
