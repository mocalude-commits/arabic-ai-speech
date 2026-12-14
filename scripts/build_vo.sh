#!/usr/bin/env bash
# Build one Arabic voiceover track from a file of sentences.
# Usage: build_vo.sh sentences.txt out.mp3 [voice] [rate] [pause_ms]
#   sentences.txt : one sentence per line, already diacritized and checked
#   voice         : default ar-EG-ShakirNeural (male, Egyptian)
#   rate          : default -10%
#   pause_ms      : silence between sentences, default 500
set -euo pipefail

IN=${1:?usage: build_vo.sh sentences.txt out.mp3 [voice] [rate] [pause_ms]}
OUT=${2:?usage: build_vo.sh sentences.txt out.mp3 [voice] [rate] [pause_ms]}
VOICE=${3:-ar-EG-ShakirNeural}
RATE=${4:--10%}
PAUSE_MS=${5:-500}

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
n=0
: > "$WORK/list.txt"

# edge-tts drops the connection now and then; retry, never keep an empty file
synth() { # $1 = text file, $2 = out mp3
  local i
  for i in 1 2 3; do
    rm -f "$2"
    if edge-tts -v "$VOICE" --rate="$RATE" -f "$1" --write-media "$2" --no-progress >/dev/null 2>&1 \
       && [ -s "$2" ] && ffprobe -v error -show_entries format=duration -of csv=p=0 "$2" >/dev/null 2>&1; then
      return 0
    fi
    sleep 2
  done
  echo "FAILED after 3 tries: $(cat "$1")" >&2
  return 1
}

PAUSE=$(python3 -c "print(f'{${PAUSE_MS}/1000:.3f}')")
ffmpeg -y -loglevel error -f lavfi -i anullsrc=r=24000:cl=mono -t "$PAUSE" -q:a 9 "$WORK/pause.mp3"

while IFS= read -r line || [ -n "$line" ]; do
  line=$(printf '%s' "$line" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
  [ -z "$line" ] && continue
  n=$((n + 1))
  printf '%s' "$line" > "$WORK/s.txt"
  synth "$WORK/s.txt" "$WORK/s.mp3"
  echo "file '$WORK/s.mp3'" >> "$WORK/list.txt"
  echo "file '$WORK/pause.mp3'" >> "$WORK/list.txt"
done < "$IN"

[ "$n" -gt 0 ] || { echo "no sentences in $IN" >&2; exit 1; }
ffmpeg -y -loglevel error -f concat -safe 0 -i "$WORK/list.txt" \
  -c:a libmp3lame -q:a 4 -ar 24000 -ac 1 "$OUT"
echo "$n sentence(s) -> $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
