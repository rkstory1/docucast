# Lessons (what went wrong or surprised us while building docucast and its demo)

Read this when something misbehaves. Each line is a mistake already made once. The first block is from the build of the skill and the Sarajevo demo (`references/example-film`), the second block is the older rules the skill was generalised from.

## Rebase onto plates and cut-outs (14 December 2026)

The first version of docucast asked ChatGPT for full scenes and split each into background and people with macOS Vision. The user
rejected the look. The skill was rebased onto the approved plate + transparent cut-out + blurred foreground kit, proved on a 30 s film
(`references/example-film`).

- **Rejection: split full scenes (Vision) give smeared empty backgrounds and cut-outs that look pasted.** Use plates (one image each)
  and true transparent cut-outs (one image each). Never ask for a finished scene with people in it.
- **Cut-outs come out with a real alpha channel when the prompt asks for a "fully transparent background (PNG with alpha channel)".**
  Check the alpha channel before use (minimum 0, `checkart.py`). A checkerboard baked into the pixels means redo.
- **Plates must be rich.** The prompt says "rich, dense, full of detail, nothing empty or flat" and "no people". Keep the centre open
  only where a character will stand; the rest is dense. A plate shown alone is still a flat image: add a foreground piece and air.
- **Camera aperture `ap: 2`.** Higher values blur the plate too much.
- **Text must stay in the frame.** Never let kin text cross the right edge: keep x so the longest line ends inside 1920 minus 120 px
  (the camera scales near layers, so type near an edge is cropped). Put captions at the top left, not at the bottom, when characters
  stand low. A foreground cut-out must not hide the type.
- **Cue refs.** kin words need `@frame` when a part has no voice yet; `cnt` takes plain refs; a ref inside a kin line counts from the
  previous word of the line.
- **ChatGPT queue.** About 2.5 minutes an image. Never reload the tab (the queue lives in the page), one agent at a time, one tab in front.
  `SKIP` marks mean the page was slow, not that the prompt failed: recover by scanning the chat DOM scroll container
  (`.thread-scroll-container`) for generated images and saving them in order under the queue names (`ksRecover()`), then check the
  saved pictures. The skip timeout is 10 minutes (it was 5 and skipped images that finished late).
- **Sound.** The voice sits 15 to 18 dB over the music. The camera is never still. Scene changes blend (push, zoom, bloom, melt), a plain
  cut is a hard beat only. The first version of the proof film used licensed library music and effects; the skill ships none and its
  `mix.py` uses the synthesised effects and generated beds, or the user's own track in `music/`.
- **A film in a licensed or third-party library's sound must not go into this repo.** Anything in `sfx/` and `music/` is made by `sfx.py`
  and `music.py`.

## Building the skill and the first demo (December 2026, earlier full-scene version; kept where still true)

- **setup.sh is a zsh script.** `bash scripts/setup.sh install` dies with a syntax error on `${0:A:h:h}`. Always `zsh scripts/setup.sh ...`.
- **Run the sound scripts from inside the video folder.** `sfx.py` and `sfxinfo.py` write and read `sfx/` relative to the current folder. `setup.sh new` runs them in a subshell for that reason; if you run them by hand, `cd` first.
- **Sound is synthesised, not downloaded.** `sfx.py` makes about 66 effects with numpy in about 10 s and `music.py` makes three beds in about 20 s. They are measured, not heard, by `sfxinfo.py`: a family of takes is only "not repetitive" when the takes differ in spectral centroid by more than 20 percent. Jitter every parameter per take.
- **`sound.py` varies the effect per cue** (a different take each time, pitch plus or minus 6 percent, level about plus or minus 1 dB, deterministic from the cue time). If a repeated sound bothers you, add takes to `sfx.py`, do not remove the variation.
- **The generated music is a bed, not a song.** A real project should drop its own track (or a CC0 one with the licence kept in `music/LICENSE.txt`) into `music/`. Say in the description which one you used.
- **ElevenLabs flow results are huge.** `creative_get_flow_run_status` returns word times and signed URLs, about 15 000 tokens a call. Poll once, then download the mp3 with curl from the signed URL. Do not poll in a loop.
- **The account usage call can be refused** by the connector. Sum the per-take credit cost the generate call reports (about 2.9 credits a word on `eleven_v4`).
- **A voice at 191 wpm is a little fast.** `PAUSE=0.4 bash pace.sh 1.0` brought a demo to 187 wpm without touching the voice. Change the pauses, never the speed of the take.
- **Numbers in the transcript.** whisper writes "19" and "10" where the script says "nineteen" and "ten"; align.py lists them as unmatched and that is fine as long as only the numerals and hyphenated words are unmatched.
- **`dump-shots.mjs` must run from `remotion/`.** From the video folder it fails with a stack trace about a missing entry point.
- **Describe a historical person by what is documented, not by name alone.** The model draws a stock "emperor" for a name. Give age, build, hair, mustache and the exact clothes once as a constant and reuse the same words.
- **ChatGPT refuses prompts that read like a plan of a violent event, but paints a plain scene.** "A bomb strikes the roof and bounces off" came back as text; a reaction, an aftermath or a place painted fine. Describe only what the camera sees; the voice and the sound carry the act. One reword per refusal, then drop the image.
- **A long chat forgets attached images** after about 6 pictures. Keep attached references to a few images, or start a new chat with them again.
- **Renders are quick on a Mac GPU.** 1080p took 72 s and 4K 5 min for a 92 s film, so render 1080p after every round of changes.
- **One ChatGPT tab, in front, composer cleared.** The runner pastes into the page and needs the tab visible and the composer empty.
- **Dramatized people.** Every long-dead person is a painted character. The upload needs the altered-or-synthetic content disclosure. Nothing on screen or in the voice says how the pictures were made.
- **The facts.** Disputed details are worded around ("about", "according to"). Check the lines that carry the video at the primary text; a line written from memory ("no money, no degree") is the one that turns out unsourced.

## Older rules (kept from the first versions of the style)

1. A shot is plate + cut-outs + a blurred foreground piece; the plate is sharp and dense, never darkened to make room for words.
2. No readable text inside a picture. Names, years and places are drawn by the edit, so they are always spelt right.
3. The camera is never still. Every shot has a drift and glides on words, and near and far layers move apart.
4. A new picture about every 3 seconds, a face on screen most seconds, and the thing the voice says is the thing on screen at that moment.
5. Cuts are timed to a word (the first letter of the word), never to a guess. Effects are timed to the same words from `events.json`.
6. Sound on nearly every beat but quiet under the voice: voice 15 to 18 dB over the music and 11 to 15 dB over the effects, master about -14 LUFS.
7. Look at the stills before the render. A contact sheet of every shot catches wrong hands, a second head, a modern object and stray letters in a minute; a 4K render does not.
8. Render at 1080p first, look, then 4K. A render over two minutes runs with nohup in the background and is polled, never waited on in the foreground.
9. Redo one picture with `ksAdd(prompt, name)` in the running chat, never by restarting the queue.
10. Keep the script spoken: short sentences, one idea each, numbers as words, no sentence a person would not say aloud.
