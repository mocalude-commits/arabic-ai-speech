---
name: arabic-ai-speech
description: "Make an Arabic speech engine say the intended word: hand diacritization, a letter-level check that runs in a script, the words that need it, respelling when diacritics are not enough, free voices, rate and pause settings, and the failure modes seen in practice."
---

# Arabic speech that says the right word

## Why the text is the problem

Arabic is written without its short vowels. `كتب` is *he wrote*, `كُتُب` is *books* and `كُتِبَ` is *it was written*; on the page they are the same four letters. A speech engine has to pick one, and it picks from the statistics of its training text, not from the sentence you wrote. On the words that carry the meaning, that guess is often wrong, and a word can also disappear from the audio completely.

Nothing in the engine's settings fixes this. Slower rate, another voice, another engine: the input still does not say which word it is. Two things do:

1. Diacritize the text by hand, so every word is spelled the way it must be read.
2. Check the diacritized text against the original with a script, so a human typo cannot reach the microphone.

## Pipeline

1. Write the script in plain Arabic, one sentence per line.
2. Diacritize by hand, line by line.
3. Run `scripts/check_diacritics.py` on both files. Mandatory.
4. Synthesize with `scripts/build_vo.sh`: per-line calls, retries, pauses, one mp3.
5. Listen end to end once, text in hand. The check covers letters, not vowels.

## 1. Script format

One sentence per line. No numbering, no timestamps, no stage directions. `build_vo.sh` reads the file line by line and synthesizes each line on its own, so a line break is a sentence break, and a pause.

```
في البداية كان السؤال واحدا.
هل تستطيع الآلة أن تفكر؟
```

Keep a second file next to it with the same sentences, same order, diacritized. The pair is what the check compares, and it is also what you hand to a reader or an editor later.

## 2. Diacritize by hand

Full harakat on every word: fatha, damma, kasra, shadda, sukun, tanween. Short sentences stay correct longer than long ones; when a sentence fights you, split it.

**Do not use an automatic diacritizer as the source of truth.** `mishkal` was tried and produced wrong words: «تَطَلُّبٍ» where the script said «تَطْلُب», and «الْاِصْطِنَاعِيّ» with a wrong hamza on «الاصطناعي». It is a model too, choosing the statistically likely pattern, which is the same mistake as the voice one step earlier, and it makes it silently.

### The words that need it

`danger-words.txt` lists the words with more than one reading. The important ones:

| Word | Readings |
| --- | --- |
| علم | عِلْم (knowledge) / عَلَم (flag) / عَلِمَ (knew) |
| تعلم | تَعَلَّم (learned) / تَعْلَم (you know) |
| كتب | كَتَبَ (wrote) / كُتُب (books) / كُتِبَ (was written) |
| قال | قَالَ (said) / قُلْ (say!) / قِيلَ (it was said) |
| عين | عَيْن (eye, spring) / عَيَّنَ (appointed) |
| حرف | حَرْف (letter) / حَرَّفَ (distorted) / حِرَف (crafts) |
| جمل | جُمَل (sentences) / جَمَل (camel) / جَمَّلَ (beautified) |
| قلب | قَلْب (heart) / قَلَبَ (flipped) |
| سكن | سَكَن (dwelling) / سَكَّنَ (housed) / سُكَّان (residents) |
| نزل | نَزَلَ (descended) / نَزَّلَ (sent down) / نُزُل (lodging) |
| أمن | أَمْن (security) / أَمِنَ (felt safe) / آمَنَ (believed) |
| حسب | حَسَب (according to) / حَسَّبَ (calculated) / حَسْب (enough) |
| شهد | شَهِدَ (witnessed) / شَهْد (honey) / شُهُود (witnesses) |
| درس | دَرْس (lesson) / دَرَسَ (studied) / دَرَّسَ (taught) |
| بدأ | بَدَأَ (began) / بَدَّأَ (started something) |
| بنى | بَنَى (built) / بُنَى (structures) |
| وعد | وَعْد (promise) / وَعَدَ (promised) |
| رسم | رَسْم (drawing) / رَسَمَ (drew) / رُسُوم (fees) |
| عمل | عَمَل (work) / عَمِلَ (worked) / عَمَّلَ (employed) |

A first pass over a script, before you start:

```bash
grep -nE 'علم|تعلم|كتب|قال|عين|حرف|جمل|قلب|سكن|نزل|أمن|حسب|شهد|درس|بدأ|بنى|وعد|رسم|عمل' sentences.txt
```

It misses prefixed forms (`والعلم`, `بالكتاب`) and it flags substrings, so it is a reminder of what to look for, not a check. Extend the list as you catch new words.

## 3. Check the diacritics

```bash
python3 scripts/check_diacritics.py original.txt diacritized.txt
```

The two files must be line-aligned: same sentences, same order. The script removes harakat and tatweel from each diacritized line and compares the remaining letters with the original line. Any added, dropped or swapped letter, and any different hamza form, fails that line with its number, the character position and both versions. Exit code is 0 when every line matches, 1 otherwise, so it drops straight into a build:

```bash
python3 scripts/check_diacritics.py script.txt script.diac.txt || exit 1
```

This is what caught the only error that reached a finished voiceover: «الاصطناعي» had come back as «الأصطناعي».

**What it cannot catch:** a wrong vowel on the right letters. `تَطْلُب` and `تَطَلُّبٍ` share every letter, so both pass. That is why step 5 is listening, not an optional extra.

## 4. Synthesize

```bash
python3 -m pip install edge-tts          # 7.4.2 tested
export PATH="$HOME/.local/bin:$PATH"     # the edge-tts script often lands there
edge-tts --list-voices | grep '^ar'      # the current Arabic voice list
```

Voices that were verified free and working, no account, no card:

| Voice | Language | Gender |
| --- | --- | --- |
| `ar-EG-ShakirNeural` | Egyptian Arabic | male |
| `ar-EG-SalmaNeural` | Egyptian Arabic | female |
| `ar-SA-HamedNeural` | Saudi Arabic | male |

`ar-AE-Rashid` is not in the edge-tts list; the `ar-AE` voices there are `ar-AE-FatimaNeural` and `ar-AE-HamdanNeural`. Rashid exists on Azure, which needs a card.

One command builds the whole track:

```bash
scripts/build_vo.sh sentences.txt vo.mp3 ar-EG-ShakirNeural -10% 500
```

Arguments: sentences file, output, voice, rate, pause in milliseconds. It prints the sentence count and the final duration. Inside, it:

- synthesizes each line separately, so one bad sentence does not ruin the file;
- retries each line three times, because the service sometimes closes the connection and returns no audio at all;
- rejects an empty or unreadable mp3 before moving on;
- writes 500 ms of silence and concatenates with a re-encode (`libmp3lame -q:a 4 -ar 24000 -ac 1`), because `-c copy` on mp3 segments produced non-monotonic DTS warnings;
- leaves one 24 kHz mono mp3.

Rate and pauses:

- **`-10%`**, not the default. The default sounds rushed on Arabic narration.
- **450-600 ms between sentences.** Enough to hear a full stop, short enough not to drag.
- A pause inside a sentence: split it into two lines. A comma does not reliably add one.

## 5. Listen, then transcribe

Play the whole track once with the text in front of you. You are listening for three things the script cannot see: a wrong vowel, a word that came out as a different word, and a word that vanished. Note the timestamp and fix that line only; re-render from the sentence files, not by cutting the mp3.

The vanished word has a written check too:

```bash
python3 -m pip install faster-whisper
python3 scripts/transcribe.py vo.mp3
```

It prints what a speech model heard. A word in the script that is missing from the transcript is the swallowed-word failure; fix it in the text (respell it or split the sentence) and render that line again. `examples/transcripts.md` records exactly this for one sentence, unvocalized and diacritized.

Read it for missing words, not for spelling. The transcript has no harakat, so `تَطْلُب` and `تَطَلُّبٍ` come back identically, and a small model mishears some consonants in both directions.

## Failure modes seen

| Symptom | Cause | Fix |
| --- | --- | --- |
| Wrong word form, same letters | unvocalized or wrongly vocalized text | diacritize, then check the letters |
| A word missing from the audio | engine skipped it | respell that word, or split the sentence |
| `ValueError: Invalid voice` | short voice ID | use the full ID, `ar-EG-ShakirNeural` |
| `--rate -10%` treated as an option | argparse | write `--rate=-10%` |
| `ConnectionClosedBeforeAudio` | service dropped the call | retry; `build_vo.sh` does it three times |
| Non-monotonic DTS warnings on concat | `-c copy` on mp3 | re-encode on concat |
| Audio right, text wrong in the subtitles | the checked file and the subtitle file drifted | generate both from the same source |

## When diacritics are not enough: respelling

If a word is correctly diacritized and still comes out wrong, write the sound:

- **Latin names and brands**: Arabic letters the way they are said, `ChatGPT` becomes `شات جي بي تي`.
- **Formal against colloquial**: if the voice insists on the formal reading of a colloquial line, write the colloquial spelling. Egyptian scripts say `عايز إيه`, not `ماذا تريد`.
- **Acronyms**: spell the letters, `AI` becomes `إيه آي`, if that is the sound you want.

Respelling changes the letters, so change the original file in the same edit, or the check fails on purpose.

## What was verified, and what was not

Verified by running it (edge-tts 7.4.2, Linux, Python 3, 2026-12-14):

- The three voices synthesize Arabic; the short voice ID fails with `ValueError`; `--rate=-10%` works; output is 24 kHz mono mp3.
- The same sentence unvocalized and diacritized produces different audio, and both render.
- `build_vo.sh` produced a 13.38 s track from three sentences with 500 ms pauses.
- `check_diacritics.py` passes correctly diacritized lines and fails «الأصطناعي» against «الاصطناعي» at the hamza.
- faster-whisper (`small`, int8, CPU, language `ar`) hears «الذكاء الاستناعية علم من الأمثلة» from the unvocalized example and «الذكاء الاستناعي تعلم من الأمثلة» from the diacritized one, at beam 1, 2 and 5: `تعلم` is swallowed in the first and whole in the second. `base` was too weak to compare and `medium` did not fit in 2 GB.

Not re-tested for this guide, taken from the run that produced the material:

- The `mishkal` failures and the swallowed-word cases.
- Voice quality beyond intelligibility: which voice suits which kind of recording is a listening decision.
- Anything longer than a few minutes: test the full script before committing to a long session.

## Files

- `SKILL.md`: this guide
- `scripts/check_diacritics.py`: letter-level comparison, exit 1 on any change
- `scripts/build_vo.sh`: per-line synthesis, retries, pauses, final mp3
- `danger-words.txt`: words with more than one reading
- `scripts/transcribe.py`: transcribe audio with faster-whisper, to see what was actually said
- `examples/`: one sentence before and after diacritization, text and audio, and `transcripts.md`, what the two files were heard as
