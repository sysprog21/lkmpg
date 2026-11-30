#!/usr/bin/env python3
"""Correct line-number spacing emitted by tex4ht for fancyvrb listings."""

import re
import sys
from pathlib import Path

LINE_NUMBER = re.compile(
    r'<span\b(?=[^>]*\bclass\s*=\s*([\'"])[^\'"]*\becrm-0500\b[^\'"]*\1)'
    r'[^>]*>\s*\d+\s*</span\s*>',
    re.IGNORECASE,
)
LISTING = re.compile(
    r'<pre\b(?=[^>]*\bclass\s*=\s*([\'"])[^\'"]*\bfancyvrb\b[^\'"]*\1)'
    r'[^>]*>.*?</pre\s*>',
    re.IGNORECASE | re.DOTALL,
)


def fix_listing(match):
    listing = match.group(0)
    listing = re.sub(
        r"(<span class='ecrm-0500'>\d+)( +)</span>",
        lambda m: m.group(1) + '</span>' + ' ' * (len(m.group(2)) * 4 // 7),
        listing,
    )
    listing = re.sub(r"(<span class='ecrm-0500'>\d+)\n</span>", r'\1</span>\n', listing)
    # Some tex4ht versions put the last two line numbers on the same line,
    # padding the preceding code (or blank line) to the listing width.
    numbers = list(LINE_NUMBER.finditer(listing))
    if len(numbers) < 2:
        return listing
    previous, last = numbers[-2:]
    between = listing[previous.end():last.start()]
    if '\n' in between or '\r' in between:
        return listing
    between = re.sub(r' +(?=</span\s*>\s*$)', '', between, flags=re.IGNORECASE)
    between = between.rstrip(' ')
    return listing[:previous.end()] + between + '\n' + listing[last.start():]


def fix_html(html):
    return LISTING.sub(fix_listing, html)


if __name__ == '__main__':
    path = Path(sys.argv[1])
    path.write_text(fix_html(path.read_text(encoding='utf-8')), encoding='utf-8')
