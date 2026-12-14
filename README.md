# arabic-ai-speech

**English** | [العربية](README.ar.md)

AI reads Arabic wrong, and it is not the model's fault: Arabic writing leaves the short vowels out, so one written word can be several different words. This repo is the fix. Diacritize the text, check the diacritization with a script instead of by eye, and know exactly where that stops being enough.

Works with any engine that takes Arabic text: TTS voices, voice agents, IVR menus, audiobooks, dubbing, screen readers.

## The problem

Arabic script writes consonants and long vowels. The short ones (fatha, damma, kasra, shadda, tanween) are normally left out, so `علم` is *knowledge* (`عِلْم`), *flag* (`عَلَم`) and *he knew* (`عَلِمَ`) at the same time. A speech engine has to choose a reading, and it chooses by statistics, not by what your sentence means.

What that sounds like in practice: the wrong word form on exactly the words that carry the meaning, and now and then a word swallowed completely. Slowing the voice down or changing the voice does not fix it. The text has to say which word it is.

## Hear it

Same sentence, same voice (`ar-EG-SalmaNeural`, rate `-10%`), one file without diacritics and one with:

- [`examples/before.mp3`](examples/before.mp3): `الذكاء الاصطناعي تعلم من الأمثلة.`
- [`examples/after.mp3`](examples/after.mp3): `الذَّكَاءُ الاصْطِنَاعِيُّ تَعَلَّمَ مِنَ الأَمْثِلَةِ.`

In the first file the word `تعلم` is swallowed and the voice says `علم`. In the second it says `تَعَلَّمَ`.

## Verify it yourself

Do not take the audio on trust. Transcribe both files and read what the machine heard:

```bash
python3 -m pip install faster-whisper
python3 scripts/transcribe.py examples/before.mp3 examples/after.mp3
```

```
examples/before.mp3 :: الذكاء الاستناعية علم من الأمثلة
examples/after.mp3 :: الذكاء الاستناعي تعلم من الأمثلة
```

`تعلم` is gone from the first and whole in the second. The full evidence, with the model, the settings and the runs at three beam sizes, is in [`examples/transcripts.md`](examples/transcripts.md).

Two things to know before you rely on this check: the transcript carries no diacritics, so it cannot show a wrong vowel, only a word that vanished or merged; and this model confuses ص and س in both files, so read it for missing words, not for spelling.

### Before and after

| Unvocalized | Diacritized | What the bare version can turn into |
| --- | --- | --- |
| رفع علم البلد | رَفَعَ عَلَمَ الْبَلَدِ | عِلْم (knowledge) instead of عَلَم (flag) |
| تعلم العلم النافع | تَعَلَّمَ الْعِلْمَ النَّافِعَ | تَعْلَم (you know) instead of تَعَلَّم (learned) |
| كتب الطالب الدرس | كَتَبَ الطَّالِبُ الدَّرْسَ | كُتُب (books) instead of كَتَبَ (wrote) |
| نزل المطر | نَزَلَ الْمَطَرُ | نَزَّلَ (sent down) instead of نَزَلَ (fell) |
| قال إن العمل شاق | قَالَ إِنَّ الْعَمَلَ شَاقٌّ | قُلْ (say!) or قِيلَ (it was said) instead of قَالَ |
| حسب ما قال | حَسَبَ مَا قَالَ | حَسْب (according to) instead of حَسَبَ (he counted) |

## The fix, in four steps

1. Write the script in plain Arabic, one sentence per line.
2. Add full harakat by hand, sentence by sentence.
3. Check every line against the original with a script. This step is not optional.
4. Synthesize. Build the track from the checked lines.

```bash
git clone https://github.com/mocalude-commits/arabic-ai-speech.git
cd arabic-ai-speech

python3 -m pip install edge-tts
python3 scripts/check_diacritics.py examples/before.txt examples/after.txt
scripts/build_vo.sh examples/after.txt vo.mp3 ar-EG-ShakirNeural -10% 500
```

`check_diacritics.py` prints `OK: 1 line(s) match, only diacritics were added` or fails with the line number, the character position and both versions.

`build_vo.sh` synthesizes each line, retries when the service drops the connection, puts 500 ms of silence between sentences and writes one 24 kHz mono mp3. Its arguments are the sentences file, the output file, the voice, the rate and the pause in milliseconds.

## Why not just run an automatic diacritizer

We tried `mishkal` and it made the text worse: it produced «تَطَلُّبٍ» where the sentence said «تَطْلُب», and put a wrong hamza on «الاصطناعي» («الأصطناعي»). An automatic diacritizer is a model too. It picks the statistically likely vowel pattern, which is the same failure as the voice, just one step earlier, and it fails silently.

If you use one anyway, the check below is what catches it. That is the whole point of keeping the original next to the diacritized file.

## The check, and what it cannot do

The check strips the diacritics back off and compares the remaining letters with the original, line by line.

It catches: an added letter, a dropped letter, two letters swapped, a different hamza form (`ا` against `أ` or `إ`), a wrong word order inside a line. In short, any way the text stopped being the same text.

It does not catch: a wrong vowel on the right letters. `تَطْلُب` and `تَطَلُّبٍ` are the same letters, so the script passes them both, and only the sound tells you which one you got. That is why the last step of the pipeline is always: listen to the whole thing once, with the text in front of you.

## Danger words

Some words have several readings and are the ones that come out wrong. Diacritize every occurrence. The full list is in [`danger-words.txt`](danger-words.txt); a rough first pass over a script:

```bash
grep -nE 'علم|تعلم|كتب|قال|عين|حرف|جمل|قلب|سكن|نزل|أمن|حسب|شهد|درس|بدأ|بنى|وعد|رسم|عمل' sentences.txt
```

That grep misses prefixed forms (`والعلم`, `بالكتاب`) and flags substrings, so treat it as a reminder of what to look for, not as a check. Add your own words to the list when you catch one.

## When diacritics are not enough: respelling

If a word is correctly diacritized and still comes out wrong, write the sound instead of the word:

- **Latin names and brands**: spell them in Arabic letters the way they are said, `ChatGPT` becomes `شات جي بي تي`.
- **Formal against colloquial**: if the voice insists on reading a colloquial line formally, write the colloquial spelling. An Egyptian script says `عايز إيه`, not `ماذا تريد`.
- **Acronyms**: spell the letters, `AI` becomes `إيه آي`, if that is what you want said.

Respelling changes the letters, so update the original file in the same edit or the check will fail on purpose.

## Limits, honestly

- **The check is about letters.** Wrong vowels pass it. Ears are still part of the pipeline.
- **One voice is not all voices.** Settings here were verified on three Arabic voices; test your own voice on a few danger words before a long session.
- **Long scripts need chunking.** Synthesize sentence by sentence and assemble, as `build_vo.sh` does; do not send a 20-minute block to a TTS service and hope.
- **Other engines**: the text fix is engine-independent. The commands here use `edge-tts` because it is free and needs no account.
- **No audio assets.** No music, no voices of real people, nothing licensed here. Bring your own.

## Files

| Path | What it is |
| --- | --- |
| [`SKILL.md`](SKILL.md) | The full guide: the whole pipeline in detail, the commands, the failure modes and what was actually verified. |
| [`scripts/check_diacritics.py`](scripts/check_diacritics.py) | Letter-level comparison of original and diacritized text. Exit code 1 on any change. |
| [`scripts/build_vo.sh`](scripts/build_vo.sh) | Per-line synthesis, retries, pauses, one final mp3. |
| [`scripts/transcribe.py`](scripts/transcribe.py) | Transcribe audio with faster-whisper, to check what was actually said. |
| [`danger-words.txt`](danger-words.txt) | Words with more than one reading. |
| [`examples/`](examples/) | One sentence before and after diacritization, as text and as audio, plus [`transcripts.md`](examples/transcripts.md), what the two files were heard as. |

## License

MIT. See [LICENSE](LICENSE).
