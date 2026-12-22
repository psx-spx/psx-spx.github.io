#!/usr/bin/env python3
"""Build the specimens in docs/ and compare what check.py says with what they ask for.

A line <!-- want: CLASS --> asks for that class on the next line that is not
blank, "+N" for N lines further down, "@N" for line N. Needs mkdocs.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))

import check            # noqa: E402

WANT = re.compile(r'<!-- want: (.*?)(?: ([+@])(\d+))? -->$')


def wanted(docs):
    out = set()
    for fn in sorted(os.listdir(docs)):
        with open(os.path.join(docs, fn), encoding='utf-8') as f:
            lines = f.read().split('\n')
        for i, s in enumerate(lines):
            m = WANT.match(s)
            if not m:
                continue
            n = i + 1
            while not lines[n].strip() or WANT.match(lines[n]):
                n += 1
            n += 1
            if m.group(2):
                n = int(m.group(3)) + (n if m.group(2) == '+' else 0)
            out.add((fn, n, m.group(1)))
    return out


def main():
    docs = os.path.join(HERE, 'docs')
    with tempfile.TemporaryDirectory() as site:
        subprocess.run([sys.executable, '-m', 'mkdocs', 'build', '-q', '-f',
                        os.path.join(HERE, 'mkdocs.yml'), '-d', site], check=True)
        _, found = check.check(site, docs)
    want, got = wanted(docs), {(rel, n, what) for rel, n, what, _ in found}
    for rel, n, what, text in found:
        print('%s %s:%d: %s: %s' % ('ok        ' if (rel, n, what) in want else 'UNEXPECTED',
                                    rel, n, what, text))
    for rel, n, what in sorted(want - got):
        print('MISSED     %s:%d: %s' % (rel, n, what))
    return 1 if want != got or not want else 0


if __name__ == '__main__':
    sys.exit(main())
