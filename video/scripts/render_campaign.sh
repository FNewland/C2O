#!/usr/bin/env bash
# Render every course video with the new English voice (December 2026), one video at a time,
# in the order of video/STORYBOARD_AUDIT_2026-12.md, without filling the Mac's memory.
#
#   bash video/scripts/render_campaign.sh              # everything that is ready: 26 in both languages, then 44 in English
#   bash video/scripts/render_campaign.sh both         # only the 26 corrected or new videos (English and French)
#   bash video/scripts/render_campaign.sh en           # only the 44 unchanged videos (English; their French is kept)
#   bash video/scripts/render_campaign.sh status       # what is done and what is left; renders nothing
#   bash video/scripts/render_campaign.sh restart      # forget what this campaign has done and begin again
#
# Stop it at any time with Ctrl-C and run the same command again: finished videos are skipped
# and narrated sentences are cached, so it carries on from the video it was on.
#
# How it keeps memory down
#   - one video at a time; the narration, the screen capture and the encoding are separate steps
#   - the voice model is retired and reloaded every 25 sentences (C2O_CBX_RECYCLE), because on
#     Apple GPUs its memory grows with every sentence; a sentence that still runs out of memory
#     is voiced again by a fresh model
#   - before each video the script waits until macOS reports at least 15 % of memory free
#     (MEM_FREE_MIN); closing browsers and other large applications makes that wait short
#   - the Mac is kept awake while it runs (caffeinate), so an overnight run is not cut by sleep
#
# Held videos (a hold: line in the storyboard; see HELD_TAKES_2026-12-13.md) are skipped. A video
# that fails is listed at the end and does not stop the others.
#
# 13 December 2026: the videos whose hold was lifted after a silent take in both languages
# (HELD_TAKES_2026-12-13.md) joined the both-languages list, in week order. A video already
# rendered in this campaign keeps its .done-<lang> markers and is not redone.
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p out
stamp=out/.campaign-2026-12-voice
mode="${1:-all}"

# In week order, from STORYBOARD_AUDIT_2026-12.md section (b). The first two are needed first;
# V-SCDF-25 is in the batch of 11 January. The held videos lifted on 13 December are marked (h).
BOTH=(V-DES-02 V-CON-06 V-CRS-01 V-SCDF-25 V-CRS-02 V-SCDF-01 V-SCDF-08 V-SCDF-27       # (h): 25, 08, 27
      V-SEAT-01 V-SEAT-02 V-SEAT-03 V-SEAT-05 V-SEAT-07 V-SEAT-11                    # (h): week 3
      V-DES-06 V-SCDF-02 V-SCDF-18 V-DES-07 V-CRS-03 V-SCDF-26                             # (h): 26
      V-OPS-14 V-OPS-01 V-OPS-04 V-OPS-06 V-CRS-04 V-CRS-05)
EN_ONLY=(V-DES-01
         V-DES-03 V-SCDF-14 V-SCDF-10 V-DES-05 V-SCDF-11
         V-SCDF-17 V-DES-04 V-SCDF-04
         V-SCDF-12 V-CON-02 V-DES-08
         V-DES-09 V-DES-10 V-SCDF-03 V-DES-14 V-SCDF-09 V-SCDF-13 V-SCDF-19 V-SCDF-05 V-SCDF-20
         V-SCDF-06 V-DES-11 V-DES-12 V-DES-13 V-SCDF-22 V-SCDF-23 V-SCDF-15 V-SCDF-24 V-SCDF-07 V-SCDF-21
         V-CON-05
         V-OPS-02 V-OPS-03 V-PLN-01 V-CON-04
         V-OPS-05 V-OPS-07 V-OPS-08 V-OPS-09 V-OPS-10 V-OPS-11
         V-OPS-12 V-OPS-13)

low() { echo "$1" | tr 'A-Z' 'a-z'; }
is_done() {  # $1 = id, then the languages
  local id=$1 d l; shift
  d="out/$(low "$id")"
  [ -f "$stamp" ] || return 1
  for l in "$@"; do
    [ -f "$d/.done-$l" ] && [ "$d/.done-$l" -nt "$stamp" ] && [ "$d/.done-$l" -nt "storyboards/$id.yaml" ] || return 1
  done
}
count_done() {  # $1 = "en fr" or "en", then ids
  local langs=$1 n=0 id; shift
  for id in "$@"; do is_done "$id" $langs && n=$((n + 1)); done
  echo $n
}
status() {
  echo "Both languages: $(count_done "en fr" "${BOTH[@]}") of ${#BOTH[@]} done"
  echo "English only:   $(count_done "en" "${EN_ONLY[@]}") of ${#EN_ONLY[@]} done"
  local id left=()
  for id in "${BOTH[@]}"; do is_done "$id" en fr || left+=("$id"); done
  for id in "${EN_ONLY[@]}"; do is_done "$id" en || left+=("$id"); done
  [ ${#left[@]} -gt 0 ] && echo "Left: ${left[*]}"
  echo "Held (not in this campaign): $(grep -l '^hold:' storyboards/*.yaml | wc -l | tr -d ' ') videos; see HELD_TAKES_2026-12-13.md"
}

case "$mode" in
  status) status; exit 0 ;;
  restart) rm -f "$stamp"; echo "Campaign reset. Run the script again to begin from the first video."; exit 0 ;;
  all|both|en) ;;
  *) echo "usage: render_campaign.sh [all|both|en|status|restart]"; exit 1 ;;
esac

# keep the Mac awake for as long as this script runs
if command -v caffeinate >/dev/null 2>&1 && [ -z "${C2O_CAFFEINATED:-}" ]; then
  C2O_CAFFEINATED=1 exec caffeinate -i bash "$0" "$@"
fi

# the voice must be installed
ref="${C2O_VIDEO_CACHE:-$HOME/.cache/c2o-video}/voices/franz_en.wav"
[ -f "$ref" ] || { echo "no English voice recording at $ref (see VOICE_REDO_EN.md, step 3)"; exit 1; }
[ -f "$stamp" ] || { touch "$stamp"; sleep 1; }

export RESUME_STAMP="$stamp" FORCE=1
export C2O_CBX_RECYCLE="${C2O_CBX_RECYCLE:-25}" MEM_FREE_MIN="${MEM_FREE_MIN:-15}"
rc=0
if [ "$mode" != en ]; then
  echo "== Both languages: ${#BOTH[@]} corrected or new videos"
  bash scripts/render_all.sh "${BOTH[@]}" || rc=1
fi
if [ "$mode" != both ]; then
  echo "== English only: ${#EN_ONLY[@]} unchanged videos (French kept)"
  LANG_ONLY=en bash scripts/render_all.sh "${EN_ONLY[@]}" || rc=1
fi
echo
status
[ $rc = 0 ] || echo "Some videos failed: see the lists above and video/out/render_all.log, then run this script again."
exit $rc
