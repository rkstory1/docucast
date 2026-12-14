# film.py: the shots in story order, run by plan.py (never alone). Worked example: references/example-film/film.py in the skill (27 shots).
#   S(id, part, first word, 'the words the shot covers', 'picture-name', prompt, key='glide word', tag=tagi('Label', 'word'), fy=.1)
# - the words are copied from script.md; plan.py finds them in the voice and stops when one is not there or out of order
# - prompt None (left out) shows an earlier picture again, with a new framing
# - fy 0.02 to 0.15 keeps a head in, 0.25 for a close-up, 0.5 to 0.9 lowers the view to what the hands hold; x/z/s as in kit.md
# - CARD(id, after part, '2', 'The title', 'picture-name', prompt, SKY)      a chapter card in the gap after that part; its color is used until the next card
# - END_SCREEN('picture-name', prompt)                                  last, the open sky for the two video cards
# 1. one constant per person, the same words every time, naming the attached face (batches.py reads that phrase):
# FACE = "round open face, light blue eyes, thick light brown hair parted on the side"
# BOY = f"the SAME boy as in the attached picture of the boy ({FACE}), aged 12, in a plain dark coat a little too big for him"
# CLEAN += ' Every watch is plain and unbranded.'      one sentence about the film's object, added to every prompt
# 2. the shots:
# S('boy', 1, 'this', 'This boy is twelve years old.', 'boy-face', f"{BOY}, close-up from the chest up, large, in the CENTER of the frame, looking straight into the camera. Behind him a sunny railway platform in 1893.", key='twelve', tag=tagi('12 years old', 'twelve', 1500, 900, 92), fy=.25)
