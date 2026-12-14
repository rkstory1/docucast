"""prompts.py -> art-src/queue.json and art-src/ksq.js: every ChatGPT image of the film, in story order, for runner.js.

Every image is one PIECE of a shot, never a finished scene with people in it:
  plate()  a full-frame painted BACKGROUND, rich and dense, no people, the middle kept open for the subject
  cut()    one isolated subject (a person, an object) on a fully transparent background (a real PNG alpha channel)
The builders put the style, the "clean" line and the cut-out rules into every prompt, so all images match. Describe each
recurring person ONCE as a constant and reuse it ("the same man as in the first image of this chat"); a person at another
age is a new constant with the same features. This is the Wright brothers film (11 images, 30 s): the worked example. Edit STYLE, CLEAN and ERA for the story, fill in Q, then:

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


# ---- the people, once each ------------------------------------------------------------------------------------------------
WILBUR = ("Wilbur Wright as a dramatized painted character, age 33 in 1900: lean angular face, high forehead, receding dark hair, serious thoughtful "
          "eyes, clean-shaven, dark wool suit with waistcoat, stiff white collar and tie, standing in three-quarter view with hands at his sides, "
          "full figure from head to shoes")
ORVILLE = ("Orville Wright as a dramatized painted character, age 29 in 1900, the younger brother of the first man in this chat: neat side-parted "
           "brown hair, a trimmed moustache, lively curious eyes, dark wool suit with waistcoat, white collar, a flat cap in his hand, standing in "
           "three-quarter view, full figure from head to shoes")

# ---- the film, in story order (the first two are the anchors: made first, looked at, then the rest) -------------------------------
cut('01-cut-wilbur', WILBUR, anchor=True)
cut('02-cut-orville', ORVILLE, anchor=True)
plate('03-plate-bikeshop', "the inside of a small 1890s American bicycle repair shop in Dayton, Ohio: bicycle frames and wheels hanging from the ceiling and walls, a long wooden workbench with tools, an iron stove, tins and parts on shelves, a big window with warm morning light, oil lamp, wood shavings on the floor, sepia and amber palette")
plate('04-plate-field', "a wide open Ohio field at golden hour in 1900, a huge dramatic sky with towering clouds and a few birds gliding high up, tall grass bending in the wind, an old wooden fence and a distant red barn, warm light from the left")
cut('05-cut-bicycle', "an 1890s safety bicycle with a diamond frame, wooden-rimmed wheels with thin spokes, leather saddle, brass bell, seen from the side", 'landscape 3:2')
plate('06-plate-workshop', "a dim 1900 workshop at night: a long workbench lit by one oil lamp, tools, sheets of paper blueprints with no readable writing, small wooden parts, a stool, deep shadows, a dark window with moonlight, amber and teal palette")
cut('07-cut-tunnel', "a long rectangular wooden wind tunnel box about six feet long, with a small glass viewing window on top, a brass-framed fan housing at one end, a small metal wing model inside, rivets and wooden joints, seen from a three-quarter front angle", 'landscape 3:2')
cut('08-cut-wings', "a neat cluster of about twenty small hand-made wing shape models in metal and wood, in many different curved profiles, arranged on a small wooden rack, seen from the front", 'landscape 3:2')
plate('09-plate-beach', "a cold windswept beach at dawn in Kitty Hawk, North Carolina in 1903: big sand dunes, grey-blue sea, a long wooden launch rail lying on the sand, a small wooden shed in the distance, pink and orange sunrise sky, cold blue shadows, sand blowing, no aircraft")
cut('10-cut-flyer', "the 1903 Wright Flyer biplane: a wooden frame with two stacked wings covered in cream muslin cloth, two small propellers behind, a pilot lying flat on his stomach on the lower wing wearing a cap and jacket, seen from a front three-quarter angle, slightly from below", 'landscape 3:2')
plate('11-plate-sky', "a huge empty sky over the sea and dunes at sunrise, a glowing low sun, long golden cloud streaks and rays, a thin line of horizon with waves, awe and freedom, warm gold and soft blue palette")

if __name__ == '__main__':
    names = [q[1] for q in Q]
    assert len(set(names)) == len(names), 'two images with the same name'
    for p, n, a in Q: assert n.startswith('px-') and ('-plate-' in n or '-cut-' in n), f'name {n}: use px-NN-plate-what.png or px-NN-cut-what.png'
    json.dump([[p, n] for p, n, a in Q], open(os.path.join(HERE, 'queue.json'), 'w'), indent=0)   # everything: placeholders.py, pieces.py
    todo = [(p, n) for p, n, a in Q if not os.path.exists(os.path.join(HERE, n)) and (a or sys.argv[1:] != ['anchors'])]
    if sys.argv[1:] == ['anchors']: todo = [(p, n) for p, n in todo if (p, n, True) in Q]
    open(os.path.join(HERE, 'ksq.js'), 'w').write('window.ksQ=' + json.dumps(todo) + ';\n')
    print(len(Q), 'images in the film,', len(todo), 'in ksq.js (not made yet' + (', anchors only' if sys.argv[1:] == ['anchors'] else '') + ')')
