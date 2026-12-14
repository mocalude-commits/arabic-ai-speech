#!/usr/bin/env python3
"""Transcribe Arabic audio so you can compare what was actually said.

    python3 -m pip install faster-whisper
    python3 scripts/transcribe.py examples/before.mp3 examples/after.mp3

The output drops the diacritics, so this shows a word that vanished or
merged. It cannot show a wrong vowel on the right letters.
"""
import sys


def main(argv):
    files = argv[1:]
    if not files:
        print('usage: transcribe.py audio.mp3 [more.mp3 ...]', file=sys.stderr)
        return 2
    from faster_whisper import WhisperModel

    model = WhisperModel('small', device='cpu', compute_type='int8')
    for path in files:
        segments, _ = model.transcribe(path, language='ar', beam_size=5)
        text = ' '.join(s.text.strip() for s in segments)
        print(f'{path} :: {text}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
