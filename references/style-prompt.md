# Images: prompts, the queue runner and the checks

Rule one of the style: every image must be good and clean, because it is shown large and the camera moves
through it. An image with a wrong hand, face, object or any text in it is made again, never hidden.

## One chat per film, one image per piece

Never ask for a finished scene with the people in it: it cannot be layered, and splitting it with a mask gives smeared, empty
backgrounds. Every image is one piece: a **plate** (no people), a **cut-out** (one subject, real alpha channel). One ChatGPT chat in the
front tab of the user's Chrome, one image at a time (two chats in parallel drop each other's prompts, hidden tabs get throttled).

1. **The anchor images first** (`anchor=True` in prompts.py): the main people as cut-outs, with a careful description (age, face,
   hair, moustache, glasses, clothes). Look at them at full size: they fix the face for the whole chat.
2. **Every prompt is built by `art-src/prompts.py`** (`plate()` and `cut()` add the style, the clean line and the cut-out rules the
   same way every time; each recurring person is one constant, "the same man as in the first image of this chat", ages said in words).
3. **Then the queue**: `queue.json` for the checks, `ksq.js` for the runner.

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
alpha minimum is 0 (`art-src/checkart.py` does it). No green screen and no keying needed. A checkerboard baked into the pixels (the grey and white squares a viewer shows for transparency) is NOT transparency: redo.

## What to ask for (plan it in shots.md first)

For every shot list the pieces, back to front:
- 1 plate (2 if the scene changes inside the shot, like fire to ruins), rich and dense everywhere except a quiet centre,
- 1 to 3 cut-outs: the person, the people who join on their words, the object the line names,
- 1 foreground shape for the edge of the frame (a lamp, a branch, a wall, a tower, the back of a head), which
  will be shown big and blurred,
- real documents or photos where a claim can be shown (captured whole at high resolution, so a zoom never cuts the heading).

A 100 s look test took 26 images (11 plates, 15 cut-outs); a 30 s film took 11. Plan about 8 to 15 images a minute, a little less when
plates and people repeat. Reuse is good: the same person cut-out in three shots keeps the face the same.

Say the light direction in every cut-out prompt and match it to the plate (key from the left in both), or the
cut-out looks pasted on. For a real brand, ask for the generic object ("generic studded toy bricks, no brand
marks"). For long-dead real people this is a dramatized painting: say so in the description and switch on
YouTube's altered-content disclosure. Living people are never generated.

## The queue runner (scripts/runner.js)

Paste `art-src/ksq.js` (the queue), then `runner.js`, into the ChatGPT tab with the JavaScript tool, then `await ksStart()`. The header of
runner.js has every step. It sends a prompt, waits until the new image has stopped changing, saves it to ~/Downloads under its name and
sends the next one. **About 2.5 minutes an image.**
- Poll with `JSON.stringify({log: ksLog.slice(-6), i: ksState.i, n: ksQ.length})`. Never reload the tab: the queue lives in the page.
- Nothing new 10 minutes after a prompt: it is sent once more; after another 10 minutes `SKIP name` and on. A SKIP means the page was
  slow: the image is probably in the chat. `await ksRecover()` saves each skipped name from the chat's scroll container, in order.
- An answer in words instead of a picture means a refusal: reword in place (`ksQ[ksState.i][0] = '...'; await ksResend()`) or drop it
  (`await ksSkipNow()`) and let the shot reuse another piece.
- If ChatGPT's image limit is hit it PAUSES (`PAUSED limit at N`) instead of skipping the rest.
- `bash art-src/next.sh` imports finished `px-*.png` from Downloads into `art-src/` and `remotion/public/art/`, runs the machine checks,
  and makes `art-src/latest.jpg`. Build the edit on placeholders so the edit and the art run at the same time:
  `./py art-src/placeholders.py` writes a labelled grey stand-in for every queue name not made yet and lists it in
  `remotion/public/art/.placeholders`; each real image drops its name from the list. Never render a final with a placeholder left.

## Check every image

Make a contact sheet of each batch (cut-outs pasted on a mid green or grey so the edges show) and look for:
wrong hands or faces, text or numbers, a second person, a cropped head or feet where the whole figure was
asked for, a face that drifted from the anchor, light from the wrong side. Redo in the same chat with one
sentence that names the fault.
