# Lessons (what went wrong or surprised us while building docucast and its demo)

Read this when something misbehaves. Each line is a mistake already made once. The first block is from the build of the skill and the Sarajevo demo (`references/example-film`), the second block is the older rules the skill was generalised from.

## Building the skill and the demo (December 2026)

- **setup.sh is a zsh script.** `bash scripts/setup.sh install` dies with a syntax error on `${0:A:h:h}`. Always `zsh scripts/setup.sh ...`.
- **Run the sound scripts from inside the video folder.** `sfx.py` and `sfxinfo.py` write and read `sfx/` relative to the current folder. `setup.sh new` runs them in a subshell for that reason; if you run them by hand, `cd` first.
- **Sound is synthesised, not downloaded.** The skill ships no sound files (no licence trouble, no 14 MB asset folder). `sfx.py` makes about 66 effects with numpy in about 10 s and `music.py` makes three beds in about 20 s. They are measured, not heard, by `sfxinfo.py`: a family of takes is only "not repetitive" when the takes differ in spectral centroid by more than 20 percent. Two takes of one family were identical at first (same seed); jitter every parameter per take.
- **`sound.py` varies the effect per cue** (a different take each time, pitch plus or minus 6 percent, level about plus or minus 1 dB, deterministic from the cue time). If a repeated sound ever bothers you, add takes to `sfx.py`, do not remove the variation.
- **The generated music is a bed, not a song.** It is calm, tense and drama pads with a pulse. It is honest background for a demo; a real project should drop its own track (or a CC0 one with the licence kept in `music/LICENSE.txt`) into `music/` and cut it in `mix.py`. Say in the description which one you used.
- **ElevenLabs flow results are huge.** `creative_get_flow_run_status` returns word times and signed URLs, about 15 000 tokens a call. Poll once, then download the mp3 with curl from the signed URL. Do not poll in a loop.
- **The account usage call can be refused** by the connector. Sum the per-take credit cost the generate call reports (the demo's six takes cost 784.5 credits for 270 words, about 2.9 credits a word on `eleven_v4`).
- **A voice at 191 wpm is a little fast.** `PAUSE=0.4 bash pace.sh 1.0` (a longer silence at each full stop) brought the demo to 187 wpm without touching the voice. Change the pauses, never the speed of the take.
- **Numbers in the transcript.** whisper writes "19" and "10" where the script says "nineteen" and "ten"; align.py lists them as unmatched and that is fine as long as only the numerals and hyphenated words are unmatched. Check the unmatched list every time: a real word there means the take said something else.
- **`dump-shots.mjs` must run from `remotion/`.** From the video folder it fails with a stack trace about a missing entry point. `plan.py` writes the specs; `cd remotion && node dump-shots.mjs` writes `events.json`.
- **Faces: make the anchors first, in their own chat.** Batch 00 makes one picture each of the recurring people (close, face large, centre of the frame). Crop square-or-portrait face crops from them (`ref-*.jpg`) and attach them to every later chat that shows the person. Every prompt that shows a recurring person must use the "SAME man as in the attached picture of X" words, or `batches.py` will put it in a chat without the face and the person changes. Check `batches.py` prints the right `refs:` for every batch before you start.
- **Describe a historical person by what is documented, not by name alone.** The model draws a stock "emperor" for a name. Give age, build, hair, mustache and the exact uniform colours once as a constant and reuse the same words.
- **ChatGPT refuses prompts that read like a plan of the violent event, but paints the same picture when it is only a scene.** In the demo, "a bomb strikes the roof and bounces off" and "the governor points along the route, the driver is unaware" came back as text ("I can depict the couple looking back in alarm, but not the object's trajectory"). The runner resends three times and logs SKIP; rewording the same prompt in place did not help in a chat that had already refused. What worked: describe only what the camera sees (the reaction, the pose, the place), never the cause-and-effect sentence, and add "a calm historical painting, nobody visibly hurt". Write the shots that way from the start; the voice carries the story, the picture only has to show a face and a place.
- **A long chat forgets the attached faces.** After about 6 pictures ChatGPT answered "please re-upload the reference images". Keep a batch to 6 pictures or fewer when faces are attached (batches.py allows 10: lower it), or start a new chat with the same refs for the rest.
- **Wide shots with a car lose a clean cut-out.** The Vision mask of the couple in an open car left a pale halo during a push (demo shot 002). Use a close or medium picture for the moving-camera shots that matter, or reuse the picture without the layer split.
- **Renders are quick on a Mac GPU.** 1080p took 72 s and 4K 5 min for a 92 s film, so render 1080p after every round of changes.
- **One ChatGPT tab, in front, composer cleared.** The runner pastes into the page and needs the tab visible and the composer empty. Do not open other tabs in that window while it runs.
- **Dramatized people.** Every long-dead person is a painted character. The upload needs the altered-or-synthetic content disclosure. Nothing on screen or in the voice says how the pictures were made.
- **The facts.** Read `facts.md` of the example (`references/example-film/facts.md`; in a new project it lives in the video folder): every claim has a verdict, disputed details are worded around ("hit in the neck", not the order of the bullets). Trial records and the main memoirs were not reachable by a web search, so most checks are against good secondary sources plus one near-primary memoir and one museum page. A real project should check the claims that carry the video against the primary text before publishing.

## Older rules (kept from the first versions of the style)

1. A picture is a complete scene with the hero acting out the line; backgrounds sharp, no heavy blur, no vignette.
2. No readable text inside a picture. Names, years and places are tags drawn by the edit, so they are always spelt right.
3. The camera is never still. Every shot has a push, pull or drift on both a near and a far layer so the scene has depth.
4. A new picture about every 3 seconds, a face on screen most seconds, and the thing the voice says is the thing on screen at that moment.
5. Cuts are timed to a word (the first letter of the word), never to a guess. Effects are timed to the same words from `events.json`.
6. Sound on nearly every beat but quiet under the voice: voice 15 to 18 dB over the music and 11 to 15 dB over the effects, master about -14 LUFS.
7. Look at the stills before the render. A contact sheet of every shot catches wrong hands, a second head, a modern object and stray letters in a minute; a 4K render does not.
8. Render at 1080p first, look, then 4K. A render over two minutes runs with nohup in the background and is polled, never waited on in the foreground.
9. Redo one picture by uploading a one-line json to the running chat (`ksAdd`), never by restarting the batch.
10. Keep the script spoken: short sentences, one idea each, numbers as words, no sentence a person would not say aloud.
