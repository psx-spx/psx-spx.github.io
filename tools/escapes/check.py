#!/usr/bin/env python3
"""Check that every built page shows the text its Markdown source means to show.

    mkdocs build --site-dir SITE
    python tools/escapes/check.py SITE

The source is reduced to plain text by the rules an author has in mind (a
backslash before punctuation is an escape, ** and * are emphasis only around
whole words, a <word> that is no known HTML tag is text) and compared, blanks
aside, with the text of the built page. Whatever Markdown swallowed, or left
standing as markup, is a difference. Four more things are looked at directly:
escapes inside code, where they show; tables whose rows differ in cell count;
links and anchors that lead nowhere; and headings that lost their id.

Prints file:line, the class and the text, and exits 1 if there is anything.
Standard library only.
"""
import argparse
import difflib
import html
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs')

GENERATED = {'whatschanged.md'}         # filled at build time by tools/changes
SKIP = {'README.md'}                    # not part of the site
LINKS_OK = {'psx-spx.pdf'}              # only there when the PDF export is on

# The HTML that is markup when it appears in a source; any other <word> is text.
TAGS = {'a', 'b', 'br', 'code', 'details', 'div', 'em', 'hr', 'i', 'img', 'kbd', 'p',
        'pre', 'span', 'strong', 'sub', 'summary', 'sup', 'table', 'tbody', 'td', 'th',
        'thead', 'tr', 'u', 'ul', 'ol', 'li'}

# Backslash plus one of these is meant as an escape, whether or not Markdown knows
# it. The rest (quotes, slash, comma...) follow a backslash that is really there.
ESCAPABLE = set('\\`*_{}[]()<>#+-.!|~^=&')
BLANK = re.compile(r'\s+')
FENCE = re.compile(r'^(\s*)(`{3,}|~{3,})\s*[\w-]*\s*$')
HEADING = re.compile(r'^(#{1,6})(?=[^#])\s*(.*?)\s*#*\s*$')
HEADING_STRICT = re.compile(r'^#{1,6}\s')
ITEM = re.compile(r'^(\s*)([-*+]|\d+\.)\s+(?=\S)')
TWICE = re.compile(r'&amp;(?:lt|gt|amp|quot|nbsp|#\d+);|&lt;br ?/?\\?(?:>|&gt;)')
# What a line above the first item of a list ends in.
ENDS = re.compile(r'([:;.?!)]|<br ?/?>)\s*$')
RULE = re.compile(r'^\s{0,3}([-*_])(\s*\1){2,}\s*$')
DELIM = re.compile(r'^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$')
TAB = re.compile(r'^\s*===[!+]? "(.*)"\s*$')
QUOTE = re.compile(r'^\s{0,3}>\s?')
TAG = re.compile(r'</?([A-Za-z][A-Za-z0-9]*)(\s[^<>]*)?/?>|<!--.*?-->', re.S)
AUTOLINK = re.compile(r'<(https?://[^<>\s]*)>')
ENTITY = re.compile(r'&(?:#\d+|#x[0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]*);')
# Escapes in code are shown as typed. In a code span any of them is one too many.
# Fenced blocks are full of paths (MOVIE\*.STR) and line art (\_/), so there only
# what cannot be either counts.
SPAN_ESCAPE = re.compile(r'\\[_*<>&~|\[\]#^=]|&(?:lt|gt|amp|quot|nbsp|#\d+);|<br ?/?>')
FENCE_ESCAPE = re.compile(r'(?<=[A-Za-z0-9])\\_(?=[A-Za-z0-9])|\\[<>&~](?=[\w\s=<>])|(?<=\w)\\\*(?=\d)'
                          r'|(?<=\s)\\\*(?=\s)|&(?:lt|gt|amp|quot|nbsp|#\d+);|<br ?/?>')
# Lines of code where a real backslash looks like an escape.
CODE_OK = {
    ('ps1/cdr/cdromfileformats/archives.md', r'IC\TAN_DAT.CDB\<DOTLESS>\<DOT1>\<SHIFTJIS>'),
}


def squeeze(s):
    return BLANK.sub('', s)


# --- what the source means -------------------------------------------------

def find_close(text, i, open_, close):
    """Index of the bracket matching text[i], or -1."""
    depth = 0
    while i < len(text):
        c = text[i]
        if c == '\\':
            i += 1
        elif c == '`':
            n = len(text) - len(text[i:].lstrip('`')) - i
            end = text.find('`' * n, i + n)
            i = end + n - 1 if end > 0 else i + n - 1
        elif c == open_:
            depth += 1
        elif c == close:
            depth -= 1
            if not depth:
                return i
        i += 1
    return -1


def known_tag(text, i):
    m = TAG.match(text, i)
    return m if m and (m.group(1) is None or m.group(1).lower() in TAGS) else None


def emphasis(text, i, opened):
    """(run, 'open' | 'close' | None) for the * or _ run at text[i]."""
    c = text[i]
    n = 1
    while text[i + n:i + n + 1] == c:
        n += 1
    before, after = text[i - 1:i] if i else ' ', text[i + n:i + n + 1] or ' '
    run = c * n
    if opened and opened[-1] == run and not before.isspace() \
            and not (after.isalnum() or after == '_'):
        return run, 'close'
    if n <= 3 and not after.isspace() and after not in ').,;:/' \
            and (before.isspace() or before in '([{"\'/>|-*_'):
        # only if a matching run closes it, on a word end
        stop = re.compile(r'(?<![\s\\%s])%s(?![\w%s])' % (
            re.escape(c), re.escape(run), re.escape(c)))
        if stop.search(text, i + n + 1):
            return run, 'open'
    return run, None


def inline(text, code):
    """Plain text of a run of inline Markdown, as (string, offset) pieces."""
    out, i, opened = [], 0, []
    while i < len(text):
        c = text[i]
        if c == '\\' and i + 1 < len(text) and text[i + 1] in ESCAPABLE \
                and not known_tag(text, i + 1):
            out.append((text[i + 1], i))
            i += 2
            continue
        if c == '`':
            n = len(re.match('`+', text[i:]).group())
            m = re.compile(r'(?<!`)`{%d}(?!`)' % n).search(text, i + n)
            if m:
                body = text[i + n:m.start()]
                code.append((body, i))
                out.append((body, i))
                i = m.end()
                continue
        if c in '[!':
            j = i + 1 if text.startswith('![', i) else i if c == '[' else -1
            end = find_close(text, j, '[', ']') if j >= 0 else -1
            if end > 0 and text[end + 1:end + 2] == '(':
                stop = find_close(text, end + 1, '(', ')')
                if stop > 0 and not re.search(r'\s', text[end + 2:stop].split(' "')[0]):
                    if c == '[':
                        out += [(s, o + i + 1) for s, o in inline(text[i + 1:end], code)]
                    i = stop + 1
                    continue
        if c == '<':
            m = AUTOLINK.match(text, i)
            if m:
                out.append((m.group(1), i))
                i = m.end()
                continue
            m = known_tag(text, i)
            if m:
                i = m.end()
                continue
        if c == '&':
            m = ENTITY.match(text, i)
            if m:
                out.append((html.unescape(m.group()), i))
                i = m.end()
                continue
        if c in '*_':
            run, what = emphasis(text, i, opened)
            if what:
                opened.append(run) if what == 'open' else opened.pop()
            else:
                out.append((run, i))
            i += len(run)
            continue
        if text.startswith('~~', i) and opened.count('~~') % 2 == 0 \
                and re.match(r'~~[^\s~][^|\n]*?[^\s~]~~(?!~)', text[i:]):
            opened.append('~~')
            i += 2
            continue
        if text.startswith('~~', i) and '~~' in opened:
            opened.remove('~~')
            i += 2
            continue
        out.append((c, i))
        i += 1
    return out


def cells(row):
    """Offsets and texts of the cells of a table row, split as the author means."""
    out, start, i = [], 0, 0
    while i < len(row):
        if row[i] == '\\':
            i += 1
        elif row[i] == '`':
            n = len(re.match('`+', row[i:]).group())
            end = row.find('`' * n, i + n)
            i = end + n - 1 if end > 0 else i + n - 1
        elif row[i] == '|':
            out.append((start, row[start:i]))
            start = i + 1
        i += 1
    out.append((start, row[start:]))
    if row.lstrip().startswith('|'):
        out = out[1:]
    if out and not out[-1][1].strip():
        out = out[:-1]
    return out


class Source:
    """lines: (line number, squeezed text); problems: (line, class, text)."""

    def __init__(self, path, text):
        self.path, self.problems = path, []
        self.headings, self.items = [], []
        self.chars = {}
        self.kind = {}
        self.walk(text.replace('\t', '    ').split('\n'), 0)
        self.lines = [(n, s) for n, s in sorted(self.chars.items()) if s]

    def add(self, line, s, kind='text'):
        self.chars[line] = self.chars.get(line, '') + squeeze(s)
        self.kind[line] = kind

    def code_line(self, line, s):
        self.add(line, s, 'code')
        if FENCE_ESCAPE.search(s) and not any(
                p == self.path and t in s for p, t in CODE_OK):
            self.problems.append((line, 'escape shown in code', s.strip()))

    def prose(self, first, lines):
        text = '\n'.join(lines)
        starts, pos = [], 0
        for s in lines:
            starts.append(pos)
            pos += len(s) + 1
        line_of = lambda o: first + sum(1 for s in starts if s <= o) - 1
        for k, s in enumerate(lines):
            if TWICE.search(s):
                self.problems.append((first + k, 'HTML shown', s.strip()))
        code = []
        for s, o in inline(text, code):
            for k, part in enumerate(s.split('\n')):
                self.add(line_of(o) + k, part)
        for s, o in code:
            if SPAN_ESCAPE.search(s):
                self.problems.append((line_of(o), 'escape shown in code', '`%s`' % s))

    def table(self, first, rows):
        width = len(cells(rows[0]))
        for k, row in enumerate(rows):
            if k == 1:
                continue
            got = cells(row)
            if len(got) != width:
                self.problems.append((first + k, 'table row has %d cells, header %d'
                                      % (len(got), width), row.strip()))
            for _, cell in got[:width]:
                self.prose(first + k, [cell.strip()])

    def walk(self, lines, base):
        i, buf, start = 0, [], 0

        def flush():
            nonlocal buf
            if buf:
                self.prose(start, buf)
            buf = []

        in_list, depth = False, []
        while i < len(lines):
            s, n = lines[i], base + i + 1
            m = FENCE.match(s)
            if m:
                flush()
                ind, mark = m.groups()
                end = i + 1
                while end < len(lines) and not re.match(
                        r'^\s*%s{%d,}\s*$' % (re.escape(mark[0]), len(mark)), lines[end]):
                    end += 1
                if end == len(lines):
                    self.problems.append((n, 'fence is never closed', s))
                for k in range(i + 1, end):
                    self.code_line(base + k + 1, lines[k])
                i = end + 1
                continue
            if not s.strip():
                flush()
                i += 1
                continue
            if '|' in s and i + 1 < len(lines) and '|' in lines[i + 1] \
                    and DELIM.match(lines[i + 1]):
                flush()
                end = i + 2
                while end < len(lines) and lines[end].strip() and '|' in lines[end]:
                    end += 1
                self.table(n, lines[i:end])
                i = end
                continue
            m = TAB.match(s)
            if m:
                flush()
                end = i + 1
                while end < len(lines) and (not lines[end].strip()
                                            or lines[end].startswith('    ')):
                    end += 1
                self.walk([x[4:] for x in lines[i + 1:end]], base + i + 1)
                i = end
                continue
            blank_above = i == 0 or not lines[i - 1].strip()
            if HEADING_STRICT.match(s):
                flush()
                title = HEADING.match(s).group(2)
                self.headings.append(n)
                self.prose(n, [title])
                i, in_list, depth = i + 1, False, []
                continue
            if len(buf) == 1 and re.match(r'^(-+|=+)\s*$', s):
                self.problems.append((n - 1, 'line turned into a heading', buf[0]))
            if RULE.match(s) or len(buf) == 1 and re.match(r'^(-+|=+)\s*$', s):
                flush()
                i += 1
                continue
            if s.startswith('    ') and blank_above and not in_list and not buf \
                    and not ITEM.match(s):
                while i < len(lines) and (lines[i].startswith('    ') or (
                        not lines[i].strip() and lines[i + 1:i + 2]
                        and lines[i + 1].startswith('    '))):
                    self.code_line(base + i + 1, lines[i])
                    i += 1
                continue
            m = ITEM.match(s)
            if m and buf and not in_list and not ENDS.search(lines[i - 1]):
                m = None                # a dash or a number inside a sentence
            if m:
                flush()
                in_list = True
                margin = len(m.group(1))
                while depth and margin <= depth[-1]:
                    depth.pop()
                depth.append(margin)
                self.items.append((n, len(depth)))
                s = ' ' * m.end() + s[m.end():]
                if m.group(2)[0].isdigit():
                    self.add(n, m.group(2))
            elif not s[0].isspace():
                if blank_above:
                    in_list, depth = False, []
                elif in_list and re.search(r'<br ?/?>\s*$', lines[i - 1]):
                    self.problems.append((n, 'text run into the list item above', s))
            if QUOTE.match(s):
                s = QUOTE.sub('', s)
            if not buf:
                start = n
            buf.append(s)
            i += 1
        flush()


# --- what the page shows ---------------------------------------------------

class Page(HTMLParser):
    VOID = {'br', 'img', 'hr', 'input', 'meta', 'link', 'wbr', 'col', 'source'}

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.out, self.ids, self.links = [], set(), []
        self.stack, self.skip, self.lists, self.items = [], 0, [], []
        self.article = 0
        self.bare = self.headings = 0
        self.feed(text)
        self.text = squeeze(''.join(self.out))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get('class') or '').split()
        for k in ('id', 'name'):
            if a.get(k):
                self.ids.add(a[k])
        if tag == 'article':
            self.article += 1
        title = False
        if self.article and not self.skip:
            for k in ('href', 'src'):
                if a.get(k) and 'md-content__button' not in cls:
                    self.links.append(a[k])
            if re.match(r'h[1-6]$', tag):
                if a.get('id'):
                    self.headings += 1
                elif self.headings or self.out and ''.join(self.out).strip():
                    self.bare += 1
                else:
                    title = True        # put there by the theme, not the source
            if tag in ('ol', 'ul'):
                self.lists.append(int(a.get('start') or 1) if tag == 'ol' else None)
            if tag == 'li' and self.lists:
                self.items.append((len(self.out), len(self.lists)))
                if self.lists[-1] is not None:
                    self.out.append('%d.' % self.lists[-1])
                    self.lists[-1] += 1
        if tag in self.VOID:
            return
        hide = (title or tag in ('svg', 'script', 'style') or 'headerlink' in cls or 'psx-figure' in cls
                or 'md-content__button' in cls or 'tabbed-labels' in cls)
        self.stack.append((tag, hide))
        self.skip += hide

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID or not any(t == tag for t, _ in self.stack):
            return
        while self.stack:
            t, hide = self.stack.pop()
            self.skip -= hide
            if t in ('ol', 'ul') and self.lists and not self.skip:
                self.lists.pop()
            if t == 'article':
                self.article -= 1
            if t == tag:
                break

    def handle_data(self, data):
        if self.article and not self.skip:
            self.out.append(data)


# --- the comparison --------------------------------------------------------

def classify(want, got, kind):
    if kind == 'code':
        return 'code block differs'
    if re.search(r'\{[+=>~-]{2}', want) and not re.search(r'\{[+=>~-]{2}', got):
        return 'text taken for critic mark'
    if '\\' in got and got.count('\\') > want.count('\\'):
        return 'backslash shown'
    if re.search(r'<br ?/?>|</?[a-z]+>|&[a-z]+;', got) and got not in want:
        return 'HTML shown'
    if re.match(r'(-|\*|\+|\d+\.)', got) and not want.startswith(got[:1]):
        return 'list item in running text'
    if re.search(r'<[^>]*', want) and '<' not in got:
        return 'text taken for an HTML tag'
    for c, name in (('*', 'emphasis'), ('_', 'emphasis'), ('^', 'superscript'),
                    ('~', 'subscript'), ('=', 'mark'), ('+', 'key'), ('[', 'a link')):
        if want.count(c) > got.count(c):
            return 'text taken for %s' % name
        if want.count(c) < got.count(c):
            return 'markup shown'
    if want.count('|') != got.count('|'):
        return 'table markup shown'
    return 'text differs'


def split(lines, got):
    """Share the text of a damaged stretch out to its source lines."""
    want = ''.join(x[1] for x in lines)
    ops = difflib.SequenceMatcher(None, want, got, False).get_opcodes()

    def there(at):
        for tag, i1, i2, j1, _ in ops:
            if at < i2 or at == i1:
                return j1 + (at - i1 if tag == 'equal' else 0)
        return len(got)

    at = 0
    for n, s in lines:
        end = at + len(s)
        piece = got[there(at) if at else 0:there(end) if end < len(want) else len(got)]
        if piece != s:
            yield n, s, piece
        at = end


def compare(src, text):
    """Walk the page along the source lines; yield (line, class, want, got)."""
    pos, k, lines = 0, 0, src.lines
    while k < len(lines):
        n, s = lines[k]
        if text.startswith(s, pos):
            pos += len(s)
            k += 1
            continue
        # Find where source and page meet again: the start of a later line, or if
        # that one is damaged as well, a shorter piece of it.
        for j in range(k + 1, len(lines) + 1):
            probe, q = '', j
            while q < len(lines) and len(probe) < 40:
                probe += lines[q][1]
                q += 1
            if not probe:
                at = len(text)
                break
            room = pos + 200 + 3 * sum(len(x[1]) for x in lines[k:j])
            at = -1
            for size in (40, 24, 12):
                if at < 0 and len(probe) >= min(size, 12):
                    at = text.find(probe[:size], pos, room + size)
            if at < 0 and q >= len(lines) and text.endswith(probe):
                at = len(text) - len(probe)
            if at >= 0:
                break
        # a marker just before that point belongs to the line that starts there
        m = re.search(r'(?:[-*+\\]|\d+\.)$', text[pos:at])
        if m and j < len(lines) and not lines[j - 1][1].endswith(m.group()):
            at -= len(m.group())
        for n, want, got in split(lines[k:j], text[pos:at]):
            yield n, classify(want, got, src.kind[n]), want, got
        pos, k = at, j
    if text[pos:].strip():
        yield lines[-1][0] if lines else 1, 'text after the end', '', text[pos:]


def levels(src, page):
    """Items that are nested deeper or less deep than the source has them."""
    at = {n: k for k, (n, _) in enumerate(src.lines)}
    want = [(''.join(s for _, s in src.lines[at[n]:at[n] + 16])[:16], n, level)
            for n, level in src.items if n in at]
    got = [(squeeze(''.join(page.out[k:k + 40]))[:16], level) for k, level in page.items]
    same = difflib.SequenceMatcher(None, [w[0] for w in want], [g[0] for g in got], False)
    for a, b, size in same.get_matching_blocks():
        for (t, n, x), (_, y) in zip(want[a:a + size], got[b:b + size]):
            if x != y:
                yield n, '%r is on level %d in the source, %d on the page' % (t, x, y)


def excerpt(want, got):
    n = len(os.path.commonprefix([want, got]))
    a = max(0, n - 20)
    return 'source %r, page %r' % (want[a:n + 60], got[a:n + 60])


def page_of(rel):
    base = rel[:-len('.md')]
    if os.path.basename(base) == 'index':
        return os.path.join(os.path.dirname(rel), 'index.html')
    return os.path.join(base, 'index.html')


def check(site, docs):
    found, pages = [], {}

    def page(path):
        if path not in pages:
            try:
                with open(path, encoding='utf-8') as f:
                    pages[path] = Page(f.read())
            except OSError:
                pages[path] = None
        return pages[path]

    count = 0
    for root, dirs, files in os.walk(docs):
        dirs.sort()
        for fn in sorted(files):
            rel = os.path.relpath(os.path.join(root, fn), docs).replace(os.sep, '/')
            if not fn.endswith('.md') or rel in SKIP:
                continue
            count += 1
            out = os.path.join(site, page_of(rel))
            p = page(out)
            if p is None:
                found.append((rel, 1, 'page was not built', out))
                continue
            with open(os.path.join(root, fn), encoding='utf-8') as f:
                text = f.read()
            if rel not in GENERATED:
                src = Source(rel, text)
                found += [(rel, n, c, t) for n, c, t in src.problems]
                found += [(rel, n, c, excerpt(w, g)) for n, c, w, g in compare(src, p.text)]
                found += [(rel, n, 'list item on the wrong level', t) for n, t in levels(src, p)]
                if len(src.headings) != p.headings:
                    found.append((rel, 1, 'headings differ', 'source has %d, page has %d'
                                  % (len(src.headings), p.headings)))
            if p.bare:
                found.append((rel, 1, 'heading without an id', '%d of them' % p.bare))
            for link in p.links:
                bad = broken(link, out, site, page)
                if bad and os.path.basename(link) not in LINKS_OK:
                    found.append((rel, line_of_link(text, link), bad, link))
    return count, sorted(set(found))


def broken(link, out, site, page):
    u = urlsplit(link)
    if u.scheme or u.netloc:
        return None
    path = unquote(u.path)
    here = '/' + os.path.relpath(out, site).replace(os.sep, '/')
    target = urljoin(here, path) if path else here
    if target.endswith('/'):
        target += 'index.html'
    full = os.path.join(site, target.lstrip('/'))
    if not os.path.isfile(full):
        return 'link to nowhere'
    if u.fragment and full.endswith('.html') and unquote(u.fragment) not in page(full).ids:
        return 'anchor does not exist'
    return None


def line_of_link(text, link):
    tail = link.split('#')[-1] if '#' in link else link.strip('./').split('/')[-1]
    for n, s in enumerate(text.split('\n'), 1):
        if tail and tail in s and '](' in s:
            return n
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('site', help='the directory mkdocs built into')
    ap.add_argument('--docs', default=DOCS, help='the Markdown sources (default: docs/)')
    args = ap.parse_args()
    count, found = check(args.site, args.docs)
    for rel, n, what, text in found:
        print('%s:%d: %s: %s' % (rel, n, what, text))
    print('%d pages, %d problems' % (count, len(found)), file=sys.stderr)
    return 1 if found or not count else 0


if __name__ == '__main__':
    sys.exit(main())
