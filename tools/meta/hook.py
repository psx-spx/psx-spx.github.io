"""MkDocs hook: give every page a description and a title that stand on their own.

A search result shows a page's title and a line about it, away from the menu that
says which chip it belongs to. The line comes from descriptions.yml beside this
file, or from the page's section names when it is not listed there. A short title
gets the name of its menu section added. overrides/main.html prints both.
"""
import os
import re

import yaml
from mkdocs.utils import log

DESCRIPTIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'descriptions.yml')
LIMIT = 160
SHORT = 28


def section_of(page):
    return next((a.title for a in page.ancestors if a.title != 'PlayStation'), '')


def names_of(items, title):
    for item in items:
        if item.level > 1 and item.title.lower() != title.lower():
            yield re.sub(r'<[^>]+>', '', item.title)
        yield from names_of(item.children, title)


def outline(page, section):
    """'<title> (<section>), PlayStation (PS1) hardware reference: <names that fit>.'"""
    title = page.title
    if section and section.lower() not in title.lower():
        title += f' ({section})'
    text = f'{title}, PlayStation (PS1) hardware reference'
    for i, name in enumerate(names_of(page.toc, page.title)):
        longer = text + (', ' if i else ': ') + name
        if len(longer) >= LIMIT:
            break
        text = longer
    # The theme prints this inside double quotes without escaping it.
    return text.replace('"', "'") + '.'


def on_config(config):
    with open(DESCRIPTIONS, encoding='utf-8') as f:
        config.extra['descriptions'] = yaml.safe_load(f)


def on_files(files, config):
    for path in config.extra['descriptions'].keys() - {f.src_uri for f in files}:
        log.warning(f'meta: descriptions.yml has {path}, which is not a page')


def on_page_content(html, page, config, files):
    section = section_of(page)
    listed = config.extra['descriptions'].get(page.file.src_uri)
    page.meta['description'] = listed or outline(page, section)
    title = page.title
    both = title.lower(), section.lower()
    if section and len(title) <= SHORT and both[0] not in both[1] and both[1] not in both[0]:
        title += f' - {section}'
    page.meta['window_title'] = title
