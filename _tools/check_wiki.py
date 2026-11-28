#!/usr/bin/env python3
"""Validate the FigureItNow wiki.

For every Markdown file in the given directory:

  * internal links resolve to an existing page;
  * `Page#anchor` links resolve to an existing heading anchor;
  * Markdown tables have a consistent number of columns;
  * fenced code blocks are balanced.

Usage:
    python _tools/check_wiki.py [wiki-dir]

The directory defaults to the repository root (the parent of this script's directory).
Exit code 0 means clean; 1 means at least one problem was reported.
"""

import re
import sys
from pathlib import Path

FENCE = re.compile(r'^\s*```')
INLINE_CODE = re.compile(r'`[^`\n]*`')
LINK = re.compile(r'(?<!!)\[([^\]]*)\]\(([^)\s]+)\)')
HEADING = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')
EXTERNAL = re.compile(r'^[A-Za-z][A-Za-z0-9+.-]*:')


def slugify(text):
    """Approximate the anchor GitHub generates for a heading."""
    text = text.strip().lower()
    text = INLINE_CODE.sub(lambda match: match.group(0)[1:-1], text)
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'[^\w\s-]', '', text)
    return text.replace(' ', '-')


def split_fences(lines):
    """Yield (line_number, line, inside_fence) for every line."""
    inside = False
    for number, line in enumerate(lines, 1):
        if FENCE.match(line):
            inside = not inside
            yield number, line, True
        else:
            yield number, line, inside


def anchors_for(path):
    seen = {}
    anchors = set()
    for _, line, inside in split_fences(path.read_text(encoding='utf-8').splitlines()):
        if inside:
            continue
        match = HEADING.match(line)
        if match is None:
            continue
        slug = slugify(match.group(2))
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        anchors.add(slug if count == 0 else '%s-%d' % (slug, count))
    return anchors


def check_fences(path, text, errors):
    fences = sum(1 for _, line, _ in split_fences(text.splitlines()) if FENCE.match(line))
    if fences % 2:
        errors.append('%s: unbalanced fenced code block (%d fences)' % (path.name, fences))


def check_links(path, text, pages, anchors, errors):
    for number, line, inside in split_fences(text.splitlines()):
        if inside:
            continue
        for _, target in LINK.findall(INLINE_CODE.sub('', line)):
            target = target.strip()
            if not target or EXTERNAL.match(target):
                continue
            page, _, anchor = target.strip('<>').partition('#')
            page = page[:-3] if page.endswith('.md') else page
            page = page or path.stem
            if page not in pages:
                errors.append('%s:%d: link to missing page %r' % (path.name, number, target))
                continue
            if anchor and anchor not in anchors[page]:
                errors.append('%s:%d: link to missing anchor %r' % (path.name, number, target))


def check_tables(path, text, errors):
    block = []
    start = 0

    def flush():
        if not block:
            return
        counts = []
        for row in block:
            counts.append(INLINE_CODE.sub('CODE', row).replace('\\|', '').count('|'))
        if len(set(counts)) != 1:
            errors.append('%s:%d: table column mismatch %s' % (path.name, start, counts))

    for number, line, inside in split_fences(text.splitlines()):
        if not inside and line.strip().startswith('|'):
            if not block:
                start = number
            block.append(line)
        else:
            flush()
            block = []
    flush()


def main(argv):
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    if not root.is_dir():
        print('Not a directory: %s' % root, file=sys.stderr)
        return 2

    pages = {path.stem: path for path in sorted(root.glob('*.md'))}
    if not pages:
        print('No Markdown files found in %s' % root, file=sys.stderr)
        return 2

    anchors = {name: anchors_for(path) for name, path in pages.items()}
    errors = []
    for name, path in pages.items():
        text = path.read_text(encoding='utf-8')
        check_fences(path, text, errors)
        check_links(path, text, pages, anchors, errors)
        check_tables(path, text, errors)

    for message in errors:
        print('ERROR %s' % message)
    print('Checked %d pages: %s' % (len(pages), 'OK' if not errors else '%d problem(s)' % len(errors)))
    return 0 if not errors else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
