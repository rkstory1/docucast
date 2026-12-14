"""prompts.py -> art-src/queue.json: every ChatGPT image of the video, in story order, for runner.js.
Since Dec 12 almost every image is a FULL SCENE, scene(): the hero acting out the line, bright, everything sharp.
layers.py then splits it into background and people. plate() and cut() remain for the rare special shot.
Describe each recurring person ONCE per age as a constant and reuse it; attach their reference pictures to the first
message of the chat and say "the SAME boy as in the attached pictures". After about 14 images ChatGPT forgets the
attachments: start a new chat with two or three finished scenes attached (the best face of each person).
Then: ./py art-src/placeholders.py (stand-ins so the edit can start) and runner.js in the ChatGPT tab.
Worked example: references/example-film/film.py."""
import json, os

STYLE = ("bright cinematic painted realism, like a still from a prestige period film: photoreal faces, clear natural "
         "light, rich varied colors, crisp detail everywhere. DEEP FOCUS: the foreground, the people AND the background "
         "are all sharp, no background blur, no heavy darkness, no vignette")
CLEAN = ("Correct hands and faces. No readable text, no letters, no numbers, no logos, no brand marks, no badges, "
         "no watermark, no border.")
# the hero: the features that never change, then one constant per age and outfit
H = "the SAME boy as in the attached pictures (FILL IN: eyes, nose, hair, skin, one mark that makes the face easy to know)"
HERO = f"{H}, aged 9, FILL IN clothes"


def scene(name, what):
    """what = who does what, where, the year, the light, where the face is in the frame, what stands behind"""
    return (f"Create one wide landscape image (3:2). A complete film scene, the people are the subject, their faces "
            f"clearly visible and large enough to read the emotion. Leave a little space above every head. Style: "
            f"{STYLE}. {CLEAN} Scene: {what}", f"px-{name}.png")


def plate(name, place, scene, people='No people.'):
    return (f"Create one wide landscape image (3:2). It is a BACKGROUND PLATE for compositing: no main character, and "
            f"keep the middle of the frame open so a person can be placed in front of it later. Style for every image "
            f"in this chat (same as the first image): {STYLE}, period-correct {place}. {CLEAN} Scene: {scene} {people}",
            f"px-{name}.png")


def cut(name, subject, shape='portrait 2:3'):
    return (f"Create one image with a fully transparent background (PNG with alpha channel), {shape}. It is a CUT-OUT "
            f"for compositing: one isolated subject only, complete and not cropped at the sides or top, clean edges, "
            f"no ground, no shadow on the background, lit by a warm key light from the left with a cool fill and a thin "
            f"rim light. Style for every image in this chat (same as the first image): {STYLE}. {CLEAN} Subject: "
            f"{subject}. Only this subject.", f"px-{name}.png")


Q = [
    # FILL IN in story order, one line per image of shots.md. Names: px-NN-scene-what.png (NN = 01, 02 ... 101)
    scene('01-scene-hero-face', f"{HERO}, close-up from the chest up, in the center of the frame, looking straight into "
          "the camera. Behind the hero a sunlit busy street of the time."),
    scene('02-scene-hero-acts', f"{HERO} doing exactly what the second line of the script says."),
]

json.dump([[p, n] for p, n in Q], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'queue.json'), 'w'), indent=0)
print(len(Q), 'images')
