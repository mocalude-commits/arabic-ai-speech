# What the two example files actually say

The evidence behind [`before.mp3`](before.mp3) and [`after.mp3`](after.mp3). Nothing here is judged by ear.

## The files

| File | Text that was sent to the voice | Voice |
| --- | --- | --- |
| `before.mp3` | `الذكاء الاصطناعي تعلم من الأمثلة.` | `ar-EG-SalmaNeural`, rate `-10%` |
| `after.mp3` | `الذَّكَاءُ الاصْطِنَاعِيُّ تَعَلَّمَ مِنَ الأَمْثِلَةِ.` | same |

## How the transcripts were made

faster-whisper 1.2.1, model `small`, int8 on CPU, language `ar`, run at beam size 1, 2 and 5, 2026-12-14.

```bash
python3 -m pip install faster-whisper
python3 scripts/transcribe.py examples/before.mp3 examples/after.mp3
```

## Output

```
beam=1  before.mp3 :: الذكاء الاستناعية علم من الأمثلة
beam=1  after.mp3  :: الذكاء الاستناعي تعلم من الأمثلة

beam=2  before.mp3 :: الذكاء الاستناعية علم من الأمثلة
beam=2  after.mp3  :: الذكاء الاستناعي تعلم من الأمثلة

beam=5  before.mp3 :: الذكاء الاستناعية علم من الأمثلة
beam=5  after.mp3  :: الذكاء الاستناعي تعلم من الأمثلة
```

## Reading it

- **`before.mp3`: `تعلم` comes back as `علم`.** The ت is gone, in every run and at every beam size. The word was swallowed, which is exactly the failure this repo is about.
- **`after.mp3`: `تعلم` comes back whole.**
- Both files come back as `الاستناعي` where the text says `الاصطناعي`. The transcription model confuses ص and س in both directions, on both files, so that word proves nothing either way. Ignore it and read the `تعلم` column.

## What this cannot show

The transcript has no diacritics, so a wrong vowel on the right letters is invisible to it. Speech recognition proves a word vanished or merged. Only listening catches `تَطْلُب` against `تَطَلُّبٍ`.

Two models were tried: `base` produced `الذكاء للصطنع يتعلم` for both files, too weak to compare, and `medium` does not fit in the 2 GB this was tested on. `small` is the smallest one that reads the sentence clearly enough to see a missing letter.
