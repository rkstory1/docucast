# Images: prompts, the queue runner and the checks

Rule one of the style: every image must be good and clean, because it is shown large and the camera moves
through it. An image with a wrong hand, face, object or any text in it is made again, never hidden.

## Full scenes (the standard since Dec 12, 2026)

Almost every image is now one complete 3:2 film scene, written in film.py and built by `img()` in plan.py (027; prompts.py did it before): the hero acting out the line,
bright, everything in focus, a little space above every head. Approved wording: the prompts in references/example-film/film.py.
What made those 24 scenes work:
- **The people are the subject**, with faces large enough to read the emotion, and the prompt says who looks where.
- **One sentence of action, one of place and light.** Daylight unless the story says night; even an evening scene asks
  for "clear and bright enough to see everything".
- **DEEP FOCUS** and "no background blur, no heavy darkness, no vignette" every time, or ChatGPT adds them.
- **One constant per person and age**, built on the features that never change (eyes, nose, hair, freckles).
- **A reference picture for each person** attached to the first message, a new chat every 12 to 14 images.
- **Nobody else has the hero's face**: scenes without our people go to a chat with nothing attached.
- **Say the feeling twice** when it is grief or worry: "NOT smiling, eyes down".
- **The object of the film has its own sentence** in every prompt (027: plain unbranded watches, blank dial, two hands).
A finished film's prompts: references/example-film/film.py.
The plates and cut-outs described below are for the rare special shot only.

## One chat per video

(Plates and cut-outs. Full scenes use a new chat every 12 to 14 pictures, see SKILL.md step 6.)
All images of a video are made in ONE ChatGPT chat, in the front tab of the user's Chrome, one at a time.
Two chats in parallel drop each other's prompts and hidden tabs get throttled (lesson from 016).

1. **The anchor image first, by hand.** The main person as a cut-out (transparent background), with the full
   style sentence and a careful description: age, face, hair, moustache, glasses, clothes. Look at it at full
   size. This image fixes the look and the face for the whole chat. Save it as `art-src/<name>.png`.
2. **Write every prompt with `art-src/prompts.py`** (`plate()` and `cut()` add the style, the clean line and
   the cut-out rules the same way every time; each recurring person is one constant), which writes
   `art-src/queue.json` for the runner. See references/example-film/film.py.
3. **Then the queue**, every prompt saying "Style for every image in this chat (same as the first image)" and
   "the same carpenter as in the first image" for the person. Ages are said in words ("but younger, age 33,
   without glasses and with fuller hair, the same moustache").

## Two kinds of image

**Plate** (a background the camera moves over, 3:2 landscape, 1536x1024):
```
Create one wide landscape image (3:2). It is a BACKGROUND PLATE for compositing: no main character, and keep
the middle of the frame open so a person can be placed in front of it later. Style for every image in this
chat (same as the first image): cinematic painted realism for a historical documentary, like a frame from a
prestige period film. Photoreal detail with a slight painterly finish, dramatic directional light with a warm
amber key and cool teal shadows, shallow depth of field, fine film grain, rich natural colours,
period-correct <PLACE AND TIME>. Clean and free of errors: correct hands and faces, no text, no letters, no
numbers, no logos, no watermark, no border. Scene: <WHAT IS THERE, THE LIGHT, THE TIME OF DAY>. No people.
```

**Cut-out** (a person or an object that stands in a scene, transparent PNG, 2:3 portrait, 3:2 or square):
```
Create one image with a fully transparent background (PNG with alpha channel), portrait 2:3. It is a CUT-OUT
for compositing: one isolated subject only, complete and not cropped at the sides or top, clean edges, no
ground, no shadow on the background, lit by a warm key light from the left with a cool fill and a thin rim
light. Style for every image in this chat (same as the first image): <THE SAME STYLE SENTENCE>. Clean and
free of errors: correct hands and faces, no text, no letters, no numbers, no logos, no watermark, no border.
Subject: <ONE SUBJECT, POSE, CLOTHES, WHAT IS VISIBLE>. Only this subject.
```
ChatGPT returns a real alpha channel when asked this way. Check it: `Image.open(f).mode == 'RGBA'` and the
alpha range is (0, 255). No green screen and no keying needed.

## What to ask for (plan it in shots.md first)

For every shot list the pieces, back to front:
- 1 plate (2 if the scene changes inside the shot, like fire to ruins),
- 1 to 3 cut-outs: the person, the people who join on their words, the object the line names,
- 1 foreground shape for the edge of the frame (a lamp, a branch, a wall, a tower, the back of a head), which
  will be shown big and blurred,
- real documents or photos where a claim can be shown (the Docu tools: snap-page, pdfpage, ocrpage).

A 100 s look test took 26 images (11 plates, 15 cut-outs). Plan about 15 images a minute, a little less when
plates and people repeat. Reuse is good: the same person cut-out in three shots keeps the face the same.

Say the light direction in every cut-out prompt and match it to the plate (key from the left in both), or the
cut-out looks pasted on. For a real brand, ask for the generic object ("generic studded toy bricks, no brand
marks"). For long-dead real people this is a dramatized painting: say so in the description and switch on
YouTube's altered-content disclosure. Living people are never generated.

## The queue runner (scripts/runner.js)

Version 3 (027): the header of runner.js has the exact steps. Paste the file, `await ksNew()`, upload the batch json and the
face crops to its file input, `await ksGo('first ..., second ...')`. It sends a prompt, waits until the new image has
stopped changing, saves it to ~/Downloads under its name and sends the next one. About one picture a minute.
- Poll with `JSON.stringify([ksState.i, ksQ.length, ksLog.slice(-4)])`. Never reload the tab: the queue lives in the page.
- An answer in words instead of a picture is sent again after about 45 s, three times, then logged as `SKIP name`.
- If ChatGPT's image limit is hit it PAUSES (`PAUSED limit at N`) instead of skipping the rest. On 023 the Plus
  plan stopped at image 15, so use a plan without that limit (Pro). batches.py lists whatever is still missing, so start again from it.
- A sequel video about the same people can keep going in the earlier video's chat: 023 continued in 022's chat
  ("Create Carpenter Portrait"), so Ole kept his face and 022's 27 images were reused as they were.
- `./import-art.sh` moves finished `px-*.png` from Downloads into `art-src/` and `remotion/public/art/`.
- Name files `px-NN-plate-what.png` and `px-NN-cut-what.png`. Build the edit on placeholders so the edit and the
  art run at the same time: `./py art-src/placeholders.py` writes a labelled grey stand-in for every queue name not
  made yet and lists it in `remotion/public/art/.placeholders`; `./import-art.sh` drops each name from the list as
  its real image arrives and prints how many are left. Never render a final with a placeholder left.

## Check every image

Make a contact sheet of each batch (cut-outs pasted on a mid green or grey so the edges show) and look for:
wrong hands or faces, text or numbers, a second person, a cropped head or feet where the whole figure was
asked for, a face that drifted from the anchor, light from the wrong side. Redo in the same chat with one
sentence that names the fault.
