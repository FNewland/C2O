# Redoing the English narration voice

Written 11 December 2026. The English narration sometimes sounds Australian or New Zealand, and
sometimes American. The French voice is not changed.

## Why it slips

The voice is cloned from one short recording (`~/.cache/c2o-video/voices/franz_en.wav`). Two things
decide the accent of each sentence:

- **The first seconds of the recording.** The model listens to the first 6 seconds for delivery and
  accent and the first 10 seconds for timbre, and ignores the rest. A take that opens with a pause,
  a breath or a neutral word gives it little to hold on to.
- **Chance, sentence by sentence.** Each sentence is generated separately with some randomness
  (the model's temperature, 0.8 until now). Most land on your accent and a few wander.

So there are three fixes, used together: a better recording, a lower temperature, and a way to
voice one stray sentence again.

## 1. Record three takes

Quiet room, the microphone you would use for a lecture at a hand's width from your mouth, no music
or fan. Speak at lecture pace, as you would to the class. **Start speaking within half a second of
pressing record** and stop after the last word. Each take is 12 to 15 seconds.

Take 1:

> After the last pass of the day, the data can't be downlinked until the antenna is back over the
> ground station. We asked the flight director to start the transfer half an hour later.

Take 2:

> The spacecraft passes over northern Canada four times a day. On each pass the team checks the
> battery, the temperature of the payload, and the data waiting to come down.

Take 3:

> Hello, I'm Franz Newland. In this course we are going to design a small spacecraft together,
> and then fly it from our own mission control. Let's start with what the mission is for.

The first two are loaded with the vowels that have been slipping (last, pass, can't, after, half,
data, battery, Canada). The third is how you open a class.

Save each as WAV. From QuickTime Player (File, New Audio Recording, saved as .m4a):

```bash
cd ~/Desktop
for n in 1 2 3; do afconvert -f WAVE -d LEI16@24000 -c 1 take$n.m4a take$n.wav; done
```

The recordings are personal. Keep them out of the repository.

## 2. Compare by ear

```bash
cd ~/C2O/video
python3 scripts/voice_ab.py --ref ~/Desktop/take1.wav --ref ~/Desktop/take2.wav --ref ~/Desktop/take3.wav
open out/voice_ab/index.html
```

This voices eight sentences for each take and for the recording in use now, with four groups of
settings: 128 short clips, about 10 to 20 minutes on the Mac (an estimate). The page has one
row per recording and setting and one column per sentence. The right row sounds like you, and
British, in every column. `--quick` voices three sentences instead of eight.

## 3. Install the choice

```bash
cp ~/Desktop/take2.wav ~/.cache/c2o-video/voices/franz_en.wav     # the take of the row you chose
```

In `video/voices.yaml` under `en:` set the three numbers of that row, for example:

```yaml
  exaggeration: 0.35
  cfg_weight: 0.6
  temperature: 0.6
```

Confirm on one whole video before rendering the rest:

```bash
python -m c2ovideo build V-CRS-02 --lang en
open out/v-crs-02/v-crs-02.en.mp4
```

## 4. A sentence that still slips

```bash
python -m c2ovideo retake V-CRS-02 "words from the sentence"
python -m c2ovideo build V-CRS-02 --lang en
```

`retake` gives that one sentence a new reading and leaves every other sentence as it is. The
take numbers are kept in `video/lexicon/retakes.yaml`, so a later render reproduces them.

## 5. Render again

A new recording or new settings change the cache key of every English sentence, so nothing old is
reused. French audio stays cached and is not voiced again.

```bash
cd ~/C2O/video
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh batch1          # the two needed by 11 January first
LANG_ONLY=en FORCE=1 bash scripts/render_all.sh                 # then every video, English only
bash scripts/render_all.sh course seats consoles                # the winter 2027 videos, both languages
python -m c2ovideo langs                                        # which videos still miss a language
```

The script can be stopped and restarted; finished videos are skipped and narrated sentences are
cached. By the timings in `RENDER_AND_PUBLISH_2027.md`, all English videos are on the order of a
day of Mac time, so run it in week order or overnight.
