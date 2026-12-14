#!/usr/bin/env python3
"""Compare a diacritized Arabic file with its undiacritized original.

Every line of the diacritized file must equal the matching line of the
original once harakat (and tatweel) are removed. If a letter was added,
dropped, swapped or written with a different hamza, the line fails.

Usage:
    check_diacritics.py original.txt diacritized.txt

Exit code 0 = every line matches, 1 = at least one line differs.
"""
import sys

# Arabic diacritics: harakat, tanween, shadda, sukun, superscript alef,
# Quranic marks, and tatweel (kashida). None of them change the word.
MARKS = set(
    '\u0610\u0611\u0612\u0613\u0614\u0615\u0616\u0617\u0618\u0619\u061a'
    '\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0653\u0654\u0655'
    '\u0656\u0657\u0658\u0659\u065a\u065b\u065c\u065d\u065e\u065f\u0670'
    '\u06d6\u06d7\u06d8\u06d9\u06da\u06db\u06dc\u06dd\u06de\u06df\u06e0'
    '\u06e1\u06e2\u06e3\u06e4\u06e5\u06e6\u06e7\u06e8\u06e9\u06ea\u06eb'
    '\u06ec\u06ed\u0640'
)


def bare(text):
    return ''.join(ch for ch in text if ch not in MARKS)


def lines(path):
    with open(path, encoding='utf-8') as fh:
        return [ln.strip() for ln in fh if ln.strip()]


def first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b))


def main(argv):
    if len(argv) != 3:
        print(__doc__.strip().splitlines()[-2], file=sys.stderr)
        print('usage: check_diacritics.py original.txt diacritized.txt', file=sys.stderr)
        return 2
    orig, dia = lines(argv[1]), lines(argv[2])
    if len(orig) != len(dia):
        print(f'FAIL line count: original {len(orig)}, diacritized {len(dia)}', file=sys.stderr)
        return 1
    bad = 0
    for n, (o, d) in enumerate(zip(orig, dia), 1):
        b = bare(d)
        if b == o:
            continue
        bad += 1
        i = first_diff(o, b)
        print(f'FAIL line {n} at character {i + 1}')
        print(f'  original    : {o}')
        print(f'  diacritized : {d}')
        print(f'  without marks: {b}')
    if bad:
        print(f'{bad} of {len(orig)} line(s) changed the letters')
        return 1
    print(f'OK: {len(orig)} line(s) match, only diacritics were added')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
