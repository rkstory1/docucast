# Run log: building docucast and the Sarajevo 1914 demo (14 Dec 2026)

Times are Bangladesh time from file timestamps and the shell clock. The early part of the session (before the context was compacted) is
reconstructed from the files and the earlier notes; everything after "Pictures" is from the live log.

## 1. Brief and repo (about 08:00 to 08:46)
- Read `notes/brief-builder.md`. Copied the predecessor skill to `_tools/docucast-dev` with rsync, leaving out its bundled sound folder and every old example film.
- Mass-renamed paths and env vars with sed (old tool folder and env var names to `~/.docucast` and `DOCUCAST_VIDEOS`), removed every channel, person and
  third-party sound-library reference by hand, rewrote SKILL.md as a gated guide (gates 0 to 9, 12 laws), anonymised `references/`.
- Wrote `scripts/sfx.py` (numpy synthesis, 68 effects in about 10 s), `scripts/sfxinfo.py` (measures every file and every family of takes), `scripts/music.py`
  (three beds in about 20 s), and changed `scripts/sound.py` to pick a different take and a slightly different pitch and level for every cue.
- `zsh scripts/setup.sh install`: 2 m 16 s the first time. `check` passed. `new 001-sarajevo-1914`: 42 s.

## 2. Facts and script (08:46 to 08:55)
- A background agent checked the story against sources (about 4 minutes, 40 lookups) and wrote `facts.md`. It changed the script in four places (six armed men on the quay, bomb at about a quarter past ten, pistol is a Browning M1910 without a caliber, no claim about who was shot first).
- Script cut from 374 to 270 words to fit about 88 seconds. Six parts.

## 3. Voice (08:55)
- One ElevenLabs flow, Marcus (`y0s2ExEMuum3muUnA6Zd`), `eleven_v4`, one take per part, inline tags, no `[sad]`. About 10 seconds for all six.
- Credits per take: 165, 110.5, 122.5, 109, 120, 157.5 = **784.5 credits**, no redo.
- `pace.sh 1.0` first gave 191 wpm; `PAUSE=0.4 bash pace.sh 1.0` gave 187 wpm (86 s, 270 words). Whisper transcript matched the script word for word except numerals.
- `align.py` and `timeline.py` (BREATH 0.4 to 0.45 s between parts, TAIL 3 s): film length 91.7 s.

## 4. Shots (09:00 to 09:45 plus rewrites)
- `film.py`: 27 shot lines, 25 pictures planned. Character constants for Franz Ferdinand, Sophie, Princip, the governor, the driver and the count; a period guard (1914, Graf and Stift touring car with folded roof, Sarajevo street setting).
- `plan.py && cd remotion && node dump-shots.mjs`: 89 events. `qc-events.py` flagged 4 short or bare shots, all intended.

## 5. Pictures (08:59 to 11:14, about 2 h 15 min of mostly waiting)
- ONE Chrome tab (Claude in Chrome), ChatGPT signed in already, composer cleared by the runner before each prompt, no other tab touched.
- Chat 1 (anchors, no faces attached): Franz Ferdinand, the couple, Princip. All three right first time. Cropped `ref-ff.jpg`, `ref-sophie.jpg`, `ref-princip.jpg`.
- Chat 2 (faces attached, 10 pictures): 003, 006, 007 fine. **The bounce picture was refused four times** ("I can depict ... but not the object's trajectory"), skipped. Pictures 018 and 019 fine; **the route picture was refused, then ChatGPT answered "please re-upload the reference images"**: a chat remembers the faces for about 6 pictures.
- Chat 3 (faces re-attached): route fine (reworded, no route directions), **stop: no reply at all, four tries**; the chat then stopped answering and I opened a new one.
- Chat 4 (faces, 6 pictures): shop, hit, bounce (reworded to show only the reaction), plead fine. **Fire (the shot) refused**, even as an aftermath; **stop refused again**.
- Chat 5 (no faces, 12 pictures): sarajevo, war-crowd, officers, treaty, rope, waiting, cafe, turn (refused), empty-car fine. **coat (weapons), throw (thrown bomb), explosion, turn refused.**
- Chat 6 (fresh, 2 pictures): explosion (reworded as smoke and a startled crowd) and turn both came out.
- Result: 23 pictures made. **Redone after a refusal: 4** (bounce, route, explosion, turn, each reworded to describe the scene and not the act). **Dropped and the shot reuses another picture with a new camera move: 4** (stop reuses turn, fire reuses shop, coat reuses waiting, throw reuses sarajevo). Nothing was repainted because of a bad face or hand: every finished picture passed the contact sheets (no stray text found, no extra fingers, one uniform colour slip: the archduke in a cream coat in the wide shot 002).
- Runner changes made on the way: batches of 6 not 10 when faces are attached; the in-place reword trick `ksQ[ksState.i][0] = ...` and `ksQ.splice(...)` to skip a refused item at once (the built-in skip takes about 16 minutes).

## 6. Edit and checks
- Contact sheets read at full size. `look.py` first 60 s: face on screen 98 %, face a tenth of the frame or more 92 %, sharp detail 99 %, brightness 118, no stretch of 6 s without a face. `edge.py`: seven frames flagged as a dark edge, all looked at: thin edge lines during pans, nothing visible. `motion.py`: no frame with nothing moving. `flicker.py`: 2752 frames, 0 flashes.
- Known flaw seen on the sheet: in shot 002 the people cut-out leaves a pale halo around the car for a moment while the camera pushes (the macOS Vision mask clips the couple in the wide shot).

## 7. Sound (11:18)
- `mix.py` written for this film (the three generated beds, hand-placed moments for the name, the two shots and the closing silence, ambience beds chosen shot by shot, everything else from `events.json`).
- First measure: voice over music 14.5 dB (want 15 to 18). Lowered the bed 1.5 dB: **16.0 dB**; voice over effects 14.8 dB; master -14.1 LUFS, true peak -1.5 dB; longest stretch without an effect 4.1 s. 81 effects, 19 beds. Not listened to by a person.

## 8. Render
- 1080p muted: **72 seconds** for 91.7 s of film (`node render.mjs 1`, background). `finish.sh 1` joined the sound: `docu-demo-1080p.mp4`, 141 MB.
- 4K: `render4k.sh` in the background, started 11:22, joined 11:27 (**5 minutes** for 91.7 s, 3840x2160). `finish.sh 2`: `docu-demo-4k.mp4`, 232 MB, true peak -1.5 dB.

## 9. Repo
- Committed (3334ec5), created the private repo `rkstory1/docucast`, pushed, cloned to `~/.claude/skills/docucast`.
- Fresh clone in a temp folder: `setup.sh check` 1.4 s, `install` 27 s (everything already there), `new 099-fresh-test` 1 m 44 s with 68 effects and 3 music beds made. Temp folders deleted.
