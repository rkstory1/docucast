# Run log: the Wright brothers, 30 seconds, in the plate + cut-out look (14 Dec 2026)

Short on purpose: it shows what each step produced, what went wrong once, and how it was fixed.

1. **Script**: six parts, 71 words, Marcus on ElevenLabs (one take per part). Pace and timeline: `pace.sh 1.0`, `transcribe.py`, `align.py`, `timeline.py` gave a film of about 30 s. `timeline.json` is in this folder.
2. **Shot plan**: six shots, each one plate (reused: the sky plate serves two shots), one to three cut-outs, one blurred foreground piece where a person stands low, a year or counter, one line of kin text. 11 images for 30 s, about 22 a minute: more than the 8 to 15 planned because every shot was new in a short film.
3. **Pictures**: one ChatGPT chat, Claude in Chrome, the queue runner, 11 prompts (`prompts.py` writes the same text the run used). The two people came first and were looked at before the rest. About 2.5 minutes an image, about 27 minutes by that rate. Cut-outs came back with a real alpha channel because the prompt says "fully transparent background (PNG with alpha channel)".
4. **One retry**: on one image the runner logged `SKIP` because the page was slow and generation finished after the timeout. The picture was in the chat. Recovery: scan the chat's scroll container (`.thread-scroll-container`) for generated images and save them in order under the queue names (`ksRecover()` in runner.js now does it, and the skip timeout was raised from 5 to 10 minutes). Check the saved pictures afterwards: a shifted order means wrong names.
5. **Edit**: `shots.tsx` as in this folder. Cues checked with `node dump-shots.mjs` and `./py qc-events.py`. Text that ran off the right edge was moved left (the longest kin line must end inside 1920 minus 120 px) and a caption that sat low over the characters was moved to the top left.
6. **Sound**: in the original run the music and effects were licensed library files. Here `mix.py` uses only the skill's own synthesised effects and generated beds (or a track of your own in `music/`), so the sound of this example differs from that first run.
7. **Render**: 1080p muted on the Mac GPU, then the mix joined with `finish.sh`.

The 11 images are not stored in the repo (about 30 MB). `prompts.py` rebuilds the queue, so the example can be remade in your own ChatGPT, and `shots.tsx` plus `timeline.json` are enough for `dump-shots.mjs` and `qc-events.py` to run.
