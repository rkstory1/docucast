"""prompts.py -> art-src/queue.json and art-src/ksq.js: every ChatGPT image of the film, in story order, for runner.js.

Every image is one PIECE of a shot, never a finished scene with people in it:
  plate()  a full-frame painted BACKGROUND, rich and dense, no people, the middle kept open for the subject
  cut()    one isolated subject (a person, an object) on a fully transparent background (a real PNG alpha channel)
The builders put the style, the "clean" line and the cut-out rules into every prompt, so all images match. Describe each
recurring person ONCE as a constant and reuse it ("the same man as in the first image of this chat"); a person at another
age is a new constant with the same features. Edit STYLE, CLEAN and ERA for the story, fill in Q, then:

    ./py art-src/prompts.py              all images not made yet           -> queue.json + ksq.js
    ./py art-src/prompts.py anchors      only the images marked anchor=True (the main people: make and LOOK at them first)

Paste ksq.js, then runner.js, into the ChatGPT tab (SKILL.md step 6). Names are px-NN-plate-what.png / px-NN-cut-what.png:
the shot specs use the short form, pl('03-plate-bikeshop'), cut('01-cut-hero', ...). A finished list: references/example-film/prompts.py."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = ("cinematic painted realism for a historical documentary, like a frame from a prestige period film. "
         "Photoreal detail with a slight painterly finish, dramatic directional light with a warm amber key and cool "
         "teal shadows, shallow depth of field, fine film grain, rich natural colours")
CLEAN = "Clean and free of errors: correct hands and faces, no text, no letters, no numbers, no logos, no watermark, no border."
ERA = ""        # the period guard, added to every prompt, e.g. "Period 1903 America: no modern objects, no plastic, no neon."

Q = []          # [prompt, 'px-NN-kind-what.png', anchor]


def _era(s): return f"{s} {ERA}".strip() if ERA else s


def plate(n, scene, anchor=False):
    """a background plate: n = '03-plate-bikeshop'. Rich and dense; the middle open for the subject; no people."""
    Q.append((f"Create one wide landscape image (3:2). It is a BACKGROUND PLATE for compositing: no people, and keep the middle of the "
              f"frame open so a subject can be placed in front of it later, but the rest of the frame must be rich, dense and full of "
              f"detail, nothing empty or flat. Style for every image in this chat (same as the first image): {STYLE}. {CLEAN} "
              f"Scene: {_era(scene)} No people.", f"px-{n}.png", anchor))


def cut(n, subject, shape='portrait 2:3', anchor=False):
    """a cut-out on a transparent background. shape: 'portrait 2:3' for a standing person, 'landscape 3:2' or 'square 1:1' for objects"""
    Q.append((f"Create one image with a fully transparent background (PNG with alpha channel), {shape}. It is a CUT-OUT for compositing: "
              f"one isolated subject only, complete and not cropped at the sides or top, clean edges, no ground, no shadow on the "
              f"background, lit by a warm key light from the left with a cool fill and a thin rim light. Style for every image in this "
              f"chat: {STYLE}. {CLEAN} Subject: {_era(subject)}. Only this subject.", f"px-{n}.png", anchor))


# ---- the people, once each (age, face, hair, clothes), reused in every cut() that shows them -------------------------------
HERO = "FILL IN: a man, age, face, hair, clothes, as in the anchor image"

# ---- the film, in story order: one line per image of shots.md. The main people first (anchor=True). --------------------------
cut('01-cut-hero', f"{HERO}, standing in three-quarter view, full figure from head to shoes", anchor=True)
plate('02-plate-place', "FILL IN: the place of the first shot, what is in it, the light, the time of day, the palette")
cut('03-cut-object', "FILL IN: one object the voice names, seen from a three-quarter angle", 'landscape 3:2')

if __name__ == '__main__':
    names = [q[1] for q in Q]
    assert len(set(names)) == len(names), 'two images with the same name'
    for p, n, a in Q: assert n.startswith('px-') and ('-plate-' in n or '-cut-' in n), f'name {n}: use px-NN-plate-what.png or px-NN-cut-what.png'
    json.dump([[p, n] for p, n, a in Q], open(os.path.join(HERE, 'queue.json'), 'w'), indent=0)   # everything: placeholders.py, pieces.py
    todo = [(p, n) for p, n, a in Q if not os.path.exists(os.path.join(HERE, n)) and (a or sys.argv[1:] != ['anchors'])]
    if sys.argv[1:] == ['anchors']: todo = [(p, n) for p, n in todo if (p, n, True) in Q]
    open(os.path.join(HERE, 'ksq.js'), 'w').write('window.ksQ=' + json.dumps(todo) + ';\n')
    print(len(Q), 'images in the film,', len(todo), 'in ksq.js (not made yet' + (', anchors only' if sys.argv[1:] == ['anchors'] else '') + ')')
